# Loopy — BuilderShip submission

**Showcase:** [#9 on ship.builders/showcase](https://ship.builders/showcase) · **Site:** [tryloopy.vercel.app](https://tryloopy.vercel.app) · **Discord:** [#buildership](https://discord.gg/buildership)

## Elevator pitch

Loopy is a local, open-source agent that runs the full software loop on your machine—from market research to merged PR and live deploy—without handing your keys to a hosted sandbox. It chains **Tavily**, **Mem0**, **SuperCompress**, and **Nebius Token Factory** to research, remember, compress, and route each turn, then ships through **Composio** on GitHub, Linear, Firecrawl, and Gmail. One command (`loopy serve`) gives you onboarding, a one-click BuilderShip demo preset, SDK templates (Stripe, Qdrant, MotherDuck), and a Ship Receipt that proves every partner integration.

---

## Judging rubric alignment

| Criterion | How Loopy scores |
|-----------|------------------|
| **Speed of demo** | `loopy run --demo` in one command · onboard in ~2 min · **BuilderShip demo idea** button · live SSE timeline · 3-page Idea → Build → Shipped flow |
| **Soundness** | 61+ pytest · smart stop conditions (Nebius done / Linear complete / QA clean) · local keys only · git diff + QA each turn |
| **Partner integration** | 9 sponsors on Ship Receipt · Composio 4-toolkit onboarding · Mem0 recall every turn · Token Factory base URL in code · SDK scaffolds |

---

## Sponsor integrations

| Sponsor | Role in Loopy |
|---------|----------------|
| **Tavily** | Ideation + web search at kickoff |
| **Firecrawl** | Deep scrape via Composio |
| **Mem0** | Persistent recall before SuperCompress each turn |
| **SuperCompress** | Learned token eviction (~65% KV savings) |
| **Nebius Token Factory** | Plan, brand, per-turn routing (Llama 3.3 70B) |
| **Composio** | GitHub, Linear, Gmail, Firecrawl auth + ops |
| **Stripe** | BuilderShip SDK template (`stripe-saas`) |
| **Qdrant** | BuilderShip SDK template (`qdrant-rag`) |
| **MotherDuck** | BuilderShip SDK template (`motherduck-analytics`) |

Token Factory keys auto-load into your IDE during the hackathon — paste into onboarding as **Nebius API key**.

---

## Judge demo script (~90 seconds)

1. **[tryloopy.vercel.app](https://tryloopy.vercel.app)** — scroll to **BuilderShip** section (rubric + partners)
2. `loopy serve` → onboarding (Tavily, Nebius Token Factory, Composio, Mem0)
3. Dashboard → click **BuilderShip demo idea** → pick **Stripe SaaS** template → **Start loop**
4. Narrate timeline: Tavily → Mem0 → SuperCompress → agent → Composio ops
5. **Shipped** page — GitHub, Linear, deploy URL, partner chips, KV % + Mem0 count

**Backup:** `LOOPY_DEMO=1 loopy run --demo --idea "CLI markdown tables"`

---

## What top showcase projects do better (and our response)

| Rank | Project | Their edge | Loopy counter |
|------|---------|------------|---------------|
| 1–2 | OpenCMO, Kairos | Vertical product + **Demo video** + polished live app | Add 60s screen recording; emphasize **full dev loop** not single vertical |
| 3 | LineGuard | Emotional vertical + Loom | Our vertical is **developer tooling** — lean into Ship Receipt proof |
| 8 | PricePilot | Commerce agent + live site | We ship **Stripe SDK template** + deploy URL on receipt |

**Gaps to close before boat day:** (1) **60s demo video** URL on showcase, (2) **Website ↗** link on submission (tryloopy.vercel.app), (3) rehearsed live path with `--demo` fallback.

---

## Links

| Resource | URL |
|----------|-----|
| Website | https://tryloopy.vercel.app |
| Source | https://github.com/arjunkshah/loopy |
| Showcase | https://ship.builders/showcase |
| Demo script | [DEMO.md](DEMO.md) |
| Architecture | [ARCHITECTURE.md](ARCHITECTURE.md) |
