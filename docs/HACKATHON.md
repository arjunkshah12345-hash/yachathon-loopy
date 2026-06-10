# Loopy — Hackathon submission

## Elevator pitch (3 sentences)

Loopy is a local, open-source agent that runs the full software loop on your machine—from market research to merged PR—without handing your keys to a hosted sandbox. It chains Tavily, Firecrawl, and SuperCompress to find an idea, research it, and keep context small, then routes each build turn to Codex, Claude Code, OpenCode, or Cursor Agent and ships through Composio on GitHub, Linear, Firecrawl, and Gmail. One command (`loopy serve`) gives you onboarding, an optional prompt, a folder picker, and a live dashboard to steer autonomous builds while everything stays on your laptop.

---

## Problem

Developers want to go from **idea → working, shipped software** without manually chaining research tabs, context windows, coding agents, tests, and ops tools. Hosted AI sandboxes lock in your keys and repos. Chat-only agents don't close the loop.

## Solution

Loopy is a **local orchestrator** that wires best-in-class APIs into one autonomous pipeline with a simple UX:

1. Optional prompt (or let Tavily pick an idea)
2. Pick a folder on disk
3. Click **Loop**
4. Watch mission control until GitHub/Linear are updated

---

## What we built

| Component | Description |
|-----------|-------------|
| **Orchestrator** | Multi-turn smart router (Nebius) — research once, then build/QA/ship |
| **SuperCompress** | Learned memory layer — ~65% KV savings on research context |
| **Mission control** | Live SSE dashboard: agent stream, tests, git diff, Playwright shots |
| **Onboarding** | Connect Composio, Tavily, Nebius, agent keys in under 2 minutes |
| **Integrations** | GitHub repos, Linear boards, Firecrawl research, Gmail summaries via Composio |
| **Marketing site** | [tryloopy.vercel.app](https://tryloopy.vercel.app) |

---

## Tech stack

| Layer | Technology |
|-------|------------|
| Runtime | Python 3.10+, FastAPI, uvicorn |
| UI | Vanilla HTML/CSS/JS — Geist + EB Garamond design system |
| Research | Tavily, Firecrawl (Composio) |
| Memory | SuperCompress (PyTorch policy) |
| Agents | Codex, Claude Code, OpenCode, Cursor Agent CLIs |
| Planning | Nebius Token Factory (Llama 3.3 70B) |
| Ops | Composio — GitHub, Linear, Firecrawl, Gmail |
| Storage | SQLite + local filesystem (`~/.loopy/`) |
| Deploy | Vercel (static site) + local `loopy serve` |

---

## Sponsor / integration highlights

- **Tavily** — ideation and market signal search
- **Firecrawl** — deep URL scraping for build context
- **Composio** — unified ops layer for GitHub, Linear, Firecrawl, Gmail
- **Nebius** — plan generation and per-turn routing
- **SuperCompress** — custom learned context compression (vendored)
- **OpenAI / Anthropic** — coding agents via local CLIs

---

## Judge demo script (~3 min)

See **[DEMO.md](DEMO.md)** for the full walkthrough.

**TL;DR**

1. Show [tryloopy.vercel.app](https://tryloopy.vercel.app) — explain local-first positioning
2. `loopy serve` → onboarding → connect keys (or demo mode)
3. Enter prompt: *"CLI that converts CSV to pretty markdown tables"*
4. Click **Loop** — narrate setup timeline (Tavily → Firecrawl → plan)
5. Show agent tab streaming, then QA + GitHub link in ship targets
6. Open resulting repo / Linear project

---

## Differentiators

1. **Full loop, not chat** — research, compress, build, test, and ops in one run
2. **Your machine** — keys and repos never leave the laptop
3. **Agent-agnostic** — same loop for Codex, Claude, OpenCode, Cursor
4. **Token-aware** — SuperCompress makes long research economically viable
5. **Ops-native** — Linear + GitHub + team comms automated, not bolted on later

---

## Links

| Resource | URL |
|----------|-----|
| Website | https://tryloopy.vercel.app |
| Source | https://github.com/arjunkshah/loopy |
| Architecture | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Demo script | [DEMO.md](DEMO.md) |
