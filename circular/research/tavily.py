"""Tavily — web research for product ideation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from circular.config import UserSecrets


@dataclass
class SearchHit:
    title: str
    url: str
    content: str
    score: float = 0.0


@dataclass
class TavilyBundle:
    query: str
    hits: List[SearchHit] = field(default_factory=list)
    answer: Optional[str] = None

    def to_context_block(self) -> str:
        lines = [f"## Tavily: {self.query}"]
        if self.answer:
            lines.append(f"**Synthesis:** {self.answer}")
        for i, h in enumerate(self.hits[:8], 1):
            lines.append(f"\n### [{i}] {h.title}\n{h.url}\n{h.content[:1200]}")
        return "\n".join(lines)


class TavilyResearch:
    def __init__(self, secrets: UserSecrets, demo: bool = False):
        self.secrets = secrets
        self.demo = demo
        if not self.demo and not secrets.tavily_api_key.strip():
            raise ValueError("Tavily API key required — add it in API keys or set CIRCULAR_DEMO=1")
        self._client = None

    @property
    def client(self):
        if self._client is None:
            from tavily import TavilyClient

            self._client = TavilyClient(api_key=self.secrets.tavily_api_key)
        return self._client

    def search_ideas(self, seed: str = "") -> TavilyBundle:
        query = seed.strip() or "best micro-SaaS software ideas to build in 2026 AI agents"
        if self.demo:
            return TavilyBundle(
                query=query,
                answer="Local dev tools, AI agent memory layers, and vertical workflow automation are top opportunities.",
                hits=[
                    SearchHit("AI agent tooling gap", "https://example.com/agents", "Builders need local-first agent stacks.", 0.9),
                    SearchHit("Micro-SaaS for developers", "https://example.com/saas", "CLI-first tools with Composio integrations win.", 0.85),
                ],
            )
        resp = self.client.search(query, search_depth="advanced", max_results=8, include_answer=True)
        hits = [
            SearchHit(title=h.get("title", ""), url=h.get("url", ""), content=h.get("content", ""), score=h.get("score", 0))
            for h in resp.get("results", [])
        ]
        return TavilyBundle(query=query, hits=hits, answer=resp.get("answer"))

    def refine_idea(self, idea: str) -> TavilyBundle:
        q = f"market validation and competitors for: {idea}"
        return self.search_ideas(q)
