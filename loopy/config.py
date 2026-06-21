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

    # Persistent memory backend (pairs with SuperCompress per turn).
    # Set once at install; carries forward to every run. "auto" probes for an
    # already-installed stack so existing users keep their own memory.
    memory_provider: Literal["auto", "mem0", "supermemory", "off"] = "auto"

    # Mem0 — hosted semantic memory
    mem0_api_key: str = ""
    mem0_enabled: bool = True

    # Supermemory — hosted memory API (api.supermemory.ai)
    supermemory_api_key: str = ""

    @field_validator("memory_provider", mode="before")
    @classmethod
    def _validate_memory_provider(cls, value: object) -> object:
        allowed = {"auto", "mem0", "supermemory", "off"}
        if isinstance(value, str):
            v = value.strip().lower().replace("_", "-")
            return v if v in allowed else "auto"
        return "auto"

    # Loop tuning
    memory_budget: float = 0.35
    max_turn_budget: int = 200

    # Work graph (the pivot) — tickets + agent bench + triggers. Off by default so
    # the legacy build factory is untouched until a user opts in.
    work_graph_enabled: bool = False

    # Auto-branch safety — on an existing repo with commits, build on a
    # dedicated `loopy/<slug>` branch so the user's main branch stays clean.
    auto_branch: bool = True

    # Parallel agents + deploy
    parallel_agents: bool = False
    secondary_agent: str = "claude"
    deploy_target: Literal["vercel", "none"] = "vercel"
    vercel_token: str = ""
    vercel_org_id: str = ""
    vercel_project_id: str = ""

    # Launch marketing — Resend (email) + Ayrshare (social posts & video)
    marketing_enabled: bool = False
    resend_api_key: str = ""
    resend_from: str = ""
    marketing_to: str = ""
    resend_segment_id: str = ""
    ayrshare_api_key: str = ""
    marketing_platforms: str = "twitter,linkedin"
    marketing_media_url: str = ""

    @field_validator("deploy_target", mode="before")
    @classmethod
    def migrate_deploy_target(cls, value: object) -> object:
        return "none" if value == "none" else "vercel"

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
    """Copy ~/.software-factory → ~/.loopy when missing; merge config keys when both exist."""
    legacy_factory = Path.home() / ".software-factory"
    if not legacy_factory.exists():
        return

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    if not CONFIG_FILE.exists():
        try:
            if not any(CONFIG_DIR.iterdir()):
                shutil.copytree(legacy_factory, CONFIG_DIR, dirs_exist_ok=True)
                return
        except Exception:
            pass

    legacy_cfg = legacy_factory / "config.json"
    if not legacy_cfg.exists():
        return

    try:
        legacy_data = json.loads(legacy_cfg.read_text())
    except json.JSONDecodeError:
        return

    current: dict = {}
    if CONFIG_FILE.exists():
        try:
            current = json.loads(CONFIG_FILE.read_text())
        except json.JSONDecodeError:
            current = {}

    merged = _merge_config_dicts(current, legacy_data)
    if merged != current:
        CONFIG_FILE.write_text(json.dumps(merged, indent=2))


def _merge_config_dicts(primary: dict, fallback: dict) -> dict:
    """Fill empty/missing keys in primary from fallback without overwriting set values."""
    out = dict(primary)
    for key, value in fallback.items():
        if key not in out:
            out[key] = value
            continue
        existing = out[key]
        if existing in (None, "") or (isinstance(existing, str) and not existing.strip()):
            out[key] = value
    return out


def _read_config_raw() -> dict:
    ensure_dirs()
    data: dict = {}
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text())
        except json.JSONDecodeError:
            data = {}
    legacy = Path.home() / ".software-factory" / "config.json"
    if legacy.exists():
        try:
            data = _merge_config_dicts(data, json.loads(legacy.read_text()))
        except json.JSONDecodeError:
            pass
    return data


def load_secrets() -> UserSecrets:
    ensure_dirs()
    data = _read_config_raw()
    if data:
        return UserSecrets.model_validate(data)
    return UserSecrets()


def save_secrets(secrets: UserSecrets) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    existing: dict = {}
    if CONFIG_FILE.exists():
        try:
            existing = json.loads(CONFIG_FILE.read_text())
        except json.JSONDecodeError:
            existing = {}
    merged = {**existing, **secrets.model_dump()}
    CONFIG_FILE.write_text(json.dumps(merged, indent=2))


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
