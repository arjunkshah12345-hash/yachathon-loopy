"""Composio — GitHub, Linear, Slack, Gmail (SDK v1 tools.execute)."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from circular.config import UserSecrets

logger = logging.getLogger(__name__)

TOOLKITS = ["github", "linear", "slack", "gmail", "firecrawl"]


@dataclass
class OpsResult:
    success: bool
    detail: str
    data: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {"success": self.success, "detail": self.detail, "data": self.data}


class ComposioOps:
    def __init__(self, secrets: UserSecrets, demo: bool = False):
        self.secrets = secrets
        self.demo = demo or not secrets.composio_api_key.strip()
        self._composio = None

    @property
    def composio(self):
        if self._composio is None:
            from composio import Composio

            self._composio = Composio(api_key=self.secrets.composio_api_key)
        return self._composio

    def _user_id_for(self, slug: str) -> str:
        if slug.startswith("FIRECRAWL_"):
            fc = self.secrets.composio_firecrawl_user_id.strip()
            if fc:
                return fc
        return self.secrets.composio_user_id

    def run_action(self, slug: str, arguments: Dict[str, Any]) -> OpsResult:
        if self.demo:
            return OpsResult(True, f"[demo] {slug}", {"demo": True, "arguments": arguments})
        try:
            resp = self.composio.tools.execute(
                slug,
                arguments,
                user_id=self._user_id_for(slug),
                dangerously_skip_version_check=True,
            )
            data = self._unwrap(resp)
            ok = bool(getattr(resp, "successful", True))
            if isinstance(data, dict) and data.get("error"):
                ok = False
            return OpsResult(ok, slug, data if isinstance(data, dict) else {"result": data})
        except Exception as e:
            logger.warning("Composio %s failed: %s", slug, e)
            return OpsResult(False, str(e))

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
            return [
                "## GitHub\nConnected — repo management available",
                "## Linear\nConnected — project + issue tracking available",
                "## Gmail\nConnected — progress notifications enabled",
                "## Firecrawl\nConnected — deep scrape via Composio",
            ]
        blocks: List[str] = []
        for slug in TOOLKITS:
            try:
                tools = self.composio.tools.get_raw_composio_tools(toolkits=[slug], limit=1)
                if tools:
                    blocks.append(f"## {slug.title()}\nConnected via Composio — toolkit ready.")
            except Exception as e:
                logger.debug("composio probe %s: %s", slug, e)
                blocks.append(f"## {slug.title()}\nConnect in Composio dashboard.")
        return blocks or [
            "## Composio\nConnect GitHub, Linear, Slack, Gmail, and Firecrawl at https://app.composio.dev"
        ]

    def resolve_linear_team_id(self) -> str:
        tid = self.secrets.linear_team_id.strip()
        if tid:
            return tid
        if self.demo:
            return "demo-team-id"
        r = self.run_action("LINEAR_GET_ALL_LINEAR_TEAMS", {})
        teams = r.data.get("teams") or r.data.get("data") or r.data.get("nodes") or []
        if isinstance(teams, dict):
            teams = (
                teams.get("items", [])
                or teams.get("nodes", [])
                or teams.get("teams", [])
            )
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

    def notify_slack(self, message: str, channel_id: str = "") -> OpsResult:
        channel = channel_id or self.secrets.slack_channel_id
        if self.demo:
            return OpsResult(True, f"[demo] Slack → {channel or '#general'}")
        return self.run_action(
            "SLACK_SENDS_A_MESSAGE_TO_A_CHANNEL",
            {"channel": channel, "text": message[:4000]},
        )

    def send_gmail(self, subject: str, body: str, to: str = "me") -> OpsResult:
        if self.demo:
            return OpsResult(True, f"[demo] Gmail to {to}: {subject}")
        recipient = to if to != "me" else self.secrets.gmail_notify_to or "me"
        return self.run_action(
            "GMAIL_SEND_EMAIL",
            {
                "recipient_email": recipient,
                "subject": subject[:200],
                "body": body[:15000],
            },
        )

    def create_linear_issue(self, title: str, description: str, team_id: str = "", project_id: str = "") -> OpsResult:
        tid = team_id or self.secrets.linear_team_id
        args: Dict[str, Any] = {"team_id": tid, "title": title, "description": description}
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
            {
                "owner": owner,
                "repo": repo,
                "path": path,
                "message": message,
                "content": content,
            },
        )

    def github_create_file(self, path: str, content: str, message: str) -> OpsResult:
        owner = self.secrets.github_owner
        repo = self.secrets.github_repo
        return self.github_upsert_file(owner, repo, path, content, message)
