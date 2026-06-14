# Loopy

**Kick back, relax, and watch Loopy do its thing.**

The full agent loop from idea → researched plan → built repo → Linear + GitHub + Gmail → live URL — entirely on your machine, with your keys.

[![Website](https://img.shields.io/badge/website-loopy.yachts-e890b8)](https://loopy.yachts)
[![License: MIT](https://img.shields.io/badge/License-MIT-pink.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![CI](https://img.shields.io/badge/CI-pytest-green.svg)](.github/workflows/ci.yml)

**Live demo:** [loopy.yachts](https://loopy.yachts) · **Repo:** [github.com/arjunkshah/loopy](https://github.com/arjunkshah/loopy)

---

## BuilderShip (hackathon)

Loopy is built for the official **BuilderShip** rubric: **working demo · integration depth · usefulness · code quality · pitch/story**.

| Rubric | Loopy |
|--------|-------|
| Working demo | One-click **Pitch demo** · tested repo · GitHub/Linear/Gmail receipt · live deploy |
| Integration depth | Tavily · Firecrawl · Mem0 · SuperCompress · Nebius · Composio · OpenClaw |
| Usefulness | A solo founder goes from product idea to a tracked, deployed MVP without supervising every turn |
| Code quality | 82 pytest tests · CI · browser QA · bounded routing · explicit failure handling |
| Pitch + story | 90-second flow ending on a judge-verifiable proof ledger |

---

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/arjunkshah/loopy/main/install.sh | bash
cd loopy && source .venv/bin/activate && loopy serve
```

Or manually:

```bash
git clone https://github.com/arjunkshah/loopy.git && cd loopy
./bootstrap.sh && source .venv/bin/activate && loopy serve
```

Open [http://127.0.0.1:8787](http://127.0.0.1:8787) → onboard → loop.

Try without keys: `loopy run --demo`

---

## What Loopy does

| Phase | What happens | Integration |
|-------|--------------|-------------|
| **Ideate** | Market research + idea synthesis | Tavily |
| **Scrape** | Deep spec extraction from top URLs | Firecrawl (Composio) |
| **Remember** | Persistent memory across runs | Mem0 |
| **Compress** | Learned KV eviction per turn | SuperCompress |
| **Plan & brand** | Build plan, product name, repo slug | Nebius Token Factory |
| **Setup ops** | Linear project, GitHub repo, kickoff email | Composio |
| **Build** | Your coding agent writes the code | OpenClaw + 40+ agent CLIs |
| **QA** | pytest + browser review | Built-in |
| **Ship** | PR/push, Linear sync, completion email | Composio |
| **Deploy** | Production deploy with reachability verification | Vercel |

The loop stops when Nebius marks MVP complete, Linear shows clean QA, or routing goes no-op. Turn budget is a safety ceiling.

---

## Features

### Core loop
- End-to-end orchestration: research → memory → compress → build → QA → ops → deploy
- **Demo mode** (`loopy run --demo`) — full pipeline without live API keys
- **Live SSE streaming** — phase timeline, agent output, memory stats, play-by-play
- **Smart completion** — Nebius routing decides next turn vs ship
- **Research refresh** — targeted Tavily + Firecrawl mid-loop when stuck

### Local dashboard
- Idea autosuggest (Tavily-powered `/api/suggest`)
- Project templates: greenfield, CLI, FastAPI, Next.js, Stripe SaaS, Qdrant RAG, MotherDuck analytics
- Local folder picker for workdir
- Live agent log, test results, diffs, browser QA, file tree
- **Ship Receipt** — copy-paste proof of ship (GitHub, Linear, Gmail, deploy URL, sponsor integrations)
- **Manual takeover** — queue messages to the agent mid-run
- Settings: keys, agents, concurrent runs, deploy target, usage failover

### Agents
- **OpenClaw runtime + 40+ coding agent CLIs** — run build turns through OpenClaw, Codex, Claude Code, Cursor, Copilot, Gemini, OpenCode, Aider, and more
- **Parallel agents** — primary + secondary agent on same turn
- **Usage meters + failover** — auto-switch when agent quota hits threshold
- **Concurrent builds** — up to N runs in parallel (`max_concurrent_runs`)

### Memory & skills
- **Mem0** — semantic recall injected before each build turn
- **SuperCompress** — learned policy evicts low-value context (shows KV savings %)
- **Compounding skills** — factory + per-project `SKILLS.md` lessons loaded each turn

### Ops & ship
- **Composio** — GitHub, Linear, Gmail, Firecrawl with Connect Link OAuth
- **Git sync** — push or PR mode per project
- **Linear tracking** — project + issue lifecycle through completion
- **Deploy** — verified Vercel production deployment after clean QA
- **Webhooks** — optional outbound on run complete
- **Portfolio queue** — overnight batch: `loopy queue-add`, `loopy queue-run`, `loopy schedule`

### CLI
| Command | Purpose |
|---------|---------|
| `loopy serve` | Local UI at :8787 |
| `loopy run --idea "…" --agent codex` | Headless full loop |
| `loopy pitch` | BuilderShip preset (Stripe SDK · 12 turns) |
| `loopy pitch --demo` | Pitch preset without live keys |
| `loopy doctor` | Verify keys, Composio connections, agents on PATH |
| `loopy projects` | List local projects |
| `loopy portfolio` | Portfolio health summary |
| `loopy queue-add <id>` | Queue project for overnight run |
| `loopy queue-run` | Run next queued project |
| `loopy schedule --enable` | Enable periodic scheduler |

### BuilderShip / sponsor integrations
| Sponsor | How Loopy uses it |
|---------|-------------------|
| **OpenClaw** | Selectable local runtime for full coding-agent turns |
| **Tavily** | Ideation + market search |
| **Firecrawl** | Deep scrape via Composio |
| **Mem0** | Persistent recall each turn |
| **SuperCompress** | In-turn token eviction (vendored) |
| **Nebius Token Factory** | Plan · brand · route (Llama 3.3 70B) |
| **Composio** | GitHub · Linear · Gmail · Firecrawl |
| **Stripe** | SDK template scaffold |
| **Qdrant** | RAG template scaffold |
| **MotherDuck** | Analytics template scaffold |

---

## Onboarding

1. Add Tavily, Nebius, and Composio API keys + stable Composio user ID.
2. In [Composio dashboard](https://dashboard.composio.dev), create Auth Configs for GitHub, Linear, Gmail, Firecrawl.
3. Paste each `ac_…` ID into Loopy → Connect each toolkit.
4. Pick your coding agent (Codex / Claude Code authenticate locally).
5. Loop.

All config lives in `~/.loopy/config.json` — never uploaded.

---

## Project layout

```text
loopy/     Python package — orchestrator, agents, memory, integrations
app/       Local onboarding + dashboard UI
web/       Marketing site (loopy.yachts)
tests/     82 pytest tests
```

---

## Development

```bash
source .venv/bin/activate
python -m pytest tests/ -q
```

---

## License

MIT — see [LICENSE](LICENSE).
