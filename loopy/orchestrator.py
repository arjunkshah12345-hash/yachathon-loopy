"""Loopy orchestrator — smart routed multi-turn build loop."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from loopy.agents.runner import CodingAgentRunner, available_agents
from loopy.agents.registry import normalize_agent
from loopy.agents.usage import (
    detect_rate_limit,
    mark_exhausted,
    record_turn,
    resolve_agent_for_turn,
    should_skip_parallel_secondary,
)
from loopy.config import UserSecrets, get_settings
from loopy.events import publish
from loopy.integrations.composio_ops import ComposioOps
from loopy.integrations.deploy import DeployResult, deploy_project
from loopy.integrations.marketing import (
    MarketingResult,
    build_launch_email_html,
    build_launch_social_post,
    launch_marketing,
)
from loopy.integrations.project_tracker import ProjectTracker, TrackState
from loopy.manual_takeover import (
    drain_for_turn,
    steering_summary,
    to_context_block as manual_takeover_block,
)
from loopy.memory import build_memory_bridge, compress_with_memory_stack, provider_label
from loopy.nebius_client import (
    ProductBrand,
    TurnPlan,
    generate_brand,
    generate_edit_plan,
    generate_plan,
    generate_product_md,
    generate_turn_plan,
)
from loopy.templates import apply_template
from loopy.webhooks import fire_webhook
from loopy.integrations.git_sync import (
    ensure_working_branch,
    has_commits,
    is_git_repo,
    resolve_github_from_workdir,
    workdir_diff,
)
from loopy.research.firecrawl import FirecrawlResearch
from loopy.research.tavily import TavilyBundle, TavilyResearch
from loopy.review.qa import QABundle, run_qa_suite
from loopy.skills import load_skill_blocks, record_turn_lesson, skills_status
from loopy.ship_receipt import build_ship_receipt
from loopy.sponsors import build_sponsor_integrations
from loopy.store import Run, append_agent_log, get_project, update_project, update_run
from loopy.validate import RunValidationError, validate_live_run
from loopy.workdir import has_existing_sources, workdir_summary

logger = logging.getLogger(__name__)

SAFETY_MAX_TURNS = 200


def resolve_max_turns(secrets: UserSecrets, project, override: int | None = None) -> int:
    raw = override
    if raw is None:
        raw = getattr(project, "max_turn_budget", None)
    if raw is None:
        raw = secrets.max_turn_budget
    return min(SAFETY_MAX_TURNS, max(int(raw or 1), 1))

PIPELINE = [
    ("tavily", "Tavily", "Web research (once)"),
    ("firecrawl", "Firecrawl", "Deep scrape (once)"),
    ("composio", "Composio", "Connect sponsors"),
    ("plan", "Nebius", "Build plan"),
    ("brand", "Nebius", "Product name & repo"),
    ("ops", "Composio", "Ship notification"),
]

SETUP_PHASES = {"tavily", "firecrawl", "composio", "plan", "brand", "composio-setup"}


def _ts() -> str:
    return datetime.now(timezone.utc).isoformat()


def _pick_best_idea(tavily: TavilyBundle, seed: str) -> str:
    if seed.strip():
        return seed.strip()
    if tavily.answer:
        return tavily.answer.split(".")[0][:200]
    if tavily.hits:
        return tavily.hits[0].title
    return "Local-first developer automation tool"


def _integration_block(tracking: TrackState) -> str:
    lines = ["## GitHub & Composio (sponsor stack)"]
    if tracking.github_url:
        lines.append(
            f"- **GitHub repo:** {tracking.github_url}\n"
            "  - Commit and push all code each turn (`git add -A && commit && push`)."
        )
    if tracking.linear_project_url:
        lines.append(f"- **Linear project:** {tracking.linear_project_url}")
    return "\n".join(lines)


def _brand_block(brand: ProductBrand) -> str:
    if not brand.product_name and not brand.repo_slug:
        return ""
    return f"""## Brand (Nebius)
- **Product:** {brand.product_name}
- **Tagline:** {brand.tagline}
- Use in README, CLI, and user-facing copy.
"""


def _initial_agent_prompt(
    idea: str,
    plan: str,
    compressed: str,
    tracking: TrackState,
    brand: ProductBrand,
    existing_repo: bool = False,
) -> str:
    if existing_repo:
        instructions = """## Instructions
