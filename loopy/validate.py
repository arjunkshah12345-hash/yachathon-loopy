"""Validate the four pillars before a live run."""

from __future__ import annotations

from loopy.agents.runner import available_agents
from loopy.config import AgentKind, UserSecrets


class RunValidationError(Exception):
    pass


def validate_live_run(secrets: UserSecrets, agent: AgentKind) -> None:
    missing: list[str] = []

    if not secrets.composio_api_key.strip():
        missing.append("Composio (Firecrawl, GitHub, Linear, Gmail)")
    if not secrets.composio_user_id.strip():
        missing.append("Composio user ID")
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
            "Live run needs Composio + Tavily + Nebius + a coding agent. Missing: " + "; ".join(missing)
        )
