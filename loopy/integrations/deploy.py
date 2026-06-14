"""One-click deploy — Vercel or Railway CLI after build completes."""

from __future__ import annotations

import logging
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

_URL_RE = re.compile(r"https?://[^\s\]'\"<>]+")


@dataclass
class DeployResult:
    success: bool
    url: str = ""
    provider: str = ""
    message: str = ""

    def to_dict(self) -> dict:
        return {
            "success": self.success,
            "url": self.url,
            "provider": self.provider,
            "message": self.message,
        }


def _extract_url(output: str) -> str:
    matches = _URL_RE.findall(output or "")
    for url in reversed(matches):
        if "localhost" not in url and "127.0.0.1" not in url:
            return url.rstrip(").,")
    return ""


def _run(cmd: list[str], workdir: Path, *, env: Optional[dict] = None, timeout: int = 300) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(workdir),
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        return proc.returncode, out.strip()
    except subprocess.TimeoutExpired:
        return 1, f"Deploy timed out after {timeout}s"
    except FileNotFoundError:
        return 127, f"CLI not found: {cmd[0]}"


def _has_frontend(workdir: Path) -> bool:
    markers = ("package.json", "index.html", "vercel.json", "next.config.js", "vite.config.ts")
    return any((workdir / name).exists() for name in markers)


def _deploy_vercel(workdir: Path, *, token: str = "", demo: bool = False) -> DeployResult:
    if demo:
        slug = re.sub(r"[^a-z0-9-]", "-", workdir.name.lower())[:18] or "loopy-demo"
        url = f"https://{slug}.vercel.app"
        return DeployResult(True, url, "vercel", f"[demo] Live at {url}")

    env = {}
    if token:
        env["VERCEL_TOKEN"] = token

    if shutil.which("vercel"):
        cmd = ["vercel", "deploy", "--yes"]
        if token:
            cmd.extend(["--token", token])
        code, out = _run(cmd, workdir, env=env)
    elif shutil.which("npx"):
        cmd = ["npx", "--yes", "vercel", "deploy", "--yes"]
        if token:
            cmd.extend(["--token", token])
        code, out = _run(cmd, workdir, env=env)
    else:
        return DeployResult(False, message="Vercel CLI not found (install vercel or use npx)")

    url = _extract_url(out)
    if code == 0 and url:
        return DeployResult(True, url, "vercel", out[-500:])
    if code == 0:
        return DeployResult(True, "", "vercel", out[-500:] or "Deployed (URL not captured)")
    return DeployResult(False, url, "vercel", out[-800:] or f"vercel exit {code}")


def _deploy_railway(workdir: Path, *, demo: bool = False) -> DeployResult:
    if demo:
        slug = re.sub(r"[^a-z0-9-]", "-", workdir.name.lower())[:18] or "loopy-demo"
        url = f"https://{slug}.up.railway.app"
        return DeployResult(True, url, "railway", f"[demo] Live at {url}")

    if not shutil.which("railway"):
        return DeployResult(False, message="Railway CLI not found")

    code, out = _run(["railway", "up", "--detach"], workdir, timeout=420)
    url = _extract_url(out)
    if code == 0:
        return DeployResult(True, url, "railway", out[-500:] or "Railway deploy started")
    return DeployResult(False, url, "railway", out[-800:] or f"railway exit {code}")


def deploy_project(
    workdir: Path,
    *,
    target: str = "auto",
    demo: bool = False,
    vercel_token: str = "",
) -> DeployResult:
    """Deploy built project — Vercel preferred for static/Node, Railway as fallback."""
    workdir = Path(workdir)
    if not workdir.exists():
        return DeployResult(False, message="Workdir missing")

    target = (target or "auto").lower().strip()
    if target == "none":
        return DeployResult(False, message="Deploy disabled")

    if demo:
        return _deploy_vercel(workdir, demo=True)

    if target == "vercel":
        return _deploy_vercel(workdir, token=vercel_token)
    if target == "railway":
        return _deploy_railway(workdir)

    # auto: vercel if frontend markers, else try railway then vercel
    if _has_frontend(workdir):
        result = _deploy_vercel(workdir, token=vercel_token)
        if result.success:
            return result
    if shutil.which("railway"):
        result = _deploy_railway(workdir)
        if result.success:
            return result
    return _deploy_vercel(workdir, token=vercel_token)