- You are working INSIDE AN EXISTING CODEBASE at the project root — this is not a greenfield build.
- Read the current files and match the project's existing structure, stack, and conventions first.
- Modify the codebase in place to deliver the task above. Do NOT scaffold a new project or overwrite unrelated files.
- Add or extend tests and update the README where it makes sense.
- Push all changed source code to GitHub — not just markdown.
- Nebius routes later turns — research will not repeat unless explicitly refreshed.

Make the change now."""
    else:
        instructions = """## Instructions
- Scaffold MVP. Include README + tests.
- Push all source code to GitHub — not just markdown.
- Make the project deployable on Vercel production. Include the required Vercel entrypoint/config.
- Nebius routes later turns — research will not repeat unless explicitly refreshed.

Build now."""
    heading = "task / change request" if existing_repo else "Product idea"
    return f"""# Loopy — build turn 1

## {heading}
{idea}

{_brand_block(brand)}

## Build plan
{plan}

## Context (compressed)
{compressed}

{_integration_block(tracking)}

{instructions}
"""


def _followup_agent_prompt(
    turn: int,
    follow_up: str,
    compressed: str,
    tracking: TrackState,
    brand: ProductBrand,
    existing_repo: bool = False,
) -> str:
    deploy_note = (
        "Do not break existing conventions. Deploy only if the repo already supports it."
        if existing_repo
        else "Keep the project deployable on Vercel production."
    )
    return f"""# Loopy — build turn {turn}

## Task
{follow_up}

{_brand_block(brand)}

## Context (this turn only — research from kickoff omitted)
{compressed}

{_integration_block(tracking)}

