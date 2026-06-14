"""Local configuration — four pillars: Composio, Tavily, Nebius, coding agent."""

from __future__ import annotations

import json
import shutil
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from loopy.agents.registry import normalize_agent

CONFIG_DIR = Path.home() / ".loopy"
CONFIG_FILE = CONFIG_DIR / "config.json"
PROJECTS_DIR = CONFIG_DIR / "projects"

AgentKind = str


class UserSecrets(BaseModel):
    """Four user-facing choices — everything else is optional advanced config."""

    # 1 — Composio (Firecrawl, GitHub, Linear, Gmail)
    composio_api_key: str = ""
    composio_user_id: str = "loopy-user-001"
    composio_github_auth_config_id: str = ""
    composio_linear_auth_config_id: str = ""
    composio_gmail_auth_config_id: str = ""
    composio_firecrawl_auth_config_id: str = ""

    # Legacy optional overrides kept for backwards-compatible config loading.
    composio_firecrawl_user_id: str = ""
    linear_team_id: str = ""
    github_owner: str = ""
    github_repo: str = ""
    gmail_notify_to: str = "me"
    webhook_url: str = ""
    webhook_secret: str = ""

    ship_mode: Literal["push", "pr"] = "pr"

    # Scheduler / portfolio queue
    schedule_enabled: bool = False
    schedule_interval_hours: int = 24

    # 2 — Tavily
    tavily_api_key: str = ""

    # 3 — Nebius
    nebius_api_key: str = ""
    nebius_base_url: str = "https://api.tokenfactory.nebius.com/v1/"
    nebius_model: str = "meta-llama/Llama-3.3-70B-Instruct"

    # 4 — Coding agent
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    default_agent: AgentKind = "codex"

    @field_validator("default_agent")
    @classmethod
    def _validate_default_agent(cls, v: str) -> str:
        try:
            return normalize_agent(v)
        except ValueError:
            return "codex"

    # Mem0 — persistent semantic memory (pairs with SuperCompress per turn)
    mem0_api_key: str = ""
    mem0_enabled: bool = True

    # Loop tuning
    memory_budget: float = 0.35
    max_turn_budget: int = 200

    # Parallel agents + deploy
    parallel_agents: bool = False
    secondary_agent: str = "claude"
    deploy_target: Literal["auto", "vercel", "railway", "none"] = "auto"
    vercel_token: str = ""

    # Concurrent builds + agent quota failover
    max_concurrent_runs: int = 3
    agent_usage_warn_pct: float = 75.0
    agent_usage_critical_pct: float = 90.0
    agent_usage_failover_pct: float = 90.0
    agent_failover_enabled: bool = True
    agent_fallback: str = "codex"

    model_config = ConfigDict(extra="ignore")

    @field_validator(
        "linear_team_id",
        "github_owner",
        "github_repo",
        "composio_firecrawl_user_id",
        mode="before",
    )
    @classmethod
    def remove_deprecated_ui_sentinels(cls, value: object) -> object:
        return "" if value == "__composio__" else value

    def schedule_state_file(self) -> Path:
        return CONFIG_DIR / "schedule_state.json"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    loopy_host: str = "127.0.0.1"
    loopy_port: int = 8787
    loopy_demo: bool = Field(default=False, validation_alias="LOOPY_DEMO")


def _migrate_legacy_data() -> None:
    if CONFIG_DIR.exists():
        return
    legacy_factory = Path.home() / ".software-factory"
    if not legacy_factory.exists():
        return
    try:
        shutil.copytree(legacy_factory, CONFIG_DIR)
    except Exception:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_secrets() -> UserSecrets:
    ensure_dirs()
    if CONFIG_FILE.exists():
        data = json.loads(CONFIG_FILE.read_text())
        return UserSecrets.model_validate(data)
    legacy = Path.home() / ".software-factory" / "config.json"
    if legacy.exists():
        return UserSecrets.model_validate(json.loads(legacy.read_text()))
    return UserSecrets()


def save_secrets(secrets: UserSecrets) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(secrets.model_dump_json(indent=2))


def ensure_dirs() -> None:
    _migrate_legacy_data()
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    import os

    if os.environ.get("FACTORY_DEMO") == "1" or os.environ.get("LOOPY_DEMO") == "1":
        return s.model_copy(update={"loopy_demo": True})
    return s