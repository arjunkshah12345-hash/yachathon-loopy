"""API test for the live memory-stack detection endpoint used by onboarding."""

from fastapi.testclient import TestClient

from loopy.config import UserSecrets
from loopy.server import app


def test_memory_status_endpoint_returns_expected_keys(monkeypatch):
    # Deterministic: no real config.
    monkeypatch.setattr("loopy.server.load_secrets", lambda: UserSecrets())

    client = TestClient(app)
    resp = client.get("/api/memory/status")
    assert resp.status_code == 200

    data = resp.json()
    assert "setting" in data
    assert "resolved" in data
    assert "available" in data

    # auto is the default global setting.
    assert data["setting"] == "auto"
    # available probes each pluggable backend.
    assert set(data["available"]) == {"mem0", "supermemory"}


def test_memory_status_endpoint_reflects_pinned_provider(monkeypatch):
    monkeypatch.setattr(
        "loopy.server.load_secrets",
        lambda: UserSecrets(memory_provider="off"),
    )

    client = TestClient(app)
    data = client.get("/api/memory/status").json()
    assert data["setting"] == "off"
    assert data["resolved"] == "off"
