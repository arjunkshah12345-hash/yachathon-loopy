# Loopy

**The full loop from idea to shipped code.** Local, open source, your keys.

Tavily finds the idea → Firecrawl deep-researches → SuperCompress compresses context → **Codex / Claude Code / OpenCode / Cursor Agent** builds → Composio operates GitHub, Linear, Slack, Gmail.

## Quickstart

```bash
git clone https://github.com/arjunkshah/loopy.git
cd loopy
./bootstrap.sh
source .venv/bin/activate
loopy serve
```

Open **http://127.0.0.1:8787** — landing page → dashboard with live progress.

See **[ROADMAP.md](ROADMAP.md)** for the full feature plan (ARA-aligned reference product).

### CLI

```bash
loopy doctor
loopy run --demo
loopy run --idea "CLI for X" --agent claude
loopy projects
```

## Pipeline

```
[ Setup — once ]
    → Tavily · Firecrawl · Nebius plan/brand · Composio bootstrap

[ Build loop — until done ]
    → Nebius route → SuperCompress → agent → QA → Linear/GitHub/Slack/Gmail
    → PR on complete (default) or push to main

[ Platform ]
    → Autosuggest · templates · portfolio · overnight queue · webhooks
```

### CLI extras

```bash
loopy portfolio          # all projects health
loopy queue-add <id>     # overnight queue
loopy queue-run          # run next queued
loopy schedule --enable  # cron-style portfolio runner
```

## Your keys (local only)

Stored in `~/.loopy/config.json`:

| Key | Used for |
|-----|----------|
| `TAVILY_API_KEY` | Web ideation |
| `FIRECRAWL_API_KEY` | Deep scrape |
| `COMPOSIO_API_KEY` | GitHub, Linear, Slack, Gmail |
| `OPENAI_API_KEY` | Codex |
| `ANTHROPIC_API_KEY` | Claude Code |
| `NEBIUS_API_KEY` | Build plan generation (optional) |

## Marketing site

Deploy the `web/` folder to Vercel (or any static host) for the marketing site. Product runs locally via `loopy serve`.

## License

MIT
