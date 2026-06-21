#!/usr/bin/env python3
"""Loopy CLI."""

from __future__ import annotations

import typer
import uvicorn
from rich.console import Console
from rich.table import Table

from loopy.agents.runner import available_agents
from loopy.cli_progress import console_event_handler
from loopy.config import ensure_dirs, load_secrets
from loopy.orchestrator import run_factory
from loopy.store import create_project, create_run, init_db, list_projects
from loopy.validate import RunValidationError

app = typer.Typer(name="loopy", help="Loopy — full loop from idea to shipped code")
console = Console()

from loopy.work.cli import app as work_app  # noqa: E402

app.add_typer(work_app, name="work")


@app.command()
def serve(host: str = "127.0.0.1", port: int = 8787) -> None:
    """Start local UI (landing → dashboard)."""
    ensure_dirs()
    init_db()
    uvicorn.run("loopy.server:app", host=host, port=port, reload=False)


@app.command()
def pitch(
    demo: bool = typer.Option(False, "--demo", help="Demo mode without live APIs"),
    agent: str = typer.Option("codex", help="Coding agent CLI"),
    template: str = typer.Option("stripe-saas", help="SDK template id"),
    turns: int = typer.Option(12, help="Max turn budget"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Stream agent CLI output"),
) -> None:
    """Run the BuilderShip pitch preset (Stripe SDK · 12 turns)."""
    import os

    if demo:
        os.environ["LOOPY_DEMO"] = "1"
    ensure_dirs()
    init_db()
    secrets = load_secrets()
    idea = (
        "Build a Stripe SaaS CLI that syncs Linear tickets to markdown — "
        "ship an MVP in 12 turns."
    )
    if not demo:
        from loopy.integrations.composio_connections import ComposioConnectionManager

        state = ComposioConnectionManager(secrets).status()
        if not state["ready"]:
            pending = [name.title() for name, item in state["connections"].items() if not item["connected"]]
            raise typer.BadParameter("Connect required Composio integrations first: " + ", ".join(pending))
    p = create_project(
        name=idea[:80],
        idea=idea,
        agent=agent,
        template_id=template,
        max_turn_budget=turns,
    )
    run_obj = create_run(p.id)
    console.print(f"[bold]Loopy pitch[/] project={p.id} template={template} turns={turns}")
    console.print("[dim]Running… setup + agent can take several minutes. Use --verbose for agent output.[/]")
    try:
        result = run_factory(
            run_obj,
            secrets,
            idea,
            max_turn_budget=turns,
            on_event=console_event_handler(console, verbose=verbose),
        )
    except RunValidationError as exc:
        raise typer.BadParameter(str(exc)) from exc
    except Exception as exc:
        console.print(f"[bold red]Run failed:[/] {exc}")
        raise typer.Exit(code=1) from exc
    console.print_json(data=result)


@app.command()
def run(
    idea: str = typer.Option("", help="Seed idea (Tavily refines if empty)"),
    agent: str = typer.Option("codex", help="Any registered coding agent (codex, claude, copilot, gemini, …)"),
    workdir: str = typer.Option(
        "",
        "--workdir",
        "-C",
        help="Target directory — point Loopy at an existing repo to build in place (default: fresh managed dir)",
    ),
    demo: bool = typer.Option(False, "--demo", help="Demo mode without live APIs"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Stream agent CLI output"),
) -> None:
    """Run one full loop from CLI — optionally against an existing repo via --workdir."""
    import os
    from pathlib import Path

    if demo:
        os.environ["LOOPY_DEMO"] = "1"
    ensure_dirs()
    init_db()
    secrets = load_secrets()
    if not demo:
        from loopy.integrations.composio_connections import ComposioConnectionManager

        state = ComposioConnectionManager(secrets).status()
        if not state["ready"]:
            pending = [name.title() for name, item in state["connections"].items() if not item["connected"]]
            raise typer.BadParameter("Connect required Composio integrations first: " + ", ".join(pending))
    wd = workdir.strip() or None
    if wd and not idea.strip():
        # When targeting an existing repo without an explicit idea, name the
        # project after the directory so it reads clearly in history.
        default_name = Path(wd).expanduser().name or "Existing repo"
    else:
        default_name = idea[:80] or "CLI run"
    p = create_project(name=default_name, idea=idea, agent=agent, workdir=wd)
    run = create_run(p.id)
    if wd:
        console.print(f"[bold]Loopy run[/] [cyan]existing repo[/] {p.workdir}")
    console.print(f"[bold]Loopy run[/] project={p.id} run={run.id} agent={agent}")
    console.print("[dim]Running… setup + agent can take several minutes. Use --verbose for agent output.[/]")
    try:
        result = run_factory(
            run,
            secrets,
            idea,
            on_event=console_event_handler(console, verbose=verbose),
        )
    except RunValidationError as exc:
        raise typer.BadParameter(str(exc)) from exc
    except Exception as exc:
        console.print(f"[bold red]Run failed:[/] {exc}")
        raise typer.Exit(code=1) from exc
    console.print_json(data=result)


@app.command()
def doctor() -> None:
    """Check local agents, API keys, Auth Configs, and connected accounts."""
    ensure_dirs()
    sec = load_secrets()
    table = Table(title="Loopy doctor")
    table.add_column("Check")
    table.add_column("Status")
    for label, ok in [
        ("Composio API key", bool(sec.composio_api_key)),
        ("Composio user ID", bool(sec.composio_user_id)),
        ("GitHub Auth Config", bool(sec.composio_github_auth_config_id)),
        ("Linear Auth Config", bool(sec.composio_linear_auth_config_id)),
        ("Gmail Auth Config", bool(sec.composio_gmail_auth_config_id)),
        ("Firecrawl Auth Config", bool(sec.composio_firecrawl_auth_config_id)),
        ("Tavily", bool(sec.tavily_api_key)),
        ("Nebius Token Factory", bool(sec.nebius_api_key)),
        ("Vercel token", bool(sec.vercel_token)),
        ("Resend marketing", bool(sec.resend_api_key and sec.resend_from)),
        ("Ayrshare social", bool(sec.ayrshare_api_key)),
    ]:
        table.add_row(label, "✓" if ok else "—")
    if sec.composio_api_key and sec.composio_user_id:
        from loopy.integrations.composio_connections import ComposioConnectionManager

        state = ComposioConnectionManager(sec).status()
        for toolkit, item in state["connections"].items():
            table.add_row(f"Connected {toolkit.title()}", "✓ active" if item["connected"] else item["status"])
    for agent_info in available_agents():
        table.add_row(
            f"Agent {agent_info['id']}",
            "✓ on PATH" if agent_info["available"] else "not found",
        )
    console.print(table)

    from loopy.memory import memory_status, provider_label

    mem = memory_status(sec)
    memory_table = Table(title="Memory stack")
    memory_table.add_column("Backend")
    memory_table.add_column("Status")
    memory_table.add_row("Setting", mem["setting"])
    memory_table.add_row(
        "Active", f"✓ {mem['label']}" if mem["enabled"] else f"{mem['label']} (inactive)"
    )
    for name, ok in mem["available"].items():
        active = " · active" if (name == mem["resolved"] and mem["enabled"]) else ""
        memory_table.add_row(provider_label(name), ("✓ detected" if ok else "—") + active)
    console.print(memory_table)

    sponsor = Table(title="BuilderShip sponsors")
    sponsor.add_column("Partner")
    sponsor.add_column("Status")
    from loopy.sponsors import build_sponsor_integrations

    for row in build_sponsor_integrations(sec, agents=[sec.default_agent]):
        sponsor.add_row(row["sponsor"], row["status"])
    console.print(sponsor)


@app.command()
def projects() -> None:
    """List local projects."""
    init_db()
    for project in list_projects():
        console.print(f"{project.id}  [{project.status}]  {project.name}  agent={project.agent}")


@app.command("queue-add")
def queue_add(
    project_id: str = typer.Argument(..., help="Project ID"),
    seed: str = typer.Option("", help="Optional seed override"),
) -> None:
    """Add project to overnight portfolio queue."""
    from loopy.store import enqueue_project

    init_db()
    qid = enqueue_project(project_id, seed)
    console.print(f"[green]Queued[/] {qid} for project {project_id}")


@app.command("queue-run")
def queue_run() -> None:
    """Run next queued project (if none running)."""
    from loopy.schedule import run_next_queued

    init_db()
    rid = run_next_queued()
    if rid:
        console.print(f"[green]Started[/] run {rid}")
    else:
        console.print("[yellow]Nothing to run[/] (queue empty or factory busy)")


@app.command()
def schedule(
    enable: bool = typer.Option(True, "--enable/--disable"),
    hours: int = typer.Option(24, help="Interval between scheduled runs"),
) -> None:
    """Enable overnight portfolio scheduler."""
    from loopy.config import load_secrets, save_secrets

    sec = load_secrets()
    sec.schedule_enabled = enable
    sec.schedule_interval_hours = max(hours, 1)
    save_secrets(sec)
    state = "enabled" if enable else "disabled"
    console.print(f"Scheduler {state} · every {sec.schedule_interval_hours}h")


@app.command()
def portfolio() -> None:
    """Portfolio health summary."""
    from loopy.store import portfolio_summary

    init_db()
    table = Table(title="Loopy portfolio")
    table.add_column("Project")
    table.add_column("Status")
    table.add_column("Turns")
    table.add_column("GitHub")
    for row in portfolio_summary():
        table.add_row(
            row["name"][:40],
            row["status"],
            str(row.get("turns") or "—"),
            "✓" if row.get("github_url") else "—",
        )
    console.print(table)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
