"""Tests for Mem0 + SuperCompress memory stack."""

from loopy.config import UserSecrets
from loopy.memory import Mem0Bridge, compress_for_turn, compress_with_memory_stack
from loopy.memory.mem0_bridge import Mem0Recall


def test_mem0_demo_recall():
    bridge = Mem0Bridge(UserSecrets(), demo=True)
    recall = bridge.recall("How should I ship Python?", project_id="proj-1")
    assert recall.enabled
    assert recall.demo
    assert recall.count >= 1
    block = Mem0Bridge.to_context_block(recall)
    assert "Mem0 recall" in block


def test_mem0_disabled_without_key():
    secrets = UserSecrets(mem0_enabled=False)
    bridge = Mem0Bridge(secrets, demo=False)
    recall = bridge.recall("test")
    assert not recall.enabled
    assert recall.count == 0


def test_compress_with_mem0_block():
    blocks = ["## Tavily\nAI agents need memory.", "## GitHub\nPR #1 open"]
    mem0_block = "## Mem0 recall\n- Prefer pytest before shipping."
    text, mem, stack = compress_with_memory_stack(
        blocks,
        "What to ship?",
        0.35,
        mem0_block,
        mem0_count=1,
    )
    assert mem.original_tokens > 0
    assert stack["mem0_recalled"] == 1
    assert stack["mem0_enabled"] is True
    assert stack["supercompress_policy"] == "SuperCompress"
    assert "Mem0 recall" in text or mem.kept_tokens > 0


def test_compress_for_turn_without_mem0():
    blocks = ["## Tavily\nAI agents need memory."]
    text, mem = compress_for_turn(blocks, "ship?", budget_ratio=0.35)
    assert text
    assert mem.policy_name == "SuperCompress"


def test_mem0_store_demo_noop():
    bridge = Mem0Bridge(UserSecrets(), demo=True)
    ok = bridge.store_turn(
        project_id="p1",
        run_id="r1",
        turn=1,
        idea="CLI tool",
        reason="Scaffold MVP",
    )
    assert ok is True


def test_mem0_to_context_block_empty():
    assert Mem0Bridge.to_context_block(Mem0Recall(query="x")) == ""
