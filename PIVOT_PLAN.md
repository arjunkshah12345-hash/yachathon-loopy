# Loopy — The Great Pivot Plan

> From "idea → shipped repo" build factory **→** the **agentic engineering OS**: a Jira-style
> ticketing system where agents are first-class assignees that never stop working the board —
> integrated at both the **personal** (every engineer's bench) and **company-wide** (org missions,
> memory, policy) level.
>
> This document translates `future.md` (the vision) into a grounded execution plan based on the
> code we actually have today (commit `Before the great pivot`).

---

## 1. The Core Reframe

`future.md` is dense. Distilled to one sentence the product becomes:

> **Loopy is a ticketing system where work can be assigned to humans *or* to a governed fleet of
> agents that continuously watch the board, pick up work, do it under policy, produce reviewable
> evidence, and get smarter every run — for the individual engineer and the whole company at once.**

Three nouns matter, and they map to the three things you asked for:

| You said | Means | Loopy primitive |
|----------|-------|-----------------|
| "like Jira / ticketing" | Work is durable, assignable, trackable objects | **Ticket / Work Graph** |
| "agents that just keep going" | Agents are long-lived, trigger-driven, never terminate | **Always-on Agent + Trigger system** |
| "personal AND company-wide" | Same system serves the individual and the org | **Scopes: personal bench ↔ org missions** |

### The single biggest conceptual shift

Today the loop **produces** tickets (a build run generates Linear issues). The pivot **inverts** this:

```
TODAY:   idea ──► run_factory (terminates at "done") ──► creates Linear tickets as a side effect
PIVOT:   ticket / trigger ──► agent claims it ──► works under policy ──► evidence ──► review ──► learn ──► back to watching
```

Tickets become **inputs and triggers**, not outputs. Agents become **persistent workers on a board**,
not a script that runs to completion. This one inversion drives every architectural decision below.

---

## 2. What "Personal AND Company-Wide" Actually Means

This duality is the heart of the product. It is **one system, two scopes**, sharing one work graph,
one memory graph, and one policy engine.

### Personal layer (the engineer's bench)
- Every engineer has a **bench of agents** (Code, Test, Review, Debug, Docs, Repo Archaeologist…).
- Tickets **assigned to me** can be re-assigned to one of *my* agents ("hand this to my Test Agent").
- **Personal memory**: my repos, my open PRs, my review feedback, my coding conventions, my past tasks.
- The agent already "knows my repo, my team, my rules, my current work" (future.md persona 1).
- Feels like: *my* IDE-adjacent assistant that runs in the background while I do other things.

### Company-wide layer (org missions & governance)
- **Missions** decompose into many tickets across repos/teams ("migrate all services to API v3").
- **Company Memory Graph**: services → owners → dependencies → incidents → playbooks (shared).
- **Agent Marketplace**: reusable org agents with owners, policies, evals (Payments Migration Agent…).
- **Policy engine** governs *every* agent — personal and company — uniformly (risk tier, repo perms,
  tool allowlists, approval gates, budgets).
- **SLO & ROI dashboards** roll personal + company agent activity into one view for leaders.

### How they integrate (the part that makes it special)
1. **One work graph, scoped by ownership.** A ticket has an owner (a user or a team). Personal tickets
   are just tickets scoped to one user; missions are tickets scoped to a team. The board filters by scope.
2. **Personal agents inherit company policy.** My personal Code Agent still cannot touch `payments/auth`
   or merge to `main` if org policy forbids it. Governance is not optional at the personal layer.
