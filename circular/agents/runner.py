"""Coding agent adapters — Codex, Claude Code, OpenCode, Cursor."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional

from circular.config import AgentKind, UserSecrets

LineCallback = Callable[[str], None]


@dataclass
class AgentResult:
    agent: str
    success: bool
    output: str
    command: str


def _cursor_stream_line(raw: str) -> Optional[str]:
    line = raw.strip()
    if not line:
        return None
    if not line.startswith("{"):
        return line
    try:
        obj = json.loads(line)
    except json.JSONDecodeError:
        return line
    if not isinstance(obj, dict):
        return line

    typ = str(obj.get("type") or obj.get("event") or "")
    if typ in ("assistant", "message", "text", "content", "result"):
        content = obj.get("content") or obj.get("text") or obj.get("message") or obj.get("result")
        if isinstance(content, str) and content.strip():
            return content.strip()
        if isinstance(content, list):
            parts = [p.get("text", p) if isinstance(p, dict) else str(p) for p in content]
            joined = "".join(str(p) for p in parts if p).strip()
            if joined:
                return joined

    if typ in ("tool_call", "tool_use", "tool", "function_call"):
        name = obj.get("name") or obj.get("tool") or obj.get("tool_name") or "tool"
        return f"▸ {name}"

    delta = obj.get("delta")
    if isinstance(delta, str) and delta.strip():
        return delta.strip()
    if isinstance(delta, dict):
        chunk = delta.get("content") or delta.get("text")
        if isinstance(chunk, str) and chunk.strip():
            return chunk.strip()

    subtype = obj.get("subtype") or obj.get("status")
    if subtype and typ:
        return f"· {typ}:{subtype}"
    return None


def _run_streaming(
    cmd: List[str],
    workdir: Path,
    env: Dict[str, str],
    on_line: Optional[LineCallback] = None,
    timeout: int = 600,
    line_mapper: Optional[Callable[[str], Optional[str]]] = None,
) -> AgentResult:
    agent = cmd[0]
    lines: List[str] = []
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(workdir),
            env={**os.environ, **env},
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )

        def _reader() -> None:
            assert proc.stdout is not None
            for line in proc.stdout:
                line = line.rstrip("\n")
                out_line = line_mapper(line) if line_mapper else line
                if out_line is None:
                    continue
                lines.append(out_line)
                if on_line:
                    on_line(out_line)

        t = threading.Thread(target=_reader, daemon=True)
        t.start()
        try:
            proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            return AgentResult(agent=agent, success=False, output="Agent timed out after 600s.", command=" ".join(cmd))
        t.join(timeout=2)
        out = "\n".join(lines)[-12000:]
        return AgentResult(agent=agent, success=proc.returncode == 0, output=out, command=" ".join(cmd))
    except FileNotFoundError:
        msg = f"CLI not found: {agent}. Install it and ensure it's on PATH."
        if on_line:
            on_line(msg)
        return AgentResult(agent=agent, success=False, output=msg, command=" ".join(cmd))


def _write_prompt(workdir: Path, prompt: str) -> Path:
    p = workdir / "FACTORY_PROMPT.md"
    p.write_text(prompt)
    return p


class CodingAgentRunner:
    def __init__(self, kind: AgentKind, secrets: UserSecrets):
        self.kind = kind
        self.secrets = secrets

    def run(self, prompt: str, workdir: Path, on_line: Optional[LineCallback] = None) -> AgentResult:
        workdir.mkdir(parents=True, exist_ok=True)
        prompt_file = _write_prompt(workdir, prompt)
        env = self._env()
        cmd = self._command(prompt_file, prompt)
        if on_line:
            on_line(f"$ {' '.join(cmd)}")
        mapper = _cursor_stream_line if self.kind == "cursor" else None
        return _run_streaming(cmd, workdir, env, on_line=on_line, line_mapper=mapper, timeout=1800)

    def _env(self) -> Dict[str, str]:
        e: Dict[str, str] = {}
        if self.secrets.openai_api_key:
            e["OPENAI_API_KEY"] = self.secrets.openai_api_key
        if self.secrets.anthropic_api_key:
            e["ANTHROPIC_API_KEY"] = self.secrets.anthropic_api_key
        return e

    def _command(self, prompt_file: Path, prompt: str) -> List[str]:
        if self.kind == "codex":
            if shutil.which("codex"):
                return ["codex", "exec", "--full-auto", prompt[:8000]]
            if shutil.which("npx"):
                return ["npx", "-y", "@openai/codex", "exec", "--full-auto", prompt[:8000]]
            return ["codex", "exec", prompt[:8000]]
        if self.kind == "claude":
            return ["claude", "-p", prompt[:8000], "--dangerously-skip-permissions"]
        if self.kind == "opencode":
            return ["opencode", "run", str(prompt_file)]
        if self.kind == "cursor":
            if shutil.which("cursor-agent"):
                return [
                    "cursor-agent",
                    "-p",
                    "--force",
                    "--trust",
                    "--output-format",
                    "stream-json",
                    "--stream-partial-output",
                    prompt[:8000],
                ]
            return ["cursor", "agent", "-p", prompt[:8000]]
        return ["echo", "unknown agent"]


def available_agents() -> List[Dict[str, object]]:
    checks = [
        ("codex", ["codex", "npx"]),
        ("claude", ["claude"]),
        ("opencode", ["opencode"]),
        ("cursor", ["cursor-agent", "cursor"]),
    ]
    out = []
    for kind, bins in checks:
        found = any(shutil.which(b) for b in bins)
        out.append({"id": kind, "available": found, "bins": bins, "label": kind.title()})
    return out
