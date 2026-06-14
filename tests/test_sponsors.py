"""Sponsor integration map for Ship Receipt."""

from loopy.config import UserSecrets
from loopy.sponsors import build_sponsor_integrations


def test_sponsor_integrations_includes_core():
    rows = build_sponsor_integrations(UserSecrets(tavily_api_key="x", nebius_api_key="y", mem0_api_key="m"))
    names = {r["sponsor"] for r in rows}
    assert "Tavily" in names
    assert "Mem0" in names
    assert "Nebius Token Factory" in names
    assert "Composio" in names


def test_sdk_template_adds_stripe():
    rows = build_sponsor_integrations(UserSecrets(), template_id="stripe-saas")
    assert any(r["sponsor"] == "Stripe" for r in rows)
