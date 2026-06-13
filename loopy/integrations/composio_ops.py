"""Composio operations for GitHub, Linear, Firecrawl, and Gmail."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from loopy.config import UserSecrets
from loopy.integrations.composio_connections import ComposioConnectionManager

logger = logging.getLogger(__name__)

TOOLKITS = ["github", "linear", "firecrawl", "gmail"]


@dataclass
class OpsResult:
    success: bool
    detail: str
    data: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {"success": self.success, "detail": self.detail, "data": self.data}


def _walk_dicts(value: Any):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk_dicts(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_dicts(child)


def _linear_entity(data: Dict[str, Any], kind: str) -> Optional[Dict[str, Any]]:
    preferred_keys = (kind, f"{kind}Create", f"create{kind.title()}")
    for node in _walk_dicts(data):
        for key in preferred_keys:
            value = node.get(key)
            if isinstance(value, dict):
                nested = value.get(kind)
                return nested if isinstance(nested, dict) else value

    for node in _walk_dicts(data):
        if not node.get("id"):
            continue
        url = str(node.get("url") or "")
        if kind == "project" and ("linear.app" in url or "name" in node):
            return node
        if kind == "issue" and (node.get("identifier") or node.get("title")):
            return node
    return None


def _normalize_linear_response(slug: str, data: Dict[str, Any]) -> Dict[str, Any]:
    kind = ""
    if slug in {"LINEAR_CREATE_LINEAR_PROJECT", "LINEAR_GET_LINEAR_PROJECT"}:
        kind = "project"
    elif slug == "LINEAR_CREATE_LINEAR_ISSUE":
        kind = "issue"
    if not kind:
        return data

    entity = _linear_entity(data, kind)
    if not entity:
        return data
    normalized = dict(data)
    for key in ("id", "url", "identifier", "name", "title"):
        if entity.get(key) and not normalized.get(key):
            normalized[key] = entity[key]
    normalized[kind] = entity
    return normalized


class ComposioOps:
    def __init__(self, secrets: UserSecrets, demo: bool = False):
        self.secrets = secrets
        self.demo = demo or not secrets.composio_api_key.strip()
        self._composio = None
        self._gmail_address = ""

    @property
    def composio(self):
        if self._composio is None:
            from composio import Composio

            self._composio = Composio(api_key=self.secrets.composio_api_key)
        return self._composio

    def run_action(self, slug: str, arguments: Dict[str, Any]) -> OpsResult:
        if self.demo:
            return OpsResult(True, f"[demo] {slug}", {"demo": True, "arguments": arguments})
        try:
            resp = self.composio.tools.execute(
                slug,
                arguments,
                user_id=self.secrets.composio_user_id,
                dangerously_skip_version_check=True,
            )
            data = self._unwrap(resp)
            if isinstance(data, dict):
                data = _normalize_linear_response(slug, data)
            ok = bool(getattr(resp, "successful", True))
            if isinstance(data, dict) and data.get("error"):
                ok = False
            return OpsResult(ok, slug, data if isinstance(data, dict) else {"result": data})
        except Exception as exc:
            logger.warning("Composio %s failed: %s", slug, exc)
            return OpsResult(False, str(exc))

    @staticmethod
    def _unwrap(resp: Any) -> Any:
        raw = getattr(resp, "data", resp)
        if isinstance(raw, str):
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                return {"text": raw}
        if hasattr(raw, "model_dump"):
            return raw.model_dump()
        return raw

    def gather_context(self) -> List[str]:
        if self.demo:
            return [f"## {slug.title()}\nConnected - demo mode" for slug in TOOLKITS]
        state = ComposioConnectionManager(self.secrets).status()
        blocks: List[str] = []
        for slug in TOOLKITS:
            item = state["connections"][slug]
            if item["connected"]:
                blocks.append(f"## {slug.title()}\nConnected via Composio - account ready.")
            else:
                blocks.append(f"## {slug.title()}\nNot connected ({item['status']}).")
        return blocks

    def resolve_linear_team_id(self) -> str:
        if self.demo:
            return "demo-team-id"
        result = self.run_action("LINEAR_GET_ALL_LINEAR_TEAMS", {})
        teams = result.data.get("teams") or result.data.get("data") or result.data.get("nodes") or []
        if isinstance(teams, dict):
            teams = teams.get("items", []) or teams.get("nodes", []) or teams.get("teams", [])
        if isinstance(teams, list) and teams:
            first = teams[0]
            if isinstance(first, dict) and first.get("id"):
                return str(first["id"])
        return ""

    def create_github_repo(self, name: str, description: str = "", private: bool = True) -> OpsResult:
        if self.demo:
            return OpsResult(True, "[demo] repo created", {"full_name": f"you/{name}", "html_url": f"https://github.com/you/{name}"})
        return self.run_action(
            "GITHUB_CREATE_A_REPOSITORY_FOR_THE_AUTHENTICATED_USER",
            {
                "name": name,
                "description": description[:350],
                "private": private,
                "auto_init": True,
                "has_issues": True,
            },
        )

    def firecrawl_scrape(self, url: str) -> OpsResult:
        return self.run_action(
            "FIRECRAWL_SCRAPE",
            {"url": url, "formats": ["markdown"], "onlyMainContent": True, "timeout": 60000},
        )

    def _connected_gmail_address(self) -> str:
        if self._gmail_address:
            return self._gmail_address
        result = self.run_action("GMAIL_GET_PROFILE", {})
        candidates = [
            result.data.get("emailAddress"),
            result.data.get("email_address"),
            result.data.get("email"),
        ]
        nested = result.data.get("data")
        if isinstance(nested, dict):
            candidates.extend([nested.get("emailAddress"), nested.get("email_address"), nested.get("email")])
        self._gmail_address = next((str(value) for value in candidates if value), "")
        return self._gmail_address

    def send_gmail(self, subject: str, body: str, to: str = "me") -> OpsResult:
        if self.demo:
            return OpsResult(True, f"[demo] Gmail to {to}: {subject}")
        recipient = to if to and to != "me" else self._connected_gmail_address()
        if not recipient:
            return OpsResult(False, "Could not resolve the connected Gmail address")
        return self.run_action(
            "GMAIL_SEND_EMAIL",
            {
                "recipient_email": recipient,
                "subject": subject[:200],
                "body": body[:15000],
            },
        )

    def create_linear_issue(self, title: str, description: str, team_id: str = "", project_id: str = "") -> OpsResult:
        args: Dict[str, Any] = {"team_id": team_id, "title": title, "description": description}
        if project_id:
            args["project_id"] = project_id
        if self.demo:
            return OpsResult(True, f"[demo] Linear: {title}")
        return self.run_action("LINEAR_CREATE_LINEAR_ISSUE", args)

    def github_upsert_file(self, owner: str, repo: str, path: str, content: str, message: str) -> OpsResult:
        if self.demo:
            return OpsResult(True, f"[demo] GitHub {owner}/{repo}:{path}")
        return self.run_action(
            "GITHUB_CREATE_OR_UPDATE_FILE_CONTENTS",
            {"owner": owner, "repo": repo, "path": path, "message": message, "content": content},
        )

    def github_create_file(self, path: str, content: str, message: str) -> OpsResult:
        return self.github_upsert_file(self.secrets.github_owner, self.secrets.github_repo, path, content, message)
