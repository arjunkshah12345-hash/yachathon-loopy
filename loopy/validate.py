"""Validate the four pillars before a live run."""

from __future__ import annotations

from loopy.agents.runner import available_agents
from loopy.config import AgentKind, UserSecrets


class RunValidationError(Exception):
    pass


def validate_live_run(secrets: UserSecrets, agent: AgentKind) -> None:
    missing: list[str] = []

    if not secrets.composio_api_key.strip():
        missing.append("Composio API key")
    if not secrets.composio_user_id.strip():
        missing.append("Composio user ID")
    for label, value in (
        ("GitHub Auth Config ID", secrets.composio_github_auth_config_id),
        ("Linear Auth Config ID", secrets.composio_linear_auth_config_id),
        ("Gmail Auth Config ID", secrets.composio_gmail_auth_config_id),
        ("Firecrawl Auth Config ID", secrets.composio_firecrawl_auth_config_id),
    ):
        if not value.strip():
            missing.append(label)
        elif not value.strip().startswith("ac_"):
            missing.append(f"valid {label} (must start with ac_)")
    if not secrets.tavily_api_key.strip():
        missing.append("Tavily")
    if not secrets.nebius_api_key.strip():
        missing.append("Nebius")

    agents = {a["id"]: a for a in available_agents()}
    info = agents.get(agent)
    if info and not info.get("available"):
        missing.append(f"{agent} CLI not on PATH")

    if missing:
        raise RunValidationError(
            "Live run needs connected Composio toolkits + Tavily + Nebius + a coding agent. Missing: "
            + "; ".join(missing)
        )
