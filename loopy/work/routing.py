"""Routing — decide whether new work spawns an agent or joins a running loop.

This is the brain behind "Loopy just keeps going". When a ticket arrives we ask a
single question: is an agent *already looping* on this work? If so we **append** the
ticket to that loop (no new agent, no duplicate run). If not, we **spawn**: trigger a
fresh agent of the right kind.

An agent counts as "looping on a repo" when any of these hold (strongest first):

  1. it is mid-run (`in_progress`) on that repo — append straight into its context
  2. it has queued (`todo`) work on that repo and matches the ticket's kind
  3. it owns a maintenance loop (an enabled ``cron`` trigger) covering that repo

Keeping this logic in one place means the API, the dispatcher, and the CLI all make
the same call, and it stays easy to unit-test without a coding agent in the loop.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Literal, Optional, Tuple, get_args

from loopy.work import store as wstore
from loopy.work.models import AgentDef, AgentKind, Ticket

RouteAction = Literal["append", "spawn", "manual"]

_KINDS = set(get_args(AgentKind))

# title/description keywords → agent kind, checked in priority order.
_KIND_KEYWORDS: List[Tuple[str, Tuple[str, ...]]] = [
    ("security", ("security", "vuln", "cve", "secret", "exploit", "auth bypass")),
    ("migration", ("migrat", "upgrade", "bump ", "codemod", "deprecat", "react 19")),
    ("performance", ("perf", "latency", "slow", "optimi", "throughput", "memory leak")),
    ("test", ("flaky", "unit test", "coverage", "regression", "add tests")),
    ("docs", ("docs", "documentation", "readme", "changelog", "docstring")),
    ("review", ("review", "code review")),
    ("debug", ("bug", "broken", "crash", "stack trace", "incident", "hotfix")),
]


@dataclass
class RoutingDecision:
    """Where a ticket should go, and why — surfaced to the board so it's explainable."""

    action: RouteAction
    kind: str
    agent_id: Optional[str] = None
    agent_name: str = ""
    reason: str = ""

    def to_dict(self) -> dict:
        return {
            "action": self.action,
            "kind": self.kind,
            "agent_id": self.agent_id,
            "agent_name": self.agent_name,
            "reason": self.reason,
        }


def infer_kind(ticket: Ticket) -> str:
    """Best-effort agent kind for a ticket from its labels, then keyword heuristics."""
    for label in ticket.labels or []:
        if label in _KINDS:
            return label
    text = f"{ticket.title} {ticket.description}".lower()
    for kind, keywords in _KIND_KEYWORDS:
        if any(kw in text for kw in keywords):
            return kind
    return "code"


def _can_touch(agent: AgentDef, repo: str) -> bool:
    return not repo or agent.can_touch_repo(repo)


def _loop_score(agent: AgentDef, repo: str, kind: str) -> Tuple[int, str]:
    """How strongly is ``agent`` already looping on this repo? 0 = not a loop."""
    same_repo = lambda t: (not repo) or (t.repo == repo)
    owned = wstore.list_tickets(assignee_id=agent.id)

    if any(t.status == "in_progress" and same_repo(t) for t in owned):
        return 5, f"{agent.name} is mid-run on {repo or 'this work'} — task appended to its loop"

    score, reason = 0, ""
    kind_match = agent.kind == kind
    if kind_match and any(t.status == "todo" and same_repo(t) for t in owned):
        score, reason = 3, f"{agent.name} already has queued work here — appended to its queue"

    if kind_match and wstore.list_triggers(agent_id=agent.id, kind="cron", enabled_only=True):
        scoped = bool(repo) and repo in (agent.allowed_repos or [])
        s = 4 if scoped else 2
        if s > score:
            where = f" on {repo}" if scoped else ""
            score, reason = s, f"{agent.name} runs a maintenance loop{where} — appended"
    return score, reason


def route_ticket(ticket: Ticket, *, kind: Optional[str] = None, prefer_loop: bool = True) -> RoutingDecision:
    """Decide how a ticket should be handled without mutating anything."""
    resolved_kind = kind or infer_kind(ticket)
    active = [a for a in wstore.list_agents() if a.status == "active" and _can_touch(a, ticket.repo)]

    if prefer_loop:
        scored = [(score, a, why) for a in active for score, why in [_loop_score(a, ticket.repo, resolved_kind)] if score > 0]
        if scored:
            scored.sort(key=lambda x: (x[0], x[1].created_at), reverse=True)
            _, agent, why = scored[0]
            return RoutingDecision("append", resolved_kind, agent.id, agent.name, why)

    target = next((a for a in active if a.kind == resolved_kind), None) or next(
        (a for a in active if a.kind == "code"), None
    )
    if target:
        scope = ticket.repo or "this repo"
        return RoutingDecision(
            "spawn", resolved_kind, target.id, target.name,
            f"No active loop on {scope} — triggering {target.name}",
        )

    return RoutingDecision(
        "manual", resolved_kind, None, "",
        "No eligible agent — seed a bench or assign one manually",
    )


def apply_routing(ticket: Ticket, decision: RoutingDecision) -> Optional[Ticket]:
    """Assign the ticket per a decision and mark it actionable. No-op for ``manual``."""
    if decision.action == "manual" or not decision.agent_id:
        return wstore.get_ticket(ticket.id)
    wstore.assign_ticket(ticket.id, assignee_type="agent", assignee_id=decision.agent_id)
    updated = wstore.set_ticket_status(ticket.id, "todo")

    from loopy.work import audit

    audit.record(
        "ticket.routed",
        "ticket",
        ticket.id,
        actor=decision.agent_id,
        actor_type="system",
        detail={"action": decision.action, "kind": decision.kind, "reason": decision.reason},
        org_id=ticket.org_id,
        team_id=ticket.team_id,
        user_id=ticket.user_id,
    )
    return updated


def auto_route(ticket: Ticket, *, kind: Optional[str] = None) -> RoutingDecision:
    """Route + assign in one call. Returns the decision for the caller to surface."""
    decision = route_ticket(ticket, kind=kind)
    apply_routing(ticket, decision)
    return decision
