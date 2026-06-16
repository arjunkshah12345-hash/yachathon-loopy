"""Launch marketing — Resend (email) + Ayrshare (social posts & video)."""

from __future__ import annotations

import html
import logging
import re
from dataclasses import dataclass, field
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

_RESEND_API = "https://api.resend.com"
_AYRSHARE_API = "https://api.ayrshare.com/api/post"
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PLATFORM_ALIASES = {
    "x": "twitter",
    "twitter": "twitter",
    "linkedin": "linkedin",
    "instagram": "instagram",
    "facebook": "facebook",
    "tiktok": "tiktok",
    "youtube": "youtube",
    "threads": "threads",
    "reddit": "reddit",
    "bluesky": "bluesky",
    "telegram": "telegram",
    "pinterest": "pinterest",
}


@dataclass
class MarketingResult:
    success: bool
    provider: str = ""
    message: str = ""
    broadcast_id: str = ""
    emails_sent: int = 0
    social_post_id: str = ""
    platforms: list[str] = field(default_factory=list)
    post_urls: list[str] = field(default_factory=list)
    channels: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "success": self.success,
            "provider": self.provider,
            "message": self.message,
            "broadcast_id": self.broadcast_id,
            "emails_sent": self.emails_sent,
            "social_post_id": self.social_post_id,
            "platforms": self.platforms,
            "post_urls": self.post_urls,
            "channels": self.channels,
        }


def _parse_recipients(raw: str) -> list[str]:
    return [part.strip() for part in (raw or "").split(",") if _EMAIL_RE.match(part.strip())]


def _parse_platforms(raw: str) -> list[str]:
    text = (raw or "").strip().lower()
    if not text or text == "all":
        return ["all"]
    out: list[str] = []
    for part in re.split(r"[\s,]+", text):
        key = part.strip().lower()
        if not key:
            continue
        mapped = _PLATFORM_ALIASES.get(key, key)
        if mapped not in out:
            out.append(mapped)
    return out or ["twitter", "linkedin"]


def build_launch_email_html(
    *,
    product_name: str,
    tagline: str,
    idea: str,
    deploy_url: str = "",
    github_url: str = "",
    pr_url: str = "",
) -> str:
    name = html.escape(product_name or idea[:80] or "our product")
    tag = html.escape(tagline or "")
    task = html.escape(idea[:500])
    links: list[str] = []
    if deploy_url:
        links.append(f'<li><a href="{html.escape(deploy_url)}">Try it live</a></li>')
    if pr_url:
        links.append(f'<li><a href="{html.escape(pr_url)}">Review the PR</a></li>')
    elif github_url:
        links.append(f'<li><a href="{html.escape(github_url)}">View on GitHub</a></li>')
    link_block = f"<ul>{''.join(links)}</ul>" if links else ""
    return f"""<!DOCTYPE html>
<html><body style="font-family:system-ui,sans-serif;line-height:1.5;color:#111">
<h1>{name} is ready</h1>
{f"<p><em>{tag}</em></p>" if tag else ""}
<p>We just shipped a new build:</p>
<blockquote style="border-left:3px solid #4a90a4;padding-left:12px;color:#333">{task}</blockquote>
{link_block}
<p style="color:#666;font-size:14px">Built with Loopy — your agent company on autopilot.</p>
</body></html>"""


def build_launch_social_post(
    *,
    product_name: str,
    tagline: str,
    idea: str,
    deploy_url: str = "",
    github_url: str = "",
    pr_url: str = "",
) -> str:
    """Short launch copy for social networks (character-limit friendly)."""
    name = product_name or idea[:60] or "New build"
    lines = [f"🚀 {name} just shipped!"]
    if tagline:
        lines.append(tagline[:200])
    elif idea:
        lines.append(idea[:200])
    link = deploy_url or pr_url or github_url
    if link:
        lines.append(link)
    lines.append("Built with Loopy ⚡")
    return "\n\n".join(lines)[:2800]


def _send_resend_email(
    *,
    api_key: str,
    from_addr: str,
    to_addrs: str,
    segment_id: str,
    subject: str,
    html_body: str,
) -> MarketingResult:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    subj = (subject or "We shipped something new").strip()

    with httpx.Client(timeout=30) as client:
        if segment_id.strip():
            payload = {
                "segment_id": segment_id.strip(),
                "from": from_addr,
                "subject": subj,
                "html": html_body,
                "send": True,
            }
            resp = client.post(f"{_RESEND_API}/broadcasts", headers=headers, json=payload)
            if resp.status_code >= 400:
                return MarketingResult(False, provider="resend", message=resp.text[:500])
            data = resp.json()
            bid = str(data.get("id") or data.get("data", {}).get("id") or "")
            return MarketingResult(
                True,
                provider="resend",
                message=f"Email broadcast sent to segment {segment_id.strip()}",
                broadcast_id=bid,
                emails_sent=1,
                channels=["email"],
            )

        recipients = _parse_recipients(to_addrs)
        if not recipients:
            return MarketingResult(
                False,
                provider="resend",
                message="No email recipients (set marketing_to or resend_segment_id)",
            )

        sent = 0
        last_id = ""
        for recipient in recipients:
            payload = {"from": from_addr, "to": [recipient], "subject": subj, "html": html_body}
            resp = client.post(f"{_RESEND_API}/emails", headers=headers, json=payload)
            if resp.status_code >= 400:
                return MarketingResult(False, provider="resend", message=f"{recipient}: {resp.text[:300]}")
            data = resp.json()
            last_id = str(data.get("id") or "")
            sent += 1
        return MarketingResult(
            True,
            provider="resend",
            message=f"Launch email sent to {sent} recipient(s)",
            broadcast_id=last_id,
            emails_sent=sent,
            channels=["email"],
        )


