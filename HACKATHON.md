# Loopy — BuilderShip submission

**Showcase:** [ship.builders/showcase](https://ship.builders/showcase) · **Site:** [loopy.yachts](https://loopy.yachts) · **Repo:** [github.com/arjunkshah/loopy](https://github.com/arjunkshah/loopy) · **Discord:** [#buildership](https://discord.gg/buildership)

## Elevator pitch (30s)

Loopy is a **local agent company** on your laptop. You type a product idea — Nebius plans the build, Tavily and Firecrawl research, Mem0 remembers, SuperCompress trims context, your coding CLI builds, and Composio ships GitHub + Linear + Gmail. One loop, your keys, proof on the Ship Receipt.

## Demo script (90s — rubric: speed · soundness · partners)

1. **Site** — [loopy.yachts](https://loopy.yachts) hero mock cycles Tavily → Mem0 → SuperCompress → Codex → Composio.
2. **Local** — `loopy serve` → dashboard → click **Pitch demo** (Stripe SDK template, 12 turns).
3. **Send** — watch Setup timeline: Tavily · Firecrawl · Nebius · Composio.
4. **Build** — live agent stream + turn counter; call out Mem0 recall + KV savings % in sidebar stats.
5. **Ship Receipt** — GitHub, Linear, Gmail, live URL, **Partner integrations** chips (every sponsor).

**Fallback (no keys):** `loopy pitch --demo` or `loopy run --demo`

## Rubric alignment

| Criterion | How Loopy scores |
|-----------|------------------|
| **Speed of demo** | One-click Pitch demo preset · 12-turn budget · `loopy pitch` CLI |
| **Soundness** | 71 pytest tests · CI · real Composio/Tavily/Nebius integrations · turn-budget routing |
| **Partner integration** | Every sponsor in pipeline + Ship Receipt + SDK templates (Stripe, Qdrant, MotherDuck) |

## Sponsor stack

| Sponsor | Role in Loopy |
|---------|---------------|
| **Tavily** | Ideation + market research |
| **Firecrawl** | Deep scrape via Composio |
| **Mem0** | Persistent recall before each build turn |
| **SuperCompress** | Learned KV eviction (~65% context savings) |
| **Nebius Token Factory** | Plan · brand · route (Llama 3.3 70B) |
| **Composio** | GitHub · Linear · Gmail · Firecrawl OAuth |
| **OpenClaw** | Selectable local agent runtime |
| **Stripe** | SDK template — Checkout + webhooks scaffold |
| **Qdrant** | SDK template — vector RAG scaffold |
| **MotherDuck** | SDK template — DuckDB analytics scaffold |

## Quick commands

```bash
loopy serve              # local UI
loopy pitch              # load hackathon preset + run
loopy pitch --demo       # safe fallback without live keys
loopy doctor             # verify keys + Composio connections + agents
loopy run --demo         # headless demo loop
```

## What to show judges

- **Impact:** idea → researched plan → built repo → tracked in Linear → email summary → deploy URL
- **Hard problem solved:** long autonomous loops without context blow-up (SuperCompress) or infinite spinning (Nebius turn routing)
- **Local-first:** keys in `~/.loopy/` — not a hosted sandbox
