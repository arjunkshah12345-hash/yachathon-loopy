# Loopy — Demo script for judges

Use this for a live demo or recorded walkthrough. Total time: **3–5 minutes**.

---

## Before you start

```bash
git clone https://github.com/arjunkshah/loopy.git
cd loopy
./bootstrap.sh
source .venv/bin/activate
loopy serve
```

Open **http://127.0.0.1:8787**

**Option A — Full demo:** Composio + Tavily + Nebius keys and Composio integration fields in onboarding. Codex/Claude Code authenticate via local CLI.

**Option B — No keys:** `export LOOPY_DEMO=1` before `loopy serve`, or run `loopy run --demo` from CLI.

---

## Act 1 — Positioning (30 sec)

> "Loopy runs the entire software loop locally. Tavily finds the idea, Firecrawl researches it, SuperCompress keeps tokens under control, your coding agent builds it, and Composio ships to GitHub and Linear — all on your machine."

Show the landing page → **Open Loopy**.

---

## Act 2 — Onboarding (45 sec)

Walk through the 4 steps:

1. **Welcome** — what the loop does
2. **Connect** — paste API keys (or skip)
3. **How it works** — prompt → folder → Loop
4. **Open dashboard**

> "Keys are stored in ~/.loopy/config.json — never uploaded."

---

## Act 3 — Run a loop (2 min)

On the **Loop** tab:

1. **Prompt (optional):**  
   `A CLI that syncs Linear issues to local markdown files`

2. **Folder:** leave default or set e.g. `~/Projects/linear-sync-demo`

3. Click **Loop**

Narrate the **Setup** timeline as it runs:

- Tavily — finding the idea
- Firecrawl — scraping specs
- Plan + brand — Nebius
- Composio — bootstrapping GitHub/Linear

Then the **Build loop** turns:

- SuperCompress — "see the token savings in stats"
- Agent tab — live CLI output
- Tests tab — pytest/npm results
- Diff tab — files changing
- Ship targets — GitHub + Linear links appear

---

## Act 4 — Close (30 sec)

> "One optional prompt, one button, full loop to a shipped repo. No hosted sandbox, swap agents anytime, and the whole pipeline is open source."

Show:

- [tryloopy.vercel.app](https://tryloopy.vercel.app)
- [github.com/arjunkshah/loopy](https://github.com/arjunkshah/loopy)

---

## Fallbacks

| Issue | Fix |
|-------|-----|
| Agent not found | `loopy doctor` — install Codex or Claude CLI |
| Missing Tavily key | Use `LOOPY_DEMO=1` or skip suggest-heavy paths |
| Run stuck | Check agent tab for CLI errors; restart `loopy serve` |
| Want CLI only | `loopy run --idea "..." --agent codex` |

---

## Suggested prompts (reliable demos)

- `CLI that syncs Linear tickets to markdown`
- `Python API that wraps the Open-Meteo weather API`
- `Todo app with SQLite and a REST API`
