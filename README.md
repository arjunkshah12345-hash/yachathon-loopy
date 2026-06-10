# Loopy

**The full loop from idea to shipped code — on your machine, with your keys.**

[![Website](https://img.shields.io/badge/website-tryloopy.vercel.app-4a90a4)](https://tryloopy.vercel.app)
[![License: MIT](https://img.shields.io/badge/License-MIT-pink.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

Loopy is a local, open-source agentic builder that runs the entire software loop: research an idea, compress context, route coding-agent turns, QA the result, and sync GitHub · Linear · Firecrawl · Gmail — without a hosted sandbox or vendor lock-in.

**Live site:** [tryloopy.vercel.app](https://tryloopy.vercel.app) · **Repo:** [github.com/arjunkshah/loopy](https://github.com/arjunkshah/loopy)

---

## Why Loopy

Most AI builders stop at a chat window. Real teams **research → plan → build → test → ship → communicate** in one loop. Loopy automates that loop locally:

| Stage | Tool |
|-------|------|
| Ideate | **Tavily** — web search + synthesis |
| Research | **Firecrawl** — deep scrape via Composio |
| Compress | **SuperCompress** — learned KV eviction (~65% token savings) |
| Build | **Codex / Claude Code / OpenCode / Cursor Agent** — your CLI |
| Route | **Nebius** — smart per-turn planner |
| Ship | **Composio** — GitHub, Linear, Firecrawl, Gmail |

Everything runs on your Mac. Keys live in `~/.loopy/config.json` only.

---

## 60-second demo

```bash
git clone https://github.com/arjunkshah/loopy.git && cd loopy
./bootstrap.sh && source .venv/bin/activate
loopy serve
```

1. Open **http://127.0.0.1:8787** → **Open Loopy**
2. Complete onboarding (connect API keys — or skip and use demo mode)
3. Optional prompt → pick a local folder → click **Loop**
4. Watch mission control: agent stream, tests, diff, browser QA, timeline

**No keys?** `loopy run --demo` or set `LOOPY_DEMO=1`.

Full judge walkthrough: **[docs/DEMO.md](docs/DEMO.md)** · Submission brief: **[docs/HACKATHON.md](docs/HACKATHON.md)**

---

## How it works

```mermaid
flowchart LR
  subgraph setup [Setup once]
    T[Tavily] --> F[Firecrawl]
    F --> P[Plan + Brand]
    P --> C[Composio bootstrap]
  end
  subgraph loop [Build loop]
    R[Nebius router] --> S[SuperCompress]
    S --> A[Coding agent]
    A --> Q[QA suite]
    Q --> O[GitHub / Linear / Gmail]
  end
  setup --> loop
  loop --> R
```

---

## Quickstart

### Install

```bash
git clone https://github.com/arjunkshah/loopy.git
cd loopy
./bootstrap.sh
source .venv/bin/activate
```

### Run the app

```bash
loopy serve
# → http://127.0.0.1:8787
```

### CLI (headless)

```bash
loopy doctor                              # check agents + keys
loopy run --demo                          # full pipeline, no APIs
loopy run --idea "CLI for X" --agent claude
loopy projects                            # list local loops
```

---

## Project layout

```
loopy/
├── loopy/           # Python package — orchestrator, agents, integrations
├── app/             # Local UI (landing, onboarding, dashboard)
├── web/             # Marketing site (Vercel)
├── tests/           # pytest suite
├── docs/            # Hackathon + architecture docs
└── bootstrap.sh     # one-command setup
```

Deep dive: **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**

---

## API keys (local only)

| Key | Purpose |
|-----|---------|
| `COMPOSIO_API_KEY` | Firecrawl, GitHub, Linear, Gmail |
| `TAVILY_API_KEY` | Web ideation (required) |
| `NEBIUS_API_KEY` | Build plan + turn routing (required) |
| Composio integration fields | GitHub owner, Linear team ID, Firecrawl user ID, Gmail notify |
| Codex / Claude Code | Local CLI login — no keys stored in Loopy |

Configure in the onboarding flow or **Settings** tab. See `.env.example` for reference.

---

## What makes it hackathon-ready

- **End-to-end autonomy** — one button from optional prompt to PR-ready repo
- **Real integrations** — not mocked; Composio operates live GitHub/Linear/Firecrawl/Gmail
- **Token economics** — SuperCompress keeps long research dumps affordable
- **Agent choice** — swap Codex, Claude, OpenCode, or Cursor per run
- **Local-first privacy** — no hosted keys, no sandbox lock-in
- **Polished UX** — onboarding, mission control dashboard, live SSE progress

---

## Development

```bash
source .venv/bin/activate
python -m pytest tests/ -q
```

---

## Links

- Website: [tryloopy.vercel.app](https://tryloopy.vercel.app)
- SuperCompress: [github.com/arjunkshah/supercompress](https://github.com/arjunkshah/supercompress)
- Roadmap: [ROADMAP.md](ROADMAP.md)

## License

MIT — see [LICENSE](LICENSE).
