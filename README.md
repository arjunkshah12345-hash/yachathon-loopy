# Loopy

**Kick back, relax, and watch Loopy do its thing.**

Loopy is a local agent loop that takes a product idea and runs it through research, memory, planning, coding, QA, and Composio ops — entirely on your machine, with your keys. One dashboard. One Ship Receipt. Full proof of ship.

[![Website](https://img.shields.io/badge/website-loopy.yachts-e890b8)](https://loopy.yachts)
[![License: MIT](https://img.shields.io/badge/License-MIT-pink.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![CI](https://github.com/arjunkshah/loopy/actions/workflows/ci.yml/badge.svg)](https://github.com/arjunkshah/loopy/actions/workflows/ci.yml)
[![Tests](https://img.shields.io/badge/tests-83%20passing-green.svg)](tests/)

**Live site:** [loopy.yachts](https://loopy.yachts) · **Source:** [github.com/arjunkshah/loopy](https://github.com/arjunkshah/loopy)

---

## Why Loopy

Most agent tools stop at code generation. Loopy closes the gap between “it runs on my laptop” and “it shipped”:

- **Researches** the idea (Tavily + Firecrawl)
- **Remembers** context across turns (Mem0 + SuperCompress)
- **Plans and routes** each turn (Nebius Token Factory)
- **Builds** with your local coding agent (43 registered CLIs — Codex, Claude Code, Cursor, OpenClaw, …)
- **Tests and reviews** (pytest + browser QA)
- **Ships ops** (Linear, GitHub, Gmail via Composio)

Everything runs locally. Config lives in `~/.loopy/` — never uploaded.

---

## Quick start

```bash
curl -fsSL https://raw.githubusercontent.com/arjunkshah/loopy/main/install.sh | bash
cd loopy && source .venv/bin/activate && loopy serve
```

Or from source:

```bash
git clone https://github.com/arjunkshah/loopy.git && cd loopy
./bootstrap.sh && source .venv/bin/activate && loopy serve
```

Open [http://127.0.0.1:8787](http://127.0.0.1:8787) → onboard → describe your idea → **Send**.

Try without live keys: `loopy run --demo`

Verify setup: `loopy doctor`

---

## The loop

```text
 Idea ──► Tavily research ──► Firecrawl scrape
              │
              ▼
         Mem0 recall + SuperCompress
              │
              ▼
    Nebius plan · brand · route (per turn)
              │
              ▼
   Local coding agent (OpenClaw / Codex / …)
              │
              ▼
      pytest QA · browser review
              │
              ▼
  Composio: Linear · GitHub · Gmail · Firecrawl
              │
              ▼
         Ship Receipt + proof ledger
```

The loop stops when Nebius marks MVP complete, Linear shows clean QA, or routing goes no-op. Turn budget is a safety ceiling, not the goal.

---

## Integrations

| Partner | Role in Loopy |
|---------|----------------|
| **Tavily** | Market research and ideation |
| **Firecrawl** | Deep spec extraction (via Composio) |
| **Mem0** | Persistent memory injected each turn |
| **SuperCompress** | Learned KV eviction — shows token savings % |
| **Nebius Token Factory** | Plan, brand, route (Llama 3.3 70B) |
| **Composio** | GitHub, Linear, Gmail, Firecrawl OAuth |
| **OpenClaw** | Local runtime for full coding-agent turns |
| **Stripe / Qdrant / MotherDuck** | Optional SDK scaffolds in template layer |

---

## Dashboard

| Capability | Details |
|------------|---------|
| **Compose** | Describe your product; optional max-turn budget |
| **Live build** | SSE timeline, agent log, tests, diff, browser shots |
| **Ship Receipt** | Copy-paste proof: GitHub, Linear, Gmail, sponsor ledger |
| **Manual takeover** | Queue steering messages mid-run |
| **Projects** | Sidebar history, concurrent builds, per-project turn limits |
| **Settings** | Keys, agents, usage failover |

---

## CLI

| Command | Purpose |
|---------|---------|
| `loopy serve` | Local UI at `:8787` |
| `loopy run --idea "…" --agent codex` | Headless full loop with live phase output |
| `loopy run --verbose` | Stream agent CLI lines during the build |
| `loopy run --demo` | Full pipeline without live API keys |
| `loopy doctor` | Verify keys, Composio connections, agents on PATH |
| `loopy projects` | List local projects |
| `loopy portfolio` | Portfolio health summary |
| `loopy queue-add <id>` | Queue project for batch run |
| `loopy queue-run` | Run next queued project |
| `loopy schedule --enable` | Enable periodic scheduler |
| `loopy pitch` | Advanced: Stripe SDK preset via CLI (12 turns) |

---

## Onboarding

1. Add **Tavily**, **Nebius**, and **Composio** API keys + a stable Composio user ID.
2. In [Composio dashboard](https://dashboard.composio.dev), create Auth Configs for GitHub, Linear, Gmail, Firecrawl.
3. Paste each `ac_…` ID into Loopy → **Connect** each toolkit.
4. Pick your coding agent (Codex / Claude Code authenticate locally).
5. Loop.

Copy `.env.example` for reference — all secrets end up in `~/.loopy/config.json`.

---

## Repository layout

```text
loopy/
├── loopy/                  # Python package
│   ├── orchestrator.py     # Main build loop
│   ├── server.py           # FastAPI — dashboard, SSE, REST API
│   ├── cli.py              # Typer CLI
│   ├── cli_progress.py     # Live progress for headless runs
│   ├── agents/             # Agent registry + execution
│   ├── integrations/       # Composio, git, Linear
│   ├── memory/             # Mem0 + SuperCompress bridge
│   ├── research/           # Tavily + Firecrawl
│   ├── review/             # pytest + Playwright QA
│   ├── templates/          # Project scaffolds (greenfield default)
│   └── ship_receipt.py     # Proof-of-ship payload
├── app/                    # Local dashboard + onboarding UI
├── web/                    # Marketing site (loopy.yachts)
├── tests/                  # pytest suite (CI on every push)
├── scripts/                # Utility scripts
├── install.sh              # One-line installer
├── bootstrap.sh            # Dev environment setup
└── pyproject.toml          # Package metadata + dependencies
```

---

## Development

```bash
git clone https://github.com/arjunkshah/loopy.git && cd loopy
./bootstrap.sh && source .venv/bin/activate
python -m pytest tests/ -q          # 83 tests
loopy serve --port 8787             # local dashboard
loopy run --idea "…" --agent codex  # headless with live progress
```

Requirements: Python 3.10+, a coding agent CLI on PATH for live builds. Playwright optional (HTTP fallback for browser QA).

---

## BuilderShip

Loopy targets the official **BuilderShip** rubric:

| Axis | How Loopy delivers |
|------|---------------------|
| **Working demo** | Idea → live build → Ship Receipt with GitHub, Linear, Gmail |
| **Integration depth** | Every sponsor wired into the orchestrator, not a logo slide |
| **Usefulness** | Solo founder goes from idea to tracked MVP without babysitting turns |
| **Code quality** | 83 pytest tests, CI on every push, bounded routing, explicit failure handling |
| **Story** | Local-first agent company — one loop, one receipt, judge-verifiable proof |

### What judges can verify

1. **`loopy doctor`** — keys, Composio OAuth, 43 coding agents on PATH
2. **Dashboard live run** — SSE timeline shows Tavily → Nebius → agent → QA → Composio
3. **Ship Receipt** — copy-paste ledger: repo URL, Linear project, Gmail kickoff, sponsor integrations
4. **`loopy run --demo`** — full setup pipeline without keys (agent step skipped by design)
5. **GitHub / Linear tabs** — real repos and tickets created during the run, not mock data

---

## License

MIT — see [LICENSE](LICENSE).
