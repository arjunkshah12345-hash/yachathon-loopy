"""Mem0 persistent memory — pairs with SuperCompress for a two-layer stack.

Mem0 stores and recalls semantic facts across runs (user, project, agent scope).
SuperCompress then trims the merged context window before each agent turn.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from loopy.config import UserSecrets

logger = logging.getLogger(__name__)

AGENT_ID = "loopy-orchestrator"

_DEMO_MEMORIES = [
    "Prefer pytest for Python projects; run tests before shipping.",
    "Push all source files each turn — not just markdown logs.",
    "When tests fail, fix the named failure before adding features.",
    "Small shippable increments map cleanly to Linear plan steps.",
]


@dataclass
class Mem0Recall:
    query: str
    memories: List[str] = field(default_factory=list)
    enabled: bool = False
    demo: bool = False

    @property
    def count(self) -> int:
        return len(self.memories)


def _extract_memory_text(item: Any) -> str:
    if isinstance(item, str):
        return item.strip()
    if isinstance(item, dict):
        for key in ("memory", "text", "content", "data"):
            val = item.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
    return ""


class Mem0Bridge:
    """Hosted Mem0 client with demo fallback when no API key is configured."""

    def __init__(self, secrets: UserSecrets, *, demo: bool = False):
        self.secrets = secrets
        self.demo = demo or not secrets.mem0_api_key.strip()
        self._client: Any = None

    @property
    def enabled(self) -> bool:
        if not self.secrets.mem0_enabled:
            return False
        return self.demo or bool(self.secrets.mem0_api_key.strip())

    def _user_id(self) -> str:
        return (self.secrets.composio_user_id or "loopy-user").strip()

    def _client_or_none(self) -> Any:
        if self.demo or not self.secrets.mem0_api_key.strip():
            return None
        if self._client is not None:
            return self._client
        try:
            from mem0 import MemoryClient
        except ImportError:
            logger.warning("mem0ai not installed — Mem0 recall disabled")
            return None
        try:
            self._client = MemoryClient(api_key=self.secrets.mem0_api_key.strip())
        except Exception as exc:
            logger.warning("Mem0 client init failed: %s", exc)
            return None
        return self._client

    def recall(
        self,
        query: str,
        *,
        project_id: str = "",
        run_id: str = "",
        limit: int = 8,
    ) -> Mem0Recall:
        if not self.enabled:
            return Mem0Recall(query=query, enabled=False)

        if self.demo:
            hits = _DEMO_MEMORIES[: min(limit, len(_DEMO_MEMORIES))]
            return Mem0Recall(query=query, memories=hits, enabled=True, demo=True)

        client = self._client_or_none()
        if client is None:
            return Mem0Recall(query=query, enabled=False)

        filters: Dict[str, str] = {"user_id": self._user_id()}
        if project_id:
            filters["run_id"] = project_id
        try:
            raw = client.search(query, filters=filters, top_k=limit)
        except Exception as exc:
            logger.warning("Mem0 search failed: %s", exc)
            return Mem0Recall(query=query, enabled=True)

        items = raw if isinstance(raw, list) else raw.get("results", []) if isinstance(raw, dict) else []
        memories: List[str] = []
        for item in items:
            text = _extract_memory_text(item)
            if text:
                memories.append(text)
        return Mem0Recall(query=query, memories=memories[:limit], enabled=True)

    def store_messages(
        self,
        messages: List[Dict[str, str]],
        *,
        project_id: str = "",
        run_id: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        if not self.enabled or not messages:
            return False
        if self.demo:
            return True

        client = self._client_or_none()
        if client is None:
            return False

        kwargs: Dict[str, Any] = {
            "user_id": self._user_id(),
            "agent_id": AGENT_ID,
            "metadata": metadata or {},
        }
        if project_id:
            kwargs["run_id"] = project_id
        if run_id:
            kwargs["metadata"] = {**(metadata or {}), "loopy_run_id": run_id}
        try:
            client.add(messages, **kwargs)
            return True
        except Exception as exc:
            logger.warning("Mem0 add failed: %s", exc)
            return False

    def store_turn(
        self,
        *,
        project_id: str,
        run_id: str,
        turn: int,
        idea: str,
        reason: str,
        follow_up: str = "",
        qa_summary: str = "",
        agent_excerpt: str = "",
    ) -> bool:
        parts = [f"Turn {turn} on project {idea[:120]}:", f"Route: {reason[:300]}"]
        if follow_up:
            parts.append(f"Next task: {follow_up[:400]}")
        if qa_summary:
            parts.append(f"QA: {qa_summary[:400]}")
        if agent_excerpt:
            parts.append(f"Agent: {agent_excerpt[:500]}")
        content = "\n".join(parts)
        return self.store_messages(
            [
                {"role": "user", "content": f"What happened on turn {turn}?"},
                {"role": "assistant", "content": content},
            ],
            project_id=project_id,
            run_id=run_id,
            metadata={"turn": turn, "kind": "turn_lesson"},
        )

    def store_setup(
        self,
        *,
        project_id: str,
        run_id: str,
        idea: str,
        plan: str,
        product_name: str = "",
    ) -> bool:
        snippet = plan.strip()[:1200]
        content = f"Project kickoff — {idea}\nProduct: {product_name or idea}\nPlan:\n{snippet}"
        return self.store_messages(
            [
                {"role": "user", "content": f"Remember setup for {idea[:120]}"},
                {"role": "assistant", "content": content},
            ],
            project_id=project_id,
            run_id=run_id,
            metadata={"kind": "setup"},
        )

    @staticmethod
    def to_context_block(recall: Mem0Recall) -> str:
        if not recall.memories:
            return ""
        lines = ["## Mem0 recall (persistent memory — before SuperCompress)"]
        for mem in recall.memories:
            lines.append(f"- {mem}")
        return "\n".join(lines)
