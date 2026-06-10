#!/usr/bin/env python3
"""Loopy CLI."""

from __future__ import annotations

import typer
import uvicorn
from rich.console import Console
from rich.table import Table

from loopy.agents.runner import available_agents
from loopy.config import ensure_dirs, load_secrets
from loopy.orchestrator import run_factory
from loopy.store import create_project, create_run, init_db, list_projects

app = typer.Typer(name="loopy", help="Loopy — full loop from idea to shipped code")
console = Console()


@app.command()
def serve(host: str = "127.0.0.1", port: int = 8787) -> None:
    """Start local UI (landing → dashboard)."""
    ensure_dirs()
    init_db()
    uvicorn.run("loopy.server:app", host=host, port=port, reload=False)


@app.command()
def run(
    idea: str = typer.Option("", help="Seed idea (Tavily refines if empty)"),
    agent: str = typer.Option("codex", help="codex | claude | opencode | cursor"),
    demo: bool = typer.Option(False, "--demo", help="Demo mode without live APIs"),
) -> None:
    """Run one full loop from CLI."""
    import os

    if demo:
        os.environ["LOOPY_DEMO"] = "1"
    ensure_dirs()
    init_db()
    secrets = load_secrets()
    p = create_project(name=idea[:80] or "CLI run", idea=idea, agent=agent)
    run = create_run(p.id)
    console.print(f"[bold]Loopy run[/] project={p.id} run={run.id}")
    result = run_factory(run, secrets, idea)
    console.print_json(data=result)


@app.command()
def doctor() -> None:
    """Check CLI agents and API keys."""
    ensure_dirs()
    sec = load_secrets()
    table = Table(title="Loopy doctor")
    table.add_column("Check")
    table.add_column("Status")
    for label, ok in [
        ("Composio API key", bool(sec.composio_api_key)),
        ("Tavily", bool(sec.tavily_api_key)),
        ("Nebius", bool(sec.nebius_api_key)),
        ("GitHub owner", bool(sec.github_owner)),
        ("Linear team ID", bool(sec.linear_team_id)),
        ("Firecrawl Composio user ID", bool(sec.composio_firecrawl_user_id)),
        ("Gmail notify to", bool(sec.gmail_notify_to)),
    ]:
        table.add_row(label, "✓" if ok else "—")
    for a in available_agents():
        table.add_row(f"Agent {a['id']}", "✓ on PATH" if a["available"] else "not found")
    console.print(table)


@app.command()
def projects() -> None:
    """List local projects."""
    init_db()
    for p in list_projects():
        console.print(f"{p.id}  [{p.status}]  {p.name}  agent={p.agent}")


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
