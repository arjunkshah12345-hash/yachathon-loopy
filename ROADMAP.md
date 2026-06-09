# Circular Roadmap

Reference product for autonomous software factories — aligned with [ARA](https://ara.so/) concepts while owning the **idea → shipped repo** lane.

**Status:** Phase A + most of Phase B shipped locally. Restart `circular serve` (api v8) after pull.

---

## Shipped ✅

### Core loop
- One-time setup: Tavily → Firecrawl → plan → brand → Composio bootstrap
- Smart turn router (Nebius) — no repeat research unless pivot
- SuperCompress scoped per turn
- Multi-agent: Codex, Claude, OpenCode, Cursor (stream-json)
- QA: pytest/npm + httpx/playwright + screenshot artifacts
- Linear kanban, GitHub sync, Gmail progress emails

### ARA-aligned UX
- Autosuggest API + dashboard cards (`POST /api/suggest`)
- Mission Control: Agent · Terminal · Diff · Browser tabs
- Mission strip (research once, skills, route reason)
- Setup vs build loop timelines

### Memory & skills
- `FACTORY_SKILLS.md`, `PROJECT_SKILLS.md`, `LESSONS.md`
- Lessons appended each routed turn

### Ship & integrations
- **PR mode** (default): feature branches + `gh pr create` on complete
- Push-to-main mode (`ship_mode: push`)
- Slack per turn + on complete (Composio)
- Webhooks on `build.complete` / `build.stopped`
- `PRODUCT.md` one-pager (Nebius)
- Attach existing repo via `github_owner` + `github_repo` in config

### Platform
- **Templates:** greenfield, Python CLI, Python API, Next.js
- **Portfolio** dashboard tab + `GET /api/portfolio`
- **Queue:** `POST /api/projects/{id}/queue`, `circular queue-add`, `circular queue-run`
- **Scheduler:** `circular schedule --enable`, interval hours, background tick
- CLI: `circular portfolio`, `circular schedule`
- Max turn budget in keys UI

---

## Remaining 📋 (Phase C / polish)

| Area | Items |
|------|--------|
| Autosuggest | Hover previews (plan steps, slug); approve → auto-run |
| Mission control | Multi-run tabs; run replay scrubber |
| PR | Self-review pass on diff; Composio PR API fallback without `gh` |
| Skills | Agent writes `PROJECT_SKILLS.md`; export to Cursor rules |
| Orchestration | Parallel workers; blocker escalation; human approval gates |
| Research | Idea tournament UI; competitive matrix; citation-backed plan |
| QA | Visual regression diff; axe; Lighthouse gate |
| Integrations | GitHub releases on DONE; Notion export |
| Agents | Multi-agent per turn; cost dashboard |
| Desktop | Tauri shell; menu bar status; macOS notifications |
| Channels | Telegram `/status` `/ship` |
| Platform | Plugin SDK; public API docs page; team workspace |

---

## ARA handoff demo

1. Circular: seed idea → autosuggest → run loop → PR opened (`ship_mode: pr`)
2. ARA: clone repo → proactive maintenance PRs on existing codebase

---

## API surface (v8)

| Endpoint | Purpose |
|----------|---------|
| `POST /api/suggest` | Ranked product ideas |
| `GET /api/templates` | Project templates |
| `GET /api/portfolio` | Portfolio health |
| `GET /api/queue` | Scheduler + queue status |
| `POST /api/projects/{id}/queue` | Enqueue overnight build |
| `GET /api/runs/{id}/diff` | Git diff |
| `GET /api/projects/{id}/qa/{turn}` | QA artifacts |
| `GET /api/projects/{id}/artifact?path=` | Screenshots / files |

---

## Changelog

| Date | Item |
|------|------|
| 2026-06-08 | Smart router, autosuggest, skills, mission strip |
| 2026-06-08 | Mission panes, PR ship, Slack, webhooks, templates, portfolio, scheduler |
