"""Pluggable memory backends — selection, probing, and fail-closed behaviour."""

import pytest

from loopy.config import UserSecrets
from loopy.memory import (
    Mem0Bridge,
    MemoryBridge,
    MemoryRecall,
    SupermemoryBridge,
    available_providers,
    build_memory_bridge,
    memory_status,
    resolve_provider,
)
from loopy.memory.base import DisabledBridge


# ── provider resolution ───────────────────────────────────────────────


def test_auto_falls_back_to_mem0_when_nothing_detected():
    assert resolve_provider(UserSecrets()) == "mem0"


def test_auto_prefers_mem0_when_keyed():
    sec = UserSecrets(mem0_api_key="m", supermemory_api_key="s")
    assert resolve_provider(sec) == "mem0"


def test_auto_picks_supermemory_when_only_it_is_keyed():
    sec = UserSecrets(supermemory_api_key="s", mem0_enabled=False)
    assert resolve_provider(sec) == "supermemory"


def test_explicit_provider_pins_choice():
    sec = UserSecrets(memory_provider="supermemory")
    assert resolve_provider(sec) == "supermemory"
    assert isinstance(build_memory_bridge(sec), SupermemoryBridge)


def test_off_disables_memory():
    sec = UserSecrets(memory_provider="off")
    assert resolve_provider(sec) == "off"
    bridge = build_memory_bridge(sec)
    assert isinstance(bridge, DisabledBridge)
    assert bridge.enabled is False
    assert bridge.recall("q").enabled is False


def test_invalid_provider_coerces_to_auto():
    assert UserSecrets(memory_provider="nonsense").memory_provider == "auto"


def test_available_providers_probes_each():
    avail = available_providers(UserSecrets(mem0_api_key="m"))
    assert avail == {"mem0": True, "supermemory": False}


# ── supermemory ───────────────────────────────────────────────────────


def test_supermemory_demo_recall():
    bridge = SupermemoryBridge(UserSecrets(), demo=True)
    recall = bridge.recall("how to ship?")
    assert recall.enabled and recall.demo and recall.count >= 1
    assert recall.provider == "supermemory"
    assert "Supermemory recall" in MemoryBridge.to_context_block(recall)


def test_supermemory_keyless_runs_in_demo():
    # Mirrors Mem0Bridge: no key falls back to demo memories rather than erroring.
    bridge = SupermemoryBridge(UserSecrets(), demo=False)
    assert bridge.available() is False
    assert bridge.demo is True
    assert bridge.recall("q").demo is True


def test_supermemory_recall_fails_closed(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("network down")

    monkeypatch.setattr("loopy.memory.supermemory_bridge.httpx.post", boom)
    bridge = SupermemoryBridge(UserSecrets(supermemory_api_key="sk"), demo=False)
    recall = bridge.recall("q", project_id="p1")
    assert recall.enabled is True  # provider is on...
    assert recall.count == 0  # ...but the outage yields nothing, no crash


def test_supermemory_store_fails_closed(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("network down")

    monkeypatch.setattr("loopy.memory.supermemory_bridge.httpx.post", boom)
    bridge = SupermemoryBridge(UserSecrets(supermemory_api_key="sk"), demo=False)
    ok = bridge.store_turn(project_id="p", run_id="r", turn=1, idea="x", reason="y")
    assert ok is False


def test_supermemory_recall_parses_results(monkeypatch):
    class FakeResp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"results": [{"memory": "uses pytest"}, {"chunks": [{"content": "ships small"}]}]}

    monkeypatch.setattr(
        "loopy.memory.supermemory_bridge.httpx.post", lambda *a, **k: FakeResp()
    )
    bridge = SupermemoryBridge(UserSecrets(supermemory_api_key="sk"), demo=False)
    recall = bridge.recall("q", project_id="p1")
    assert recall.memories == ["uses pytest", "ships small"]


# ── status summary ────────────────────────────────────────────────────


def test_memory_status_shape():
    status = memory_status(UserSecrets(memory_provider="supermemory", supermemory_api_key="s"))
    assert status["setting"] == "supermemory"
    assert status["resolved"] == "supermemory"
    assert status["label"] == "Supermemory"
    assert status["enabled"] is True
    assert set(status["available"]) == {"mem0", "supermemory"}


def test_to_context_block_empty_for_no_memories():
    assert MemoryBridge.to_context_block(MemoryRecall(query="x")) == ""
