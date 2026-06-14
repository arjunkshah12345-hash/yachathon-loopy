# Loopy

**The full loop from idea to shipped code — on your machine, with your keys.**

[![Website](https://img.shields.io/badge/website-tryloopy.vercel.app-4a90a4)](https://tryloopy.vercel.app)
[![License: MIT](https://img.shields.io/badge/License-MIT-pink.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

Loopy is a local, open-source agentic builder that researches an idea, compresses context, routes coding-agent turns, runs QA, and ships through GitHub, Linear, Firecrawl, and Gmail.

**Live site:** [tryloopy.vercel.app](https://tryloopy.vercel.app) · **Demo:** [tryloopy.vercel.app/demo.html](https://tryloopy.vercel.app/demo.html) · **Showcase:** [#9 on ship.builders](https://ship.builders/showcase) · **Repo:** [github.com/arjunkshah/loopy](https://github.com/arjunkshah/loopy)

## Quickstart

```bash
git clone https://github.com/arjunkshah/loopy.git
cd loopy
./bootstrap.sh
source .venv/bin/activate
loopy serve
```

Open [http://127.0.0.1:8787](http://127.0.0.1:8787) and complete onboarding.

## Onboarding

1. Add a Tavily API key, Nebius API key, Composio API key, and stable Composio user ID.
2. In the [Composio dashboard](https://dashboard.composio.dev), create one Auth Config for each required toolkit:
   - GitHub
   - Linear
   - Gmail
   - Firecrawl
3. Paste each `ac_...` Auth Config ID into Loopy.
4. Click Connect for each toolkit and finish the hosted Composio Connect Link flow.
5. Loopy verifies all four connected accounts before enabling a live build.

Auth Config IDs define how each toolkit authenticates. Connected accounts hold the actual user credentials and are linked to the Composio user ID. Loopy stores only configuration in `~/.loopy/config.json`; Composio manages OAuth tokens and API-key credentials.

## Pipeline

| Stage | Tool |
|---|---|
| Research | Tavily + Firecrawl (Composio) |
| Memory | Mem0 + SuperCompress |
| Plan and route | Nebius Token Factory |
| Build | Codex, Claude Code, OpenCode, or Cursor Agent |
| QA | Tests + browser review |
| Ship | GitHub + Linear + Gmail through Composio |
| SDK templates | Stripe, Qdrant, MotherDuck (BuilderShip) |

The build loop stops when Nebius marks the MVP complete, when Linear is complete with clean QA, or when clean QA is followed by repeated no-op routing. The configured turn budget remains an emergency ceiling.

## Verify setup

```bash
loopy doctor
```

`loopy doctor` checks API keys, all four Auth Config IDs, active Composio connected accounts, and installed coding-agent CLIs.

## Run

```bash
loopy serve
loopy run --idea "Build a focused developer tool" --agent codex
loopy run --demo
```

The dashboard provides an optional prompt, local folder selection, project history, live agent output, test results, diffs, browser QA, Linear/GitHub links, and completion status.

## Project layout

```text
loopy/     Python package and orchestration
app/       Local onboarding and dashboard
web/       Marketing site deployed on Vercel
tests/     Pytest suite
docs/      Architecture, demo, and submission docs
```

- [Demo walkthrough](docs/DEMO.md)
- [Hackathon brief](docs/HACKATHON.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)

## Development

```bash
source .venv/bin/activate
python -m pytest tests/ -q
```

## License

MIT — see [LICENSE](LICENSE).
