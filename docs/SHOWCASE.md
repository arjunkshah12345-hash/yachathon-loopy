# Update your BuilderShip showcase entry

Paste these into [ship.builders/showcase](https://ship.builders/showcase) → edit Loopy.

## Links (add all three)

| Field | URL |
|-------|-----|
| **Website** | `https://tryloopy.vercel.app` |
| **Demo** | `https://tryloopy.vercel.app/demo.html` |
| **Repo** | `https://github.com/arjunkshah/loopy` |

Loopy currently shows **Demo + Repo only** — adding **Website** matches every project ranked above you.

---

## Description (paste this)

Loopy is a local agent loop for solo founders: one prompt → researched plan → built repo → Linear + GitHub + Gmail → live deploy URL. **Integration depth:** Tavily ideation, Firecrawl scrape via Composio, **Mem0** recall every turn, **Nebius Token Factory** (Llama 3.3 70B) for plan/route, SuperCompress (~65% KV savings), four Composio toolkits (GitHub, Linear, Gmail, Firecrawl), plus BuilderShip SDK scaffolds for Stripe, Qdrant, and MotherDuck. **Working demo:** hero video + `loopy run --demo` + Ship Receipt with partner proof. 63 tests, CI, local keys only.

---

## Rubric self-check (official 5-axis)

| Axis | Loopy evidence |
|------|----------------|
| **Working demo** | [demo.html](https://tryloopy.vercel.app/demo.html) · `loopy serve` · `--demo` fallback |
| **Integration depth** | 4 Composio OAuth toolkits · Tavily + Firecrawl · Mem0 · Token Factory base URL in code |
| **Usefulness** | Replaces 6-tab workflow for indie devs shipping MVPs alone |
| **Code quality** | 63 pytest · typed orchestrator · SQLite audit log |
| **Pitch** | See [PITCH.md](PITCH.md) — 90 seconds |

Composite: 40% AI + 40% sponsors + 20% investors.

---

## Social post template

Built **Loopy** for @ship_builders — local loop from idea → GitHub PR → live URL.

Tavily + Mem0 + Nebius Token Factory + Composio + SuperCompress. Your keys never leave your laptop.

Demo: https://tryloopy.vercel.app/demo.html

@nebiusai @composio @tavilyai #BuilderShip
