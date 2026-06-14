"""Ship Receipt — proof-of-ship payload for dashboard and webhooks."""

from __future__ import annotations

from typing import Any, Dict, Optional

from loopy.integrations.deploy import DeployResult


def build_ship_receipt(
    *,
    idea: str,
    product_name: str,
    tagline: str,
    turns: int,
    build_complete: bool,
    tracking: Dict[str, Any],
    completion: Dict[str, Any],
    deploy: Optional[DeployResult] = None,
    memory: Optional[Dict[str, Any]] = None,
    agents: Optional[list[str]] = None,
    sponsor_integrations: Optional[list[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    gmail = completion.get("final_gmail") or {}
    gmail_ok = bool(gmail.get("success") if isinstance(gmail, dict) else getattr(gmail, "success", False))
    pr_url = completion.get("pr_url") or ""
    deploy_url = deploy.url if deploy and deploy.success else ""
    deploy_provider = deploy.provider if deploy else ""

    return {
        "idea": idea,
        "product_name": product_name or idea[:80],
        "tagline": tagline,
        "turns": turns,
        "build_complete": build_complete,
        "github_url": tracking.get("github_url") or "",
        "pr_url": pr_url,
        "linear_url": tracking.get("linear_project_url") or "",
        "linear_project": tracking.get("linear_project_name") or "",
        "gmail_sent": gmail_ok,
        "gmail_subject": gmail.get("message", "")[:120] if isinstance(gmail, dict) else "",
        "deploy_url": deploy_url,
        "deploy_provider": deploy_provider,
        "deploy_message": deploy.message[:200] if deploy else "",
        "agents": agents or [],
        "memory_savings_pct": (memory or {}).get("kv_savings_pct"),
        "mem0_recalled": (memory or {}).get("mem0_recalled"),
        "sponsor_integrations": sponsor_integrations or [],
        "live_url": deploy_url or pr_url or tracking.get("github_url") or "",
    }