def _post_ayrshare(
    *,
    api_key: str,
    post_text: str,
    platforms: list[str],
    media_urls: list[str],
) -> MarketingResult:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload: dict = {"post": post_text, "platforms": platforms}
    media = [u for u in media_urls if u.startswith("https://")]
    if media:
        payload["mediaUrls"] = media

    with httpx.Client(timeout=60) as client:
        resp = client.post(_AYRSHARE_API, headers=headers, json=payload)
        if resp.status_code >= 400:
            return MarketingResult(False, provider="ayrshare", message=resp.text[:500])
        data = resp.json()

    status = str(data.get("status") or "")
    post_ids = data.get("postIds") or []
    urls = [str(p.get("postUrl")) for p in post_ids if isinstance(p, dict) and p.get("postUrl")]
    platforms_hit = [str(p.get("platform")) for p in post_ids if isinstance(p, dict) and p.get("platform")]
    errors = data.get("errors") or []
    ok = status in {"success", "scheduled"} and (post_ids or status == "scheduled")

    if not ok and errors:
        err_msg = "; ".join(
            str(e.get("message", e))[:120] for e in errors[:3] if isinstance(e, dict)
        )
        return MarketingResult(False, provider="ayrshare", message=err_msg or "Ayrshare post failed")

    msg = (
        f"Scheduled on {len(platforms_hit) or len(platforms)} platform(s)"
        if status == "scheduled"
        else f"Posted to {len(platforms_hit) or len(platforms)} platform(s)"
    )
    return MarketingResult(
        True,
        provider="ayrshare",
        message=msg,
        social_post_id=str(data.get("id") or ""),
        platforms=platforms_hit or platforms,
        post_urls=urls,
        channels=["social"],
    )


def launch_marketing(
    *,
    resend_api_key: str = "",
    resend_from: str = "",
    marketing_to: str = "",
    resend_segment_id: str = "",
    ayrshare_api_key: str = "",
    marketing_platforms: str = "twitter,linkedin",
    marketing_media_url: str = "",
    subject: str = "",
    html_body: str = "",
    social_post: str = "",
    demo: bool = False,
) -> MarketingResult:
    """Run launch marketing across configured channels (email + social)."""
    if demo:
        return MarketingResult(
            True,
            provider="loopy",
            message="[demo] Launch campaign queued (Resend email + Ayrshare social)",
            channels=["email", "social"],
            platforms=_parse_platforms(marketing_platforms),
        )

    email_ready = bool(resend_api_key.strip() and resend_from.strip())
    social_ready = bool(ayrshare_api_key.strip())
    if not email_ready and not social_ready:
        return MarketingResult(
            False,
            message="Marketing not configured — add Resend (email) and/or Ayrshare (social/video) keys",
        )

    results: list[MarketingResult] = []
    if email_ready:
        try:
            results.append(
                _send_resend_email(
                    api_key=resend_api_key.strip(),
                    from_addr=resend_from.strip(),
                    to_addrs=marketing_to,
                    segment_id=resend_segment_id,
                    subject=subject,
                    html_body=html_body,
                )
            )
        except httpx.HTTPError as exc:
            results.append(MarketingResult(False, provider="resend", message=str(exc)[:300]))

    if social_ready and social_post.strip():
        platforms = _parse_platforms(marketing_platforms)
        media = [marketing_media_url.strip()] if marketing_media_url.strip() else []
        try:
            results.append(
                _post_ayrshare(
                    api_key=ayrshare_api_key.strip(),
                    post_text=social_post,
                    platforms=platforms,
                    media_urls=media,
                )
            )
        except httpx.HTTPError as exc:
            results.append(MarketingResult(False, provider="ayrshare", message=str(exc)[:300]))

    if not results:
        return MarketingResult(False, message="No marketing channels ran")

    ok = any(r.success for r in results)
    channels: list[str] = []
    platforms: list[str] = []
    post_urls: list[str] = []
    messages: list[str] = []
    emails_sent = 0
    social_post_id = ""
    broadcast_id = ""

    for r in results:
        messages.append(f"{r.provider}: {r.message}")
        channels.extend(r.channels)
        platforms.extend(r.platforms)
        post_urls.extend(r.post_urls)
        emails_sent += r.emails_sent
        if r.social_post_id:
            social_post_id = r.social_post_id
        if r.broadcast_id:
            broadcast_id = r.broadcast_id

    return MarketingResult(
        ok,
        provider="multi" if len(results) > 1 else (results[0].provider if results else ""),
        message=" · ".join(messages),
        broadcast_id=broadcast_id,
        emails_sent=emails_sent,
        social_post_id=social_post_id,
        platforms=list(dict.fromkeys(platforms)),
        post_urls=post_urls,
        channels=list(dict.fromkeys(channels)),
    )