3. **Personal work draws on company memory.** When my agent fixes a bug, it reads the company memory
   graph (who owns this service, what broke last time, the team's conventions) — not just my repo.
4. **Personal runs roll up to company visibility.** Every personal agent run is an `EvidencePack` and a
   `Run` in the same store leaders see in SLO dashboards. Nothing is invisible.
5. **Missions fan out to personal benches.** A company mission can route child tickets to the relevant
   owners' personal benches ("the owner of `checkout-svc` gets an agent-drafted migration PR to review").

> **Implementation consequence:** every core entity carries `(org_id, team_id, user_id, visibility)`.
> "Personal" is just `team_id = null, user_id = me, visibility = private`. "Company" is `team_id = X,
> visibility = team|org`. The same code paths serve both — we never fork the product into two apps.

---

## 3. Gap Analysis — Where We Are vs. Where We're Going

From the architecture map of the current codebase:

| Subsystem | Today | Gap to close | Verdict |
|-----------|-------|--------------|---------|
| **Agent runner** (`loopy/agents/`) | Clean multi-CLI runner, streaming, parallel, quota failover | Runs *locally* full-auto; one-shot per turn. Needs sandboxed/remote exec + persistent sessions | **Reuse core** |
| **Memory / SuperCompress** (`loopy/memory/`) | KV-eviction compressor + Mem0/Supermemory recall | Episode API is build-loop-shaped; no *graph* (service→owner→incident) | **Reuse + extend to graph** |
| **Composio layer** (`loopy/integrations/`) | GitHub/Linear/Gmail/Firecrawl read+write via one `composio_user_id` | Single global identity; must become per-user/per-org | **Reuse, make multi-tenant** |
| **Orchestrator** (`run_factory`) | Terminating loop, hard turn budget, "ship an MVP" framing | Must become trigger-driven, long-lived, ticket-shaped | **Refactor heavily** |
| **Data model** (`store.py`/`config.py`) | SQLite, 3 tables (Project/Run/Queue), plaintext global secrets, no users/orgs/tickets | Needs full multi-tenant schema + Tickets/Agents/Policies/Evidence as first-class | **Replace/extend** |
| **Event bus** (`events.py`) | In-memory, single-process SSE, no auth | Durable, multi-process, per-tenant authz | **Replace** |
| **Job execution** (`BackgroundTasks`) | Fire-and-forget thread | Real durable queue + worker pool + retries | **Replace** |
| **Scheduler** (`schedule.py`) | Single-process interval poller + queue | Generalize into the **Trigger system** (cron + webhook + ticket events) | **Refactor (seed of triggers)** |
| **ProjectTracker** (Linear) | *Generates* tickets from builds | *Consumes* tickets as triggers (invert) | **Invert** |
| **QA** (`review/qa.py`) | pytest/npm + Playwright on a built app | Generalize to per-task verification + CI status | **Refactor** |
| **Frontend** (`app/`) | Vanilla JS, single active run, no auth | Multi-tenant ticket board + agent benches + mission control | **Rebuild (salvage mission-control UX + event contract)** |
| **Marketing / deploy / brand / suggest** | Product-launch features | Irrelevant to enterprise agent OS | **Drop** |

**The clean path:** keep the **agent runner + memory + Composio + the event-streaming contract** as a
reusable "runtime core," and build a new multi-tenant **control plane** (orgs/users/tickets/agents/
triggers/policy/durable jobs) around it.

---

## 4. Target Architecture

`future.md` calls for two planes. Grounded for our stack:

### Control Plane (the new build)
Owns identity, work graph, memory graph, ticket router, policy engine, agent catalog, evals,
observability, cost, audit, UI/API. **This is mostly new code.**

### Worker Plane (evolve from `agents/` + `orchestrator`)
Owns repo checkout, shell, tests, tool calls, PR creation, sandboxed execution. **This is the existing
runner, wrapped to run as durable jobs in isolated environments instead of inline threads.**

### Recommended technical foundation
- **Datastore:** migrate `~/.loopy/loopy.db` (SQLite) → **Postgres** for multi-tenant. Keep a SQLite
  "local/solo" mode for the personal-only single-machine experience (the current users keep working).
- **Job queue + workers:** introduce a durable queue (start simple: Postgres-backed queue table +
  worker poller, reusing `schedule.py`'s loop shape; graduate to Redis/RQ or Temporal if needed).
- **Event log:** replace in-memory pub/sub with a durable, fan-out-able stream (Postgres `LISTEN/NOTIFY`
  or Redis pub/sub) so SSE survives restarts and scales horizontally. Add per-tenant authz on the stream.
- **Auth:** org/user/team + session auth + RBAC now; SSO/SCIM later (Phase 3, matches future.md).
- **Secrets:** per-org encrypted credential vault (not one global plaintext `config.json`).

### The new core data model (replaces 3-table schema)

```text
Organization ─┬─ Team ─┬─ User
              │        └─ Membership(role)
              ├─ Repo / Service / System / Dependency        (Company Memory Graph)
              ├─ Integration(credentials, per-tenant)
              └─ Policy / RiskTier

Ticket ───────┬─ source(human|jira|linear|github|agent|incident|mission)
              ├─ assignee(user_id | agent_id)        ← agents are assignees
              ├─ scope(org_id, team_id, user_id, visibility)
              ├─ status / priority / repo / service / risk_tier
              └─ links(PR, incident, mission, runs[])

Mission ──────► decomposes into many Tickets (cross-repo)
Agent ────────┬─ kind(code|test|review|migration|docs|incident|infra|archaeologist…)
              ├─ scope(personal bench | org marketplace)
              ├─ policy / skills / allowed tools / allowed repos / budget / SLOs
              └─ template(reusable)
Trigger ──────┬─ kind(ticket_assigned | ticket_status | cron | webhook | mission_fanout)
              └─ → enqueues a Run
Run ──────────► an agent working one Ticket (reuses today's Run/phases/agent_log)
EvidencePack ─► goal, plan, files read/modified, commands, tests, risks, policy checks, cost, confidence
Eval / Memory / Artifact / Approval
```

### The new core loop (replaces `run_factory`'s terminating loop)

```text
WATCH  (always-on)         WORK  (per ticket)                  LEARN
─────────────────          ──────────────────                 ─────────────
Trigger fires       ──►    1. Gather context (work + memory graph)
(ticket/cron/webhook)      2. Policy engine checks perms + risk
                           3. Agent executes in isolated worker
                           4. Produce artifacts + EvidencePack
                           5. Tests / evals / policy gates
                           6. Human approval if required   ──►  7. Capture outcome
                                                                8. Update memory + playbooks + evals
                                                                9. Agent returns to WATCH
```

The current `RunContext`, phase/event machinery, `TurnPlan` routing, SuperCompress, memory recall, and
the agent runner all slot into **step 3–5**. We are wrapping the existing engine in a watch/learn shell,
not throwing it away.

---

## 5. Phased Roadmap (grounded in our code)

Aligned to `future.md`'s phases, but each phase names concrete code moves.

### Phase 0 — Foundation & reframe *(here; mostly schema + plumbing)*
**Goal:** tickets and agents exist as first-class, multi-tenant objects; the loop can be *triggered*.
- Introduce `Organization / Team / User / Membership` + auth scaffolding.
- New `tickets` and `agents` tables; `Ticket` and `AgentDef` dataclasses alongside existing `Project/Run`.
- Add `(org_id, team_id, user_id, visibility)` to `Run` and new entities.
- Build the **Trigger** abstraction by generalizing `schedule.py` (cron now; webhook/ticket-event next).
- Per-tenant Composio identity (replace global `composio_user_id`).
- **Keep `run_factory` working** in "solo/local" mode so nothing breaks during the migration.

**Exit:** I can create a ticket, assign it to an agent, and a trigger enqueues a run that uses the
existing engine to work it. Single-tenant still works.

### Phase 1 — Vertical slice: ticket → agent → PR → evidence
**Goal:** one end-to-end governed loop from a real ticket to a reviewable PR (future.md Phase 1).
- Refactor `run_factory` → `run_ticket(ticket, agent, ctx)`: drop brand/marketing/deploy phases;
  keep research(optional)/compress/agent/QA/ops.
- **Invert `ProjectTracker`**: read tickets *from* Jira/Linear/GitHub Issues as triggers; write back
  status + PR links + evidence (reuse the existing Composio read/write).
- Generate the first **EvidencePack** from existing run data (files touched, tests, diff, cost, QA).
- Rebuild the minimum frontend: a **ticket board** + a **run timeline** (salvage mission-control UX +
  the `handleEvent` SSE contract from `dashboard.js`).
- Manual approval gate before PR merge (reuse manual-takeover plumbing).

**Exit:** a real repo gets a useful PR from a ticket; every step is inspectable; outcome is reviewable.

### Phase 2 — Maintenance loops (the MVP wedge)
**Goal:** Loopy is useful weekly. `future.md`'s **"Loopy Maintenance OS"** wedge.
- Ship loop templates as **reusable agents**: Migration, Flaky-Test Killer, Docs Drift, Dependency
  Upgrade, Small-Bug backlog.
- A **Mission** decomposes into batched child tickets across repos; agents work them continuously.
- Playbook memory (extend `skills.py` from files → DB, scoped per team).
- Basic evals (acceptance rate, merge rate) from EvidencePacks.

**Exit (future.md metrics):** 30+ PRs per design partner, 35%+ acceptance, weekly repeat usage.

### Phase 3 — Enterprise controls
SSO/SAML, RBAC, audit logs, model routing, BYOK, secrets redaction, repo-level perms, risk scoring,
approval gates, private workers. (Makes the worker plane deployable in a customer VPC.)

### Phase 4 — Memory Graph
Turn the flat memory store into the **Company Memory Graph** (service→owner→incident→playbook). Add the
**Memory Explorer** UI. Agents use prior failures to avoid repeat mistakes. Repo Archaeologist ships here.

### Phase 5 — Agent Workforce
Agent catalog, templates, permissions, **SLOs**, quality dashboards, child-agent orchestration, internal
**Agent Marketplace**. This is where "every engineer manages a bench" + "company-wide governance" fully land.

---

## 6. The "Always-Running" Engine (how agents "just keep going")

Concretely, an agent is a **durable subscription to triggers**, not a process you start:

1. **Agent definition** lives in the DB (`agents` table): kind, scope, policy, skills, allowed repos/tools.
2. **Triggers** bind work to agents:
   - `ticket_assigned` → agent wakes when a ticket is assigned to it.
   - `ticket_status` → e.g. moved to "Ready for agent".
   - `cron` → "every night, scan CI for new flaky tests" (generalize `schedule.py`).
   - `webhook` → CI failed / incident opened / PR opened (reuse `webhooks.py` signing, add inbound).
   - `mission_fanout` → a mission spawns child tickets that auto-assign to agents.
3. **Worker pool** claims queued runs (concurrency caps already exist: `count_running_runs`,
   `max_concurrent_runs`), executes via the current runner, emits the same SSE events.
4. **After a run**, the agent records outcome → updates memory/evals → **returns to watching**. No `done`
   terminal state for the *agent*; only individual *runs* complete.

> The current `schedule.py` daemon (poll → dequeue → run, with concurrency cap) is the seed. We expand
> its trigger sources from "interval only" to the list above, and its work source from "queued projects"
> to "tickets assigned to agents."

---

## 7. Locked Decisions (defaults)

These forks were settled with the recommended defaults so the plan is decisive. Revisit any time.

1. **Deployment model:** **Local-first / solo first.** Evolve SQLite, keep the single-machine personal
   experience working, add multi-tenant Postgres + auth + workers in Phase 3. Keeps the demo alive and
   ships fastest. → *Phase 0 stays light.*
2. **Ticketing system of record:** **Loopy owns the board** (its own tickets + work graph), with
   optional outbound sync to Jira/Linear. This protects the work-graph moat from `future.md`; full
   bidirectional sync is a Phase 2+ enhancement.
3. **Build strategy:** **Evolve `loopy/` in place behind feature flags.** New entities live alongside
   `Project/Run`; the current `run_factory` flow stays the default until `run_ticket` is proven.
4. **First wedge:** **Migration Factory** as the flagship (most enterprise-credible demo in `future.md`),
   with Flaky-Test Killer as the fast follow.
5. **GTM scope to polish first:** **Personal bench first (bottoms-up)**, since local-first makes the
   single engineer the cheapest path to a working loop; company missions layer on once scopes exist.

---

## 8. Recommended Immediate Next Steps (Phase 0 slice)

Assuming we keep the demo alive and evolve in place:
1. Add multi-tenant scope columns + `tickets` and `agents` tables (new `store` module, non-breaking).
2. Define `Ticket`, `AgentDef`, `Trigger`, `EvidencePack` dataclasses.
3. Generalize `schedule.py` → `triggers/` (cron + ticket-assigned to start).
4. Wrap `run_factory` as `run_ticket(...)` behind a feature flag; old flow stays default.
5. Invert one integration: read a Linear/GitHub issue as a trigger and have an agent work it end-to-end.
6. Minimal ticket-board UI reusing the existing SSE `handleEvent` contract.

---

## 9. Guiding Principle (from `future.md`)

> Loopy should never be "agents for the sake of agents." Every run must be **useful, safe, measurable,
> governed, repeatable, observable, and improving over time** — native to how real engineering orgs ship.

Every feature we build gets checked against: *does this make agent work more trustworthy and more
measurable for both the individual and the organization?* If not, it waits.
