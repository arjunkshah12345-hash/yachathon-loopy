"""Firecrawl — deep page scrape via Composio."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, TYPE_CHECKING

from circular.config import UserSecrets

if TYPE_CHECKING:
    from circular.integrations.composio_ops import ComposioOps

logger = logging.getLogger(__name__)


@dataclass
class CrawlPage:
    url: str
    markdown: str
    title: str = ""


@dataclass
class FirecrawlBundle:
    pages: List[CrawlPage] = field(default_factory=list)

    def to_context_block(self) -> str:
        lines = ["## Firecrawl deep research (via Composio)"]
        for p in self.pages[:6]:
            lines.append(f"\n### {p.title or p.url}\n{p.markdown[:2500]}")
        return "\n".join(lines)


def _dig(obj: Any, *keys: str, default: Any = "") -> Any:
    cur = obj
    for k in keys:
        if isinstance(cur, dict):
            cur = cur.get(k, default)
        else:
            return default
    return cur if cur is not None else default


def _parse_scrape_payload(data: Any, url: str) -> Optional[CrawlPage]:
    if not data:
        return None
    if isinstance(data, str):
        return CrawlPage(url=url, markdown=data[:8000])
    if not isinstance(data, dict):
        return CrawlPage(url=url, markdown=str(data)[:8000])

    inner = data.get("data", data)
    if isinstance(inner, list) and inner:
        inner = inner[0]
    if not isinstance(inner, dict):
        return None

    md = (
        inner.get("markdown")
        or inner.get("content")
        or _dig(inner, "scrape", "markdown")
        or ""
    )
    if not md and isinstance(inner.get("scrape"), dict):
        md = inner["scrape"].get("markdown", "")

    meta = inner.get("metadata") or inner.get("meta") or {}
    if not isinstance(meta, dict):
        meta = {}
    title = meta.get("title") or inner.get("title") or url

    if not md:
        return None
    return CrawlPage(url=url, title=str(title), markdown=str(md)[:8000])


class FirecrawlResearch:
    """Scrape URLs through Composio's Firecrawl toolkit."""

    def __init__(
        self,
        secrets: UserSecrets,
        composio: Optional["ComposioOps"] = None,
        demo: bool = False,
    ):
        self.secrets = secrets
        self.composio = composio
        self.demo = demo
        if not self.demo and (not composio or composio.demo):
            raise ValueError(
                "Firecrawl runs via Composio — add Composio API key and connect Firecrawl at app.composio.dev"
            )

    def scrape_urls(self, urls: List[str]) -> FirecrawlBundle:
        targets = [u for u in urls[:5] if u.startswith("http")]
        if self.demo:
            return FirecrawlBundle(
                pages=[
                    CrawlPage(
                        url=u,
                        title=f"Demo page {i + 1}",
                        markdown=f"Sample scraped content from {u} (Composio Firecrawl demo).",
                    )
                    for i, u in enumerate(targets[:3])
                ]
            )
        if not targets:
            return FirecrawlBundle()

        assert self.composio is not None
        pages: List[CrawlPage] = []

        if len(targets) > 1:
            pages = self._batch_scrape(targets)
        if not pages:
            for url in targets:
                page = self._scrape_one(url)
                if page:
                    pages.append(page)
        return FirecrawlBundle(pages=pages)

    def _batch_scrape(self, urls: List[str]) -> List[CrawlPage]:
        assert self.composio is not None
        r = self.composio.run_action(
            "FIRECRAWL_BATCH_SCRAPE",
            {"urls": urls, "formats": ["markdown"], "onlyMainContent": True},
        )
        if not r.success:
            logger.debug("batch scrape failed: %s", r.detail)
            return []

        pages: List[CrawlPage] = []
        raw = r.data
        items = (
            raw.get("data")
            or raw.get("results")
            or raw.get("scrapes")
            or raw.get("items")
            or []
        )
        if isinstance(items, dict):
            items = items.get("data", []) or items.get("results", [])
        if isinstance(items, list):
            for i, item in enumerate(items):
                url = urls[i] if i < len(urls) else _dig(item, "url") or _dig(item, "sourceURL") or ""
                page = _parse_scrape_payload(item, str(url))
                if page:
                    pages.append(page)
        if pages:
            return pages

        job_id = _dig(raw, "id") or _dig(raw, "jobId") or _dig(raw, "data", "id")
        if job_id:
            return self._poll_batch(str(job_id), urls)
        return []

    def _poll_batch(self, job_id: str, urls: List[str], attempts: int = 12) -> List[CrawlPage]:
        assert self.composio is not None
        import time

        for _ in range(attempts):
            r = self.composio.run_action("FIRECRAWL_BATCH_SCRAPE_GET", {"id": job_id})
            if not r.success:
                break
            status = str(_dig(r.data, "status") or _dig(r.data, "data", "status")).lower()
            items = _dig(r.data, "data") or _dig(r.data, "results") or []
            if isinstance(items, dict):
                items = items.get("data", []) or items.get("results", [])
            if status in ("completed", "done", "success") and isinstance(items, list):
                pages: List[CrawlPage] = []
                for i, item in enumerate(items):
                    url = urls[i] if i < len(urls) else _dig(item, "url") or ""
                    page = _parse_scrape_payload(item, str(url))
                    if page:
                        pages.append(page)
                return pages
            time.sleep(2)
        return []

    def _scrape_one(self, url: str) -> Optional[CrawlPage]:
        assert self.composio is not None
        r = self.composio.run_action(
            "FIRECRAWL_SCRAPE",
            {"url": url, "formats": ["markdown"], "onlyMainContent": True, "timeout": 60000},
        )
        if not r.success:
            logger.debug("scrape %s failed: %s", url, r.detail)
            return None
        return _parse_scrape_payload(r.data, url)