Commit and push all code files when done. Do not restart from scratch.
{deploy_note}
"""


def _compress_blocks(
    *,
    turn: int,
    query: str,
    research_blocks: List[str],
    turn_blocks: List[str],
    plan: str,
    brand: ProductBrand,
    tracking: TrackState,
    follow_up: str,
    include_research: bool,
    budget: float,
    mem0_block: str = "",
    mem0_count: int = 0,
) -> Tuple[str, Any, Dict[str, Any]]:
    core = [
        f"## Plan\n{plan}",
        brand.to_context_block(),
        tracking.to_context_block(),
    ]
    if turn > 1 and follow_up:
        core.append(f"## Current task\n{follow_up}")
    blocks = (research_blocks if include_research else []) + core + turn_blocks[-8:]
    compressed, mem, stack = compress_with_memory_stack(
        blocks,
        query,
        budget,
        mem0_block,
        mem0_count=mem0_count,
    )
    return compressed, mem, stack


class RunContext:
    def __init__(
        self,
        run: Run,
        phases: List[Dict[str, Any]],
        on_event: Callable[[Dict[str, Any]], None] | None = None,
    ):
        self.run = run
        self.phases = phases
        self.agent_log = ""
        self._on_event = on_event

    def emit(self, event: Dict[str, Any]) -> None:
        event.setdefault("ts", _ts())
        publish(self.run.id, event)
        if self._on_event:
            self._on_event(event)

    def start_phase(self, phase_id: str, tool: str, detail: str, *, stage: str = "loop") -> None:
        entry = {
            "phase": phase_id,
            "tool": tool,
            "detail": detail,
            "status": "running",
            "ts": _ts(),
            "stage": stage,
        }
        self.phases.append(entry)
        update_run(self.run.id, status="running", current_phase=phase_id, phases=self.phases)
        self.emit(
            {
                "type": "phase",
                "phase": phase_id,
                "tool": tool,
                "status": "running",
                "detail": detail,
                "stage": stage,
            }
        )

    def finish_phase(self, phase_id: str, detail: str, **extra: Any) -> None:
        for p in reversed(self.phases):
            if p["phase"] == phase_id and p["status"] == "running":
                p["status"] = "done"
                p["detail"] = detail
                p.update(extra)
                break
        update_run(self.run.id, phases=self.phases)
        stage = extra.get("stage", "loop")
        self.emit(
            {
                "type": "phase",
                "phase": phase_id,
                "status": "done",
                "detail": detail,
                "stage": stage,
                **{k: v for k, v in extra.items() if k != "stage"},
            }
        )

    def agent_line(self, line: str) -> None:
        self.agent_log += line + "\n"
        append_agent_log(self.run.id, line)
        self.emit({"type": "agent_line", "line": line})

    def emit_tracking(self, tracker: ProjectTracker, detail: str = "") -> None:
        s = tracker.state
        self.emit(
            {
                "type": "tracking",
                "linear_url": s.linear_project_url,
                "github_url": s.github_url,
                "linear_project": s.linear_project_name,
                "detail": detail,
            }
        )


def _maybe_refresh_research(
    ctx: RunContext,
    secrets: UserSecrets,
    composio: ComposioOps,
    idea: str,
    query: str,
    demo: bool,
    research_blocks: List[str],
    workdir: Path,
) -> List[str]:
    ctx.start_phase("research-refresh", "Tavily", f"Targeted refresh: {query[:80]}…", stage="loop")
    bundle = TavilyResearch(secrets, demo=demo).search_ideas(query or idea)
    urls = [h.url for h in bundle.hits[:3] if h.url.startswith("http")]
    crawl = FirecrawlResearch(secrets, composio=composio, demo=demo).scrape_urls(urls)
    block = f"## Research refresh\n{bundle.to_context_block()}\n\n{crawl.to_context_block()}"
    research_blocks.append(block)
    (workdir / "RESEARCH.md").write_text("\n\n---\n\n".join(research_blocks))
    ctx.finish_phase("research-refresh", f"+{len(crawl.pages)} pages", stage="loop")
    ctx.emit({"type": "play_by_play", "message": "Research refresh (targeted)", "kind": "tavily"})
    return research_blocks


def run_factory(
    run: Run,
    secrets: UserSecrets,
    seed: str = "",
    *,
    max_turn_budget: int | None = None,
    on_event: Callable[[Dict[str, Any]], None] | None = None,
) -> Dict[str, Any]:
    settings = get_settings()
    demo = settings.loopy_demo
    ctx = RunContext(run, list(run.phases), on_event=on_event)
    project = get_project(run.project_id)
    if not project:
        raise ValueError("project not found")

    agent_kind = project.agent  # type: ignore
    if not demo:
        validate_live_run(secrets, agent_kind)  # type: ignore

    workdir = Path(project.workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    # Detect a pre-existing codebase before any scaffolding/artifacts are written
    # so Loopy modifies it in place instead of treating it as a greenfield build.
    existing_repo = has_existing_sources(workdir)
    template_id = getattr(project, "template_id", "greenfield") or "greenfield"
    template_hint = apply_template(
        workdir, template_id, project.idea or seed, preserve_existing=existing_repo
    )
    if template_hint:
        (workdir / "TEMPLATE.md").write_text(template_hint, encoding="utf-8")
    update_run(run.id, status="running", agent_log="")
    max_turns = resolve_max_turns(secrets, project, max_turn_budget)
    ctx.emit(
        {
            "type": "started",
            "project_id": project.id,
            "agent": agent_kind,
            "completion_mode": "linear",
            "orchestration": "smart_router",
            "max_turns": max_turns,
            "workdir": str(workdir),
            "existing_repo": existing_repo,
        }
    )
    if existing_repo:
        ctx.agent_line(f"📂 Targeting existing repo at {workdir} — working in place, no scaffold.")

    composio = ComposioOps(secrets, demo=demo or not secrets.composio_api_key.strip())
    memory = build_memory_bridge(secrets, demo=demo)
    mem_label = provider_label(memory.name)
    ctx.emit(
        {
            "type": "memory",
            "provider": memory.name,
            "label": mem_label,
            "enabled": memory.enabled,
        }
    )

    def _on_play(payload: Dict[str, Any]) -> None:
        ctx.emit({"type": "play_by_play", **payload})
        if payload.get("linear_url") or payload.get("github_url"):
            ctx.emit(
                {
                    "type": "tracking",
                    "linear_url": payload.get("linear_url", ""),
                    "github_url": payload.get("github_url", ""),
                    "linear_project": payload.get("linear_project", ""),
                    "detail": payload.get("message", ""),
                }
            )

    tracker = ProjectTracker(composio, secrets, on_play=_on_play)
    build_complete = False

    try:
        # ── One-time setup (never repeated per turn) ──
        user_task = (project.idea or seed or "").strip()
        ctx.start_phase("tavily", "Tavily", "Web research (one-time)…", stage="setup")
        if existing_repo and user_task:
            bundle = TavilyResearch(secrets, demo=demo).search_ideas(user_task)
            idea = user_task
            ctx.finish_phase("tavily", f"Scoped edit: {idea[:120]}", sources=len(bundle.hits), stage="setup")
        else:
            bundle = TavilyResearch(secrets, demo=demo).search_ideas(seed or project.idea)
            idea = _pick_best_idea(bundle, seed or project.idea)
            ctx.finish_phase("tavily", f"Idea: {idea[:120]}", sources=len(bundle.hits), stage="setup")

        ctx.start_phase("composio", "Composio", "Checking integrations…", stage="setup")
        app_blocks = composio.gather_context()
        ctx.finish_phase("composio", f"{len(app_blocks)} toolkits ready", stage="setup")

        ctx.start_phase("firecrawl", "Firecrawl", "Deep scrape (one-time)…", stage="setup")
        urls = [h.url for h in bundle.hits[:5] if h.url.startswith("http")]
        crawl = FirecrawlResearch(secrets, composio=composio, demo=demo).scrape_urls(urls)
        ctx.finish_phase("firecrawl", f"{len(crawl.pages)} pages scraped", stage="setup")

        research_blocks = [bundle.to_context_block(), crawl.to_context_block(), *app_blocks]
        turn_blocks: List[str] = load_skill_blocks(workdir)
        ctx.emit({"type": "skills_loaded", **skills_status(workdir)})
        (workdir / "RESEARCH.md").write_text("\n\n---\n\n".join(research_blocks))
        update_project(project.id, idea=idea, name=idea[:80] or project.name, status="researching")

        ctx.start_phase("plan", "Nebius", "Build plan…", stage="setup")
        if demo:
            plan = (
                f"1. Read existing codebase\n2. {idea}\n3. Add/adjust tests\n4. Verify"
                if existing_repo
                else f"1. Scaffold MVP for: {idea}\n2. README + tests\n3. Core feature\n4. Polish"
            )
        elif existing_repo:
            plan = generate_edit_plan(secrets, idea, research_blocks, max_turns=max_turns)
        else:
            plan = generate_plan(secrets, idea, research_blocks, max_turns=max_turns)
        (workdir / "BUILD_PLAN.md").write_text(plan)
        ctx.finish_phase("plan", "Plan ready", stage="setup")

        ctx.start_phase("brand", "Nebius", "Naming & brand…", stage="setup")
        if existing_repo:
            gh_owner, gh_repo, _ = resolve_github_from_workdir(workdir)
            slug = gh_repo or workdir.name
            brand = ProductBrand(
                product_name=slug.replace("-", " ").title(),
                repo_slug=slug[:18],
                tagline=idea[:80],
                linear_project_name=f"Edit: {slug}"[:48],
            )
        elif demo:
            brand = ProductBrand.from_idea(idea)
        else:
            brand = generate_brand(secrets, idea, plan, research_blocks)
        ctx.finish_phase("brand", f"{brand.product_name} · {brand.repo_slug}", stage="setup")
        turn_blocks.append(brand.to_context_block())
        if not demo:
            product_md = generate_product_md(secrets, idea, plan, brand)
            (workdir / "PRODUCT.md").write_text(product_md, encoding="utf-8")

        ctx.start_phase("composio-setup", "Composio", "Linear · GitHub · kickoff email…", stage="setup")
        tracker.bootstrap(
            idea,
            plan,
            project.id,
            project.name or idea[:80],
            brand=brand,
            workdir=workdir,
            existing_repo=existing_repo,
        )
        turn_blocks.append(tracker.state.to_context_block())
        ctx.finish_phase(
            "composio-setup",
            "Tracking live",
            linear_url=tracker.state.linear_project_url,
            github_url=tracker.state.github_url,
            stage="setup",
        )
        ctx.emit({"type": "setup_complete", "linear_url": tracker.state.linear_project_url})
        ctx.emit_tracking(tracker, "Setup complete — entering build loop")
        memory.store_setup(
            project_id=project.id,
            run_id=run.id,
            idea=idea,
            plan=plan,
            product_name=brand.product_name,
        )

        # ── Auto-branch safety ──
        # When pointed at an existing repo with commits, build on a dedicated
        # `loopy/<slug>` branch so the user's current/main branch stays clean.
        working_branch: Optional[str] = None
        if secrets.auto_branch and is_git_repo(workdir) and has_commits(workdir):
            branch_slug = brand.repo_slug or idea or project.name or "build"
            working_branch = ensure_working_branch(
                workdir, branch_slug, on_line=ctx.agent_line
            )
            if working_branch:
                ctx.emit({"type": "working_branch", "branch": working_branch})
                ctx.agent_line(f"🌿 Working on safety branch: {working_branch} (your base branch stays clean)")

        runner = CodingAgentRunner(agent_kind, secrets)  # type: ignore
        last_memory: Dict[str, Any] = {}
        agent_ok = True
        turns_completed = 0
        next_follow_up = ""
        last_qa = QABundle()
        pending_plan: Optional[TurnPlan] = None

        turn = 0
        while turn < max_turns:
            turn += 1
            turns_completed = turn
            ctx.emit({"type": "turn_started", "turn": turn, "max_turns": max_turns})

            steering_msgs = drain_for_turn(run.id, turn)
            if steering_msgs:
                turn_blocks.append(manual_takeover_block(steering_msgs))
                ctx.emit({"type": "manual_takeover", "turn": turn, "messages": steering_msgs})
                ctx.emit(
                    {
                        "type": "play_by_play",
                        "message": f"Manual takeover · {len(steering_msgs)} message(s) applied",
                        "kind": "manual",
                    }
                )
                steer = steering_summary(steering_msgs)
                next_follow_up = f"{steer}\n\n{next_follow_up}".strip() if next_follow_up else steer

            if pending_plan and pending_plan.done:
                build_complete = True
                break

            turn_plan = pending_plan or TurnPlan(
                run_agent=True,
                run_qa=True,
                follow_up=next_follow_up,
                reason="Kickoff build turn" if turn == 1 else TurnPlan.default_continue(turn).reason,
            )
            pending_plan = None
            if turn_plan.follow_up:
                next_follow_up = turn_plan.follow_up

            if turn_plan.refresh_research and not demo:
                research_blocks = _maybe_refresh_research(
                    ctx, secrets, composio, idea, next_follow_up, demo, research_blocks, workdir
                )

            agent_result = None
            qa_bundle = QABundle()

            if turn == 1 or turn_plan.run_agent:
                query = idea if turn == 1 else f"Turn {turn}: {next_follow_up}"
                include_research = turn == 1
                ctx.start_phase(f"mem0-{turn}", mem_label, "Recalling persistent memory…", stage="loop")
                mem0_recall = memory.recall(query, project_id=project.id, run_id=run.id)
                mem0_block = memory.to_context_block(mem0_recall)
                ctx.finish_phase(
                    f"mem0-{turn}",
                    f"{mem0_recall.count} memories" if mem0_recall.enabled else "off",
                    mem0={
                        "recalled": mem0_recall.count,
                        "enabled": mem0_recall.enabled,
                        "demo": mem0_recall.demo,
                    },
                    stage="loop",
                )
                ctx.start_phase(f"compress-{turn}", "SuperCompress", "Compressing turn context…", stage="loop")
                compressed, mem, mem_stack = _compress_blocks(
                    turn=turn,
                    query=query,
                    research_blocks=research_blocks,
                    turn_blocks=turn_blocks,
                    plan=plan,
                    brand=brand,
                    tracking=tracker.state,
                    follow_up=next_follow_up,
                    include_research=include_research,
                    budget=secrets.memory_budget,
                    mem0_block=mem0_block,
                    mem0_count=mem0_recall.count,
                )
                last_memory = {
                    "original_tokens": mem.original_tokens,
                    "kept_tokens": mem.kept_tokens,
                    "kv_savings_pct": mem.kv_savings_pct,
                    "policy": mem.policy_name,
                    "turn": turn,
                    "mem0_recalled": mem_stack.get("mem0_recalled", 0),
                    "mem0_enabled": mem_stack.get("mem0_enabled", False),
                    "provider": memory.name,
                    "stack": f"{memory.name}+supercompress",
                }
                ctx.finish_phase(
                    f"compress-{turn}",
                    f"{mem.original_tokens}→{mem.kept_tokens} tok",
                    memory=last_memory,
                    stage="loop",
                )

                prompt = (
                    _initial_agent_prompt(
                        idea, plan, compressed, tracker.state, brand, existing_repo=existing_repo
                    )
                    if turn == 1
                    else _followup_agent_prompt(
                        turn, next_follow_up, compressed, tracker.state, brand, existing_repo=existing_repo
                    )
                )

                agent_label = agent_kind
                turn_agent = agent_kind
                use_parallel = secrets.parallel_agents and not demo
                sec_kind = normalize_agent(secrets.secondary_agent or "claude")
                if not demo:
                    turn_agent, failover_from, usage_snap = resolve_agent_for_turn(agent_kind, secrets)
                    ctx.emit(
                        {
                            "type": "agent_usage",
                            "turn": turn,
                            "agent": turn_agent,
                            **usage_snap.to_dict(),
                        }
                    )
                    if failover_from:
                        ctx.emit(
                            {
                                "type": "agent_failover",
                                "turn": turn,
                                "from_agent": failover_from,
                                "to_agent": turn_agent,
                                "pct": usage_snap.pct,
                                "reason": f"{failover_from} at {usage_snap.pct:.0f}% usage",
                            }
                        )
                        ctx.agent_line(
                            f"⚠ {failover_from} at {usage_snap.pct:.0f}% — failover to {turn_agent}"
                        )
                        runner = CodingAgentRunner(turn_agent, secrets)  # type: ignore[arg-type]
                    agent_label = turn_agent
                if use_parallel:
                    agents_map = {a["id"]: a for a in available_agents()}
                    if sec_kind == turn_agent or not agents_map.get(sec_kind, {}).get("available"):
                        use_parallel = False
                    elif not demo and should_skip_parallel_secondary(sec_kind, secrets):
                        sec_snap = resolve_agent_for_turn(sec_kind, secrets)[2]
                        ctx.emit(
                            {
                                "type": "agent_usage",
                                "turn": turn,
                                "agent": sec_kind,
                                **sec_snap.to_dict(),
                            }
                        )
                        ctx.agent_line(f"⚠ {sec_kind} usage high — parallel agent disabled")
                        use_parallel = False
                    else:
                        agent_label = f"{turn_agent}+{sec_kind}"

                ctx.start_phase(f"agent-{turn}", agent_label.title(), f"Building · turn {turn}", stage="loop")
                ctx.emit({"type": "agent_turn", "turn": turn, "agent": agent_label, "parallel": use_parallel})
                ctx.agent_line(f"─── Turn {turn} · {agent_label} ───")

                if demo:
                    raise RunValidationError("Demo mode skips the coding agent.")

                if use_parallel:
                    agent_result = runner.run_parallel(prompt, workdir, sec_kind, on_line=ctx.agent_line)
                else:
                    agent_result = runner.run(prompt, workdir, on_line=ctx.agent_line)
                if not demo:
                    record_turn(turn_agent)
                    if detect_rate_limit(agent_result.output):
                        mark_exhausted(turn_agent)
                        ctx.emit(
                            {
                                "type": "agent_usage",
                                "turn": turn,
                                "agent": turn_agent,
                                "pct": 100.0,
                                "status": "critical",
                                "source": "rate_limit",
                            }
                        )
                        ctx.agent_line(f"⚠ {turn_agent} hit rate limit — marked exhausted")
                agent_ok = agent_ok and agent_result.success
                ctx.finish_phase(
                    f"agent-{turn}",
                    "Complete" if agent_result.success else "Finished with errors",
                    success=agent_result.success,
                    stage="loop",
                )
                turn_blocks.append(f"## Agent output (turn {turn})\n{agent_result.output[-3000:]}")
                turn_blocks.append(f"## Workdir (turn {turn})\n{workdir_summary(workdir, 15)}")
                diff = workdir_diff(workdir)
                if diff:
                    ctx.emit({"type": "git_diff", "turn": turn, "diff": diff[:12000]})

            if (turn == 1 or turn_plan.run_qa) and not demo:
                ctx.start_phase(f"qa-{turn}", "QA", "Tests + browser…", stage="loop")
                qa_bundle = run_qa_suite(workdir, turn=turn)
                last_qa = qa_bundle
                turn_blocks.append(f"## QA (turn {turn})\n{qa_bundle.to_context_block()}")
                ctx.emit(
                    {
                        "type": "qa_output",
                        "turn": turn,
                        "output": qa_bundle.tests.output[-8000:],
                        "failed": qa_bundle.tests.failed,
                        "screenshots": qa_bundle.browser.screenshots,
                    }
                )
                ctx.finish_phase(
                    f"qa-{turn}",
                    f"{qa_bundle.tests.failed} test fail · {len(qa_bundle.browser.findings)} browser",
                    stage="loop",
                )

            if agent_result is not None or qa_bundle.tests.ran or qa_bundle.browser.checked_urls:
                ctx.start_phase(f"ops-{turn}", "Composio", "Linear · GitHub · email", stage="loop")
                tracker.after_turn(
                    turn,
                    idea,
                    agent_result.success if agent_result else True,
                    workdir,
                    (agent_result.output[-2000:] if agent_result else turn_plan.reason),
                    qa=qa_bundle if qa_bundle.tests.ran else last_qa,
                    on_line=ctx.agent_line,
                )
                turn_blocks.append(tracker.refresh_linear_status())
                ctx.finish_phase(f"ops-{turn}", "Synced", stage="loop")
                ctx.emit_tracking(tracker, f"Turn {turn}")

            # Nebius routes the next turn (one call — no research unless refresh_research)
            ctx.start_phase(f"route-{turn}", "Nebius", "Routing next turn…", stage="loop")
            tracking_ctx = tracker.refresh_linear_status()
            if demo:
                pending_plan = TurnPlan(
                    done=turn >= 3,
                    follow_up=f"Polish for turn {turn + 1}",
                    reason="Demo loop",
                )
            else:
                pending_plan = generate_turn_plan(
                    secrets,
                    idea=idea,
                    plan=plan,
                    turn=turn,
                    max_turns=max_turns,
                    linear_context=tracking_ctx,
                    workdir_summary=workdir_summary(workdir, 25),
                    qa_context=last_qa.to_context_block(),
                    last_follow_up=next_follow_up,
                )
            ctx.finish_phase(f"route-{turn}", pending_plan.reason, stage="loop")
            ctx.emit(
                {
                    "type": "turn_plan",
                    "turn": turn,
                    "done": pending_plan.done,
                    "run_agent": pending_plan.run_agent,
                    "run_qa": pending_plan.run_qa,
                    "refresh_research": pending_plan.refresh_research,
                    "reason": pending_plan.reason,
                    "follow_up": pending_plan.follow_up,
                }
            )
            ctx.emit(
                {
                    "type": "follow_up",
                    "turn": turn,
                    "prompt": pending_plan.follow_up or ("DONE" if pending_plan.done else ""),
                    "done": pending_plan.done,
                    "kind": "route",
                }
            )
            qa_note = ""
            if last_qa.tests.ran:
                qa_note = f"{last_qa.tests.failed} test failures"
            elif last_qa.browser.findings:
                qa_note = f"{len(last_qa.browser.findings)} browser findings"
            record_turn_lesson(
                workdir,
                turn,
                pending_plan.reason,
                qa_summary=qa_note,
                follow_up=pending_plan.follow_up,
            )
            memory.store_turn(
                project_id=project.id,
                run_id=run.id,
                turn=turn,
                idea=idea,
                reason=pending_plan.reason,
                follow_up=pending_plan.follow_up,
                qa_summary=qa_note,
                agent_excerpt=ctx.agent_log[-800:] if ctx.agent_log else "",
            )
            if pending_plan.done:
                build_complete = True
                break
            next_follow_up = pending_plan.follow_up or next_follow_up

        if turn >= max_turns and not build_complete:
            logger.warning("Turn budget %s reached without completion", max_turns)

        completion: Dict[str, Any] = {}
        deploy_info: Dict[str, Any] = {}
        marketing_info: Dict[str, Any] = {}
        deploy_ok = secrets.deploy_target == "none"
        if build_complete:
            ctx.emit({"type": "play_by_play", "message": "Sending completion email…", "kind": "composio"})
            completion = tracker.complete(
                idea, turns_completed, plan, workdir=workdir, qa=last_qa
            )
            if secrets.deploy_target != "none":
                ctx.start_phase("deploy", "Vercel", "Production deploy + URL verification…", stage="loop")
                deploy_result = deploy_project(
                    workdir,
                    target=secrets.deploy_target,
                    demo=demo,
                    vercel_token=secrets.vercel_token,
                    vercel_org_id=secrets.vercel_org_id,
                    vercel_project_id=secrets.vercel_project_id,
                    existing_repo=existing_repo,
                )
                deploy_info = deploy_result.to_dict()
                deploy_ok = deploy_result.success
                ctx.finish_phase(
                    "deploy",
                    deploy_result.url or deploy_result.message[:80],
                    deploy_url=deploy_result.url,
                    stage="loop",
                )
                ctx.emit({"type": "deploy", **deploy_info})

            if secrets.marketing_enabled and (
                secrets.resend_api_key or secrets.ayrshare_api_key or demo
            ):
                ctx.start_phase("marketing", "Launch", "Email + social posts…", stage="loop")
                live_url = deploy_info.get("url") or completion.get("pr_url") or tracker.state.github_url
                html_body = build_launch_email_html(
                    product_name=brand.product_name,
                    tagline=brand.tagline,
                    idea=idea,
                    deploy_url=live_url or "",
                    github_url=tracker.state.github_url or "",
                    pr_url=completion.get("pr_url") or "",
                )
                social_post = build_launch_social_post(
                    product_name=brand.product_name,
                    tagline=brand.tagline,
                    idea=idea,
                    deploy_url=live_url or "",
                    github_url=tracker.state.github_url or "",
                    pr_url=completion.get("pr_url") or "",
                )
                marketing_result = launch_marketing(
                    resend_api_key=secrets.resend_api_key,
                    resend_from=secrets.resend_from,
                    marketing_to=secrets.marketing_to,
                    resend_segment_id=secrets.resend_segment_id,
                    ayrshare_api_key=secrets.ayrshare_api_key,
                    marketing_platforms=secrets.marketing_platforms,
                    marketing_media_url=secrets.marketing_media_url,
                    subject=f"{brand.product_name or 'Your build'} is live",
                    html_body=html_body,
                    social_post=social_post,
                    demo=demo,
                )
                marketing_info = marketing_result.to_dict()
                ctx.finish_phase(
                    "marketing",
                    marketing_result.message[:80],
                    stage="loop",
                )
                ctx.emit({"type": "marketing", **marketing_info})
        else:
            completion = {"tracking": tracker.state.to_dict(), "stopped_reason": "incomplete"}

        agent_list = [agent_kind]
        if secrets.parallel_agents:
            sec = normalize_agent(secrets.secondary_agent or "claude")
            if sec != agent_kind:
                agent_list.append(sec)

        deploy_obj = DeployResult(**deploy_info) if deploy_info else None
        marketing_obj = MarketingResult(**marketing_info) if marketing_info else None
        ship_receipt = build_ship_receipt(
            idea=idea,
            product_name=brand.product_name,
            tagline=brand.tagline,
            turns=turns_completed,
            build_complete=build_complete,
            tracking=tracker.state.to_dict(),
            completion=completion,
            deploy=deploy_obj,
            marketing=marketing_obj,
            memory=last_memory,
            qa={
                "tests_ran": last_qa.tests.ran,
                "tests_passed": last_qa.tests.passed,
                "tests_failed": last_qa.tests.failed,
                "browser_checked": bool(last_qa.browser.checked_urls),
                "browser_findings": len(last_qa.browser.findings),
                "screenshots": last_qa.browser.screenshots,
            },
            agents=agent_list,
            sponsor_integrations=build_sponsor_integrations(
                secrets,
                template_id=template_id,
                memory=last_memory,
                agents=agent_list,
                demo=demo,
            ),
            working_branch=working_branch,
        )

        run_ok = agent_ok and build_complete and deploy_ok
        update_project(project.id, status="built" if run_ok else "error")
        result = {
            "idea": idea,
            "plan": plan,
            "brand": {
                "product_name": brand.product_name,
                "repo_slug": brand.repo_slug,
                "tagline": brand.tagline,
            },
            "turns": turns_completed,
            "max_turns": max_turns,
            "build_complete": build_complete,
            "memory": last_memory,
            "agent": {"kind": agent_kind, "success": agent_ok, "parallel": secrets.parallel_agents},
            "tracking": tracker.state.to_dict(),
            "completion": completion,
            "deploy": deploy_info,
            "marketing": marketing_info,
            "ship_receipt": ship_receipt,
            "workdir": str(workdir),
        }
        status = "completed" if run_ok else "failed"
        update_run(run.id, status=status, phases=ctx.phases, result=result, current_phase="", finished_at=_ts())
        ctx.emit({"type": "ship_receipt", **ship_receipt})
        ctx.emit({"type": "complete", "status": status, "result": result})
        fire_webhook(
            secrets.webhook_url,
            "build.complete" if build_complete else "build.stopped",
            {
                "project_id": project.id,
                "run_id": run.id,
                "status": status,
                "build_complete": build_complete,
                "turns": turns_completed,
                "tracking": tracker.state.to_dict(),
                "pr_url": completion.get("pr_url", ""),
                "deploy_url": ship_receipt.get("deploy_url", ""),
                "ship_receipt": ship_receipt,
            },
            secret=secrets.webhook_secret,
        )
        return result

    except Exception as e:
        logger.exception("loopy run failed")
        update_run(run.id, status="failed", error=str(e), current_phase="", finished_at=_ts())
        ctx.emit({"type": "error", "message": str(e)})
        raise
