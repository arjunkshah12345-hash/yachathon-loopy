# Loopy architecture

## Overview

Loopy is a **local FastAPI app** with a static frontend. The Python `loopy` package owns orchestration, agent invocation, memory compression, and third-party integrations. State persists in SQLite (`~/.loopy/loopy.db`) and per-project workdirs.

```
┌─────────────────────────────────────────────────────────┐
│  Browser (localhost:8787)                               │
│  landing → onboarding → dashboard (SSE mission control) │
└──────────────────────────┬──────────────────────────────┘
                           │ REST + SSE
┌──────────────────────────▼──────────────────────────────┐
│  loopy/server.py (FastAPI)                              │
│  projects · runs · secrets · health · stream            │
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│  loopy/orchestrator.py                                  │
│  setup phase → build loop (route → compress → agent → QA)│
└─┬────────┬─────────┬──────────┬────────────┬────────────┘
  │        │         │          │            │
  ▼        ▼         ▼          ▼            ▼
Tavily  Firecrawl  Nebius   SuperCompress  Agents
                              (memory/)    (runner.py)
                                              │
                                              ▼
                                    Composio ops + git sync
                                    (GitHub, Linear, Firecrawl, Gmail)
```

---

## Core modules

| Module | Role |
|--------|------|
| `orchestrator.py` | Main pipeline — setup once, then multi-turn build loop |
| `nebius_client.py` | Plan, brand, route decisions, follow-up prompts |
| `memory/` | SuperCompress — token records, eviction policies, compression |
| `agents/runner.py` | Spawn Codex / Claude / OpenCode / Cursor CLIs |
| `research/` | Tavily search, Firecrawl scrape |
| `integrations/project_tracker.py` | Linear + GitHub + Gmail lifecycle |
| `integrations/composio_ops.py` | Composio tool calls |
| `review/qa.py` | pytest/npm, httpx, Playwright browser QA |
| `store.py` | SQLite projects + runs |
| `server.py` | HTTP API + static app mount |
| `events.py` | SSE pub/sub for live dashboard |

---

## Run lifecycle

1. **Project created** — workdir assigned (default `~/.loopy/projects/<id>` or user path)
2. **Run started** — `POST /api/projects/{id}/run`
3. **Setup phase** (once per run)
   - Tavily ideation
   - Firecrawl deep research
   - Nebius plan + product brand
   - Composio bootstrap (GitHub repo, Linear project, kickoff email)
4. **Build loop** (until Nebius says done)
   - Route next action
   - SuperCompress context for this turn
   - Invoke coding agent CLI
   - QA suite (tests + browser)
   - Sync Linear/GitHub/Firecrawl/Gmail
5. **Complete** — webhook fired (if configured), run marked done

Events stream to the dashboard via `GET /api/runs/{id}/stream`.

---

## Configuration

| Path | Contents |
|------|----------|
| `~/.loopy/config.json` | API keys, default agent, memory budget |
| `~/.loopy/loopy.db` | Projects and run history |
| `~/.loopy/projects/<id>/` | Default project workdirs |
| `<custom>/` | User-chosen folder (never auto-deleted) |

---

## Frontend structure

| Path | Purpose |
|------|---------|
| `app/landing.html` | Entry — Open Loopy |
| `app/onboarding.html` | First-run key setup + tutorial |
| `app/dashboard.html` | Loop composer + mission control + settings |
| `web/index.html` | Public marketing site (Vercel) |

Shared design tokens: `style.css` + `loopy.css` (Geist, EB Garamond, loopy accent `#4a90a4`).

---

## CLI

`loopy` entry point (`loopy/cli.py`):

- `serve` — start local UI
- `run` — one-shot headless loop
- `doctor` — validate keys + agent CLIs on PATH
- `projects` — list local loops

---

## Testing

```bash
python -m pytest tests/ -q
```

Covers store, skills, suggest API, platform helpers, server routes.
