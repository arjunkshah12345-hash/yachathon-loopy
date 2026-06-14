"""Production deployment to Vercel after a build completes."""

from __future__ import annotations

import logging
import hashlib
import os
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.request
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
            env={**os.environ, **(env or {})},
        )
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        return proc.returncode, out.strip()
    except subprocess.TimeoutExpired:
        return 1, f"Deploy timed out after {timeout}s"
    except FileNotFoundError:
        return 127, f"CLI not found: {cmd[0]}"


def _extract_vercel_url(output: str) -> str:
    urls = [
        url.rstrip(").,")
        for url in _URL_RE.findall(output or "")
        if ".vercel.app" in url and "vercel.com/" not in url
    ]
    return urls[-1] if urls else ""


def _is_vercel_ready(workdir: Path) -> bool:
    markers = (
        "package.json",
        "index.html",
        "vercel.json",
        "next.config.js",
        "next.config.mjs",
        "vite.config.js",
        "vite.config.ts",
    )
    if any((workdir / name).exists() for name in markers):
        return True
    api_dir = workdir / "api"
    return api_dir.is_dir() and any(api_dir.glob("*.py"))


def _verify_url(url: str, *, attempts: int = 6, delay: float = 2.0) -> tuple[bool, str]:
    last_error = ""
    endpoints = (url, f"{url.rstrip('/')}/health")
    for attempt in range(attempts):
        for endpoint in endpoints:
            try:
                request = urllib.request.Request(endpoint, headers={"User-Agent": "Loopy deploy verifier"})
                with urllib.request.urlopen(request, timeout=15) as response:
                    status = int(getattr(response, "status", 200))
                    if 200 <= status < 400:
                        path = "/health" if endpoint.endswith("/health") else "/"
                        return True, f"HTTP {status} at {path}"
                    last_error = f"HTTP {status} at {endpoint}"
            except urllib.error.HTTPError as exc:
                last_error = f"HTTP {exc.code} at {endpoint}"
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_error = f"{exc} at {endpoint}"
        if attempt < attempts - 1:
            time.sleep(delay)
    return False, last_error or "unreachable"


def _vercel_project_name(workdir: Path) -> str:
    base = re.sub(r"[^a-z0-9._-]+", "-", workdir.name.lower()).strip(".-_") or "project"
    base = re.sub(r"-{2,}", "-", base)[:70].rstrip(".-_")
    digest = hashlib.sha1(str(workdir.resolve()).encode()).hexdigest()[:8]
    return f"loopy-{base}-{digest}"[:100]


def _vercel_command_prefix() -> list[str]:
    if shutil.which("vercel"):
        return ["vercel"]
    if shutil.which("npx"):
        return ["npx", "--yes", "vercel"]
    return []


def _deploy_vercel(workdir: Path, *, token: str = "", demo: bool = False) -> DeployResult:
    if demo:
        slug = re.sub(r"[^a-z0-9-]", "-", workdir.name.lower())[:18] or "loopy-demo"
        url = f"https://{slug}.vercel.app"
        return DeployResult(True, url, "vercel", f"[demo] Live at {url}")

    if not _is_vercel_ready(workdir):
        return DeployResult(
            False,
            provider="vercel",
            message=(
                "Project is not Vercel-ready. Add package.json, index.html, vercel.json, "
                "or a Python function under api/."
            ),
        )

    env: dict[str, str] = {}
    if token:
        env["VERCEL_TOKEN"] = token

    prefix = _vercel_command_prefix()
    if not prefix:
        return DeployResult(False, message="Vercel CLI not found (install vercel or use npx)")

    if not (workdir / ".vercel" / "project.json").exists():
        link_cmd = [*prefix, "link", "--yes", "--project", _vercel_project_name(workdir)]
        if token:
            link_cmd.extend(["--token", token])
        link_code, link_out = _run(link_cmd, workdir, env=env, timeout=120)
        if link_code != 0:
            return DeployResult(False, provider="vercel", message=link_out[-1200:] or "Vercel project link failed")

    cmd = [*prefix, "deploy", "--prod", "--yes"]
    if token:
        cmd.extend(["--token", token])
    code, out = _run(cmd, workdir, env=env, timeout=600)

    url = _extract_vercel_url(out)
    if code != 0:
        return DeployResult(False, url, "vercel", out[-1200:] or f"vercel exit {code}")
    if not url:
        return DeployResult(False, provider="vercel", message=out[-1200:] or "Vercel returned no deployment URL")
    reachable, verification = _verify_url(url)
    if not reachable:
        return DeployResult(
            False,
            url,
            "vercel",
            f"Vercel deployment was created but failed reachability verification: {verification}",
        )
    return DeployResult(True, url, "vercel", f"Production deployment verified ({verification})")


def deploy_project(
    workdir: Path,
    *,
    target: str = "vercel",
    demo: bool = False,
    vercel_token: str = "",
) -> DeployResult:
    """Deploy a completed project to Vercel production and verify its URL."""
    workdir = Path(workdir)
    if not workdir.exists():
        return DeployResult(False, message="Workdir missing")

    target = (target or "vercel").lower().strip()
    if target == "none":
        return DeployResult(False, message="Deploy disabled")

    if demo:
        return _deploy_vercel(workdir, demo=True)

    return _deploy_vercel(workdir, token=vercel_token)
