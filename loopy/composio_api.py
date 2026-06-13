"""FastAPI routes for Composio Auth Config onboarding."""

from __future__ import annotations

from typing import Dict

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from loopy.config import load_secrets
from loopy.integrations.composio_connections import ComposioConnectionManager

router = APIRouter(prefix="/api/composio", tags=["composio"])


class ConnectRequest(BaseModel):
    toolkit: str
    callback_url: str


def onboarding_status() -> Dict[str, object]:
    secrets = load_secrets()
    core = {
        "tavily": bool(secrets.tavily_api_key.strip()),
        "nebius": bool(secrets.nebius_api_key.strip()),
        "composio": bool(secrets.composio_api_key.strip()),
        "composio_user_id": bool(secrets.composio_user_id.strip()),
    }
    auth_configs = {
        slug: bool(spec.auth_config_id)
        for slug, spec in ComposioConnectionManager(secrets).specs().items()
    }
    connections = {"ready": False, "connections": {}}
    if all(core.values()) and all(auth_configs.values()):
        connections = ComposioConnectionManager(secrets).status()
    complete = all(core.values()) and all(auth_configs.values()) and bool(connections.get("ready"))
    return {
        "complete": complete,
        "core": core,
        "auth_configs": auth_configs,
        "connections": connections.get("connections", {}),
    }


@router.get("/onboarding")
def get_onboarding_status() -> Dict[str, object]:
    return onboarding_status()


@router.get("/connections")
def connection_status() -> Dict[str, object]:
    try:
        return ComposioConnectionManager(load_secrets()).status()
    except Exception as exc:
        raise HTTPException(502, f"Could not check Composio connections: {exc}") from exc


@router.post("/connect")
def connect(body: ConnectRequest) -> Dict[str, str]:
    try:
        return ComposioConnectionManager(load_secrets()).connect_link(
            body.toolkit, body.callback_url
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(502, f"Could not create Composio Connect Link: {exc}") from exc


def ensure_composio_ready() -> None:
    state = ComposioConnectionManager(load_secrets()).status()
    if state.get("ready"):
        return
    connections = state.get("connections", {})
    pending = [
        slug.title()
        for slug, item in connections.items()
        if not item.get("configured") or not item.get("connected")
    ]
    raise HTTPException(
        400,
        "Connect all required Composio integrations before starting: " + ", ".join(pending),
    )
