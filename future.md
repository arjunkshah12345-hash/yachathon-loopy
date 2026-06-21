# Loopy Future

## Executive Summary

Loopy should not become another coding agent. The market is already crowded with tools that help an individual developer write, review, or ship code faster: Cursor, Claude Code, OpenAI Codex, GitHub Copilot agents, Devin, Factory, OpenHands, Amp, Ara, and many others.

The larger opportunity is above the individual coding assistant layer.

**Loopy should become the enterprise agent operating system for software delivery.**

That means Loopy is the place where engineering organizations create, route, govern, observe, evaluate, and improve fleets of software agents across repos, tickets, CI/CD, docs, incidents, services, and teams.

The core thesis:

> The future of software engineering is not one engineer using one agent. It is every engineer managing a bench of agents inside a company-wide system of memory, policy, permissions, evaluation, and delivery.

Loopy should turn scattered AI coding sessions into a repeatable enterprise operating model.

---

## The Category We Should Own

### Current market categories

The agentic software market is splitting into three layers:

1. **Developer coding surfaces**
   - Cursor
   - Claude Code
   - OpenAI Codex
   - GitHub Copilot coding agent
   - Devin
   - Amp
   - Ara
   - OpenHands Cloud

   These products optimize for individual developer productivity, task completion, code generation, review, and background work.

2. **Agent frameworks and runtimes**
   - LangGraph
   - Deep Agents
   - CrewAI
   - AutoGen
   - Microsoft Agent Framework
   - OpenHands runtime

   These products optimize for building agent systems: persistence, tools, memory, subagents, workflows, MCP, orchestration, and runtime control.

3. **Enterprise agent control planes**
   - GitHub AI Controls
   - Cursor Enterprise
   - Claude Code Enterprise setup
   - Codex Enterprise controls
   - Factory Enterprise
   - OpenHands Enterprise
   - LangSmith Deployment

   These products optimize for governance, deployment, identity, access control, audit logs, observability, model routing, and compliance.

### Where Loopy should sit

Loopy should sit above coding agents and above frameworks.

Loopy should be:

> **The enterprise control plane and memory layer for software-agent work.**

Not the model.
Not the editor.
Not the CLI.
Not just an agent framework.

Loopy should be the system that decides:

- What work should be delegated
- Which agent should do it
- What context the agent needs
- What the agent is allowed to touch
- Which tests and policies must pass
- Who must approve the output
- Whether the work was actually useful
- What the organization should learn from the run

---

## Positioning

### One-liner

**Loopy is the agentic engineering OS for teams that ship at scale.**

### Longer version

Loopy gives every engineering organization a governed workforce of coding, testing, review, migration, docs, incident, and infrastructure agents that understand the company’s codebase, ownership model, engineering history, policies, and delivery workflows.

### Investor version

Loopy is the enterprise control plane for AI software agents. It coordinates, governs, evaluates, and improves fleets of agents across repos, issues, CI/CD, docs, incidents, and engineering teams.

### Enterprise buyer version

Loopy helps platform and engineering leaders safely deploy AI agents across the software delivery lifecycle, with policy controls, audit trails, private execution, memory, evaluation, and measurable productivity outcomes.

### What we should stop saying

Avoid:

- “Fully autonomous coding agent”
- “Builds products while you sleep”
- “A company of agents” with no concrete workflow
- “Human does nothing”
- “Just keeps looping until done”
- “Uses Nebius/Tavily/Firecrawl/etc.” as the main pitch

Say instead:

- “Enterprise agent operating system”
- “Governed agent workforce”
- “Company memory graph”
- “Agent SLOs”
- “Cross-repo maintenance loops”
- “Policy-aware software agents”
- “Every engineer manages a bench of agents”
- “Every agent run makes the organization smarter”

---

## The Overarching Goal

Loopy’s long-term goal is to become the **system of record and system of action for agentic software work inside enterprises**.

Today, engineering work is scattered across:

- GitHub
- GitLab
- Linear
- Jira
- Slack
- CI/CD logs
- PagerDuty
- Datadog
- Notion
- Confluence
- Google Docs
- Runbooks
- Design docs
- Tribal knowledge
- PR comments
- Old incidents
- Codeowners
- Service catalogs

AI agents fail in enterprises because they do not understand this complete operating system.

Loopy’s goal is to unify that context into an actionable memory and workflow layer so agents can safely work inside real companies.

The end-state:

> Every engineer at a company like Meta, Stripe, Shopify, Airbnb, Datadog, or Uber has a Loopy bench of agents that helps them plan, code, test, review, migrate, debug, document, and ship — under company-specific policy and with full auditability.

---

## Target Audience

### Initial ICP

Loopy should start with engineering organizations that have:

- 200 to 5,000 engineers
- Many repos or a large monorepo
- Strong platform engineering team
- Significant backlog of migrations, tech debt, flaky tests, and maintenance work
- High review burden
- Existing adoption of AI coding tools
- Security/compliance needs that make unmanaged agents risky

Best early customers:

- Developer productivity teams
- Platform engineering teams
- Infrastructure teams
- Enterprise SaaS companies
- Fintech companies
- AI-native companies scaling quickly
- Large engineering orgs with painful migration backlogs

### Long-term ICP

Loopy should eventually target:

- Meta-scale engineering organizations
- Large cloud/software companies
- Financial services engineering teams
- Regulated healthcare/insurance tech
- Enterprise SaaS companies
- AI-native startups with many autonomous workflows
- Internal tools/platform orgs
- Government/defense-adjacent software teams, if private deployment is strong

---

## Key Personas

### 1. Individual Engineer

What they want:

- Delegate boring work
- Understand unfamiliar code
- Fix bugs faster
- Generate tests
- Reduce context switching
- Avoid constantly re-explaining the repo to every agent

Loopy promise:

> “You have a bench of agents that already understands your team, your repo, your rules, and your current work.”

Core features for them:

- Agent bench
- Task delegation
- Repo Q&A
- PR generation
- Test/debug loops
- Review summaries
- Run evidence
- Saved memories and playbooks

### 2. Staff Engineer / Tech Lead

What they want:

- Coordinate work across multiple services
- Maintain architecture quality
- Avoid bad AI-generated diffs
- Enforce team standards
- Execute migrations safely
- Reduce review burden

Loopy promise:

> “You can launch controlled loops across your domain and know exactly what changed, why, and who approved it.”

Core features for them:

- Mission planning
- Cross-repo task decomposition
- Ownership routing
- Architecture policy checks
- Review agents
- Migration dashboard
- Risk scoring
- Agent SLOs

### 3. Engineering Manager / VP Engineering

What they want:

- Faster delivery
- Lower engineering toil
- Less tech debt
- Measurable ROI from AI
- Better visibility into agent work
- No uncontrolled security risk

Loopy promise:

> “Your team can safely increase throughput without creating review chaos or governance risk.”

Core features for them:

- Productivity dashboard
- Agent acceptance rate
- Cost per accepted PR
- Cycle time reduction
- Backlog burn-down
- Maintenance loop progress
- Review burden metrics
- Team adoption analytics

### 4. Platform Engineering / Dev Productivity

What they want:

- Safe rollout across the company
- Integration with GitHub, CI, Jira, Slack, etc.
- Model/provider control
- Centralized policy
- Private execution
- Observability
- Cost controls

Loopy promise:

> “You can operate software agents like internal infrastructure.”

Core features for them:

- Admin console
- SSO/SCIM/RBAC
- Model routing
- BYOK
- Private workers
- Audit logs
- MCP/tool allowlists
- Cost budgets
- Eval dashboards
- Agent templates

### 5. Security / Legal / Compliance

What they want:

- Data flow clarity
- No secret leakage
- Access controls
- Auditability
- Retention controls
- Approval workflows
- Private deployment options

Loopy promise:

> “Agents can be governed, observed, restricted, and audited before they ever touch sensitive systems.”

Core features for them:

- Policy engine
- Risk tiers
- Sensitive file detection
- Secrets redaction
- Immutable audit logs
- Data retention controls
- Private/VPC/on-prem workers
- Approval gates
- Compliance reports

---

## Competitive Landscape

### Cursor

Cursor owns the AI-native editor experience. It is strong for individual and team developer productivity, especially inner-loop coding, agentic editing, automations, and cloud/background agents.

Loopy should not compete by building a better editor.

Loopy should integrate with Cursor-like workflows and own the organizational layer above them.

### Claude Code

Claude Code is strong as a terminal/IDE coding agent with subagents, hooks, skills, tool usage, and enterprise deployment options.

Loopy should not compete as a terminal agent.

Loopy should use Claude Code-like agents as workers under Loopy’s control plane.

### OpenAI Codex

Codex is moving toward parallel agent execution, cloud tasks, subagents, skills, MCP, and enterprise administration.

Loopy should not compete on OpenAI model access or ChatGPT integration.

Loopy should compete on company-specific memory, workflow routing, governance, and multi-agent operating discipline.

### GitHub Copilot Agents / Agent HQ

GitHub has the strongest distribution advantage because it is already where code and PRs live.

Loopy should not try to be “GitHub but with agents.”

Loopy should become the cross-system orchestration layer that connects GitHub with Jira/Linear, Slack, docs, CI/CD, incidents, service catalogs, and policy.

### Devin

Devin owns the “AI software engineer” narrative and has strong autonomous task completion branding.

Loopy should not try to be a better Devin clone.

Loopy should position as the system that manages many agents and makes them safe, measurable, and organizationally aware.

### Ara

Ara is especially relevant because it leans into looping: find work, ship, learn, repeat. It has a strong self-driving engineering loop narrative.

Loopy should learn from Ara’s loop framing, but differentiate by going more enterprise and more operational:

- Policy-first
- Org-memory-first
- Multi-team-first
- Governance-first
- Observability-first
- Agent SLO-first

### Factory

Factory is strong on enterprise, policy, security, and agent-native software development.

Loopy should respect this as one of the closest enterprise competitors.

Differentiation must come from Loopy’s work graph, memory graph, mission control, and cross-agent operating model.

### OpenHands

OpenHands has open-source trust, local/self-hosting, sandboxed runtime, and enterprise deployment.

Loopy should avoid competing only as an open-source autonomous coding agent.

Loopy can instead become the control plane that could run OpenHands-like workers.

### LangGraph / CrewAI / AutoGen / Microsoft Agent Framework

These are frameworks and runtimes, not finished enterprise engineering products.

Loopy should use similar primitives:

- Durable execution
- State machines
- Memory
- Checkpoints
- Human-in-the-loop
- Tool calling
- Multi-agent delegation
- Observability

But Loopy should package them into a product for engineering organizations, not just a framework for agent builders.

---

## Core Differentiation

Loopy’s differentiation should be built on seven pillars.

### 1. Company Memory Graph

Loopy should know the company’s software system, not just the current repo.

It should ingest:

- Repos
- PRs
- Code reviews
- Issues
- Design docs
- RFCs
- Incidents
- Postmortems
- CI logs
- Deploy history
- Feature flags
- Service catalog
- Ownership files
- Runbooks
- Slack decisions
- Architecture docs
- Security policies

It should connect them into a graph:

- Service → owner
- Service → dependencies
- API → consumers
- Test → flaky history
- Incident → root cause → follow-up PR
- PR → reviewer feedback → future rule
- Repo → deployment rules
- Team → coding standards
- Migration → playbook → prior outcomes

Competitors read code. Loopy should understand the engineering organization.

### 2. Work Graph

Loopy should model engineering work as durable objects:

- Mission
- Loop
- Task
- Run
- Agent
- Skill
- Policy
- Approval
- Artifact
- Eval
- Memory

This turns agent activity into something inspectable, measurable, and repeatable.

### 3. Policy-Aware Agent Workforce

Agents should not have unlimited freedom.

Every agent should have:

- Role
- Skillset
- Tool permissions
- Repo permissions
- Risk tier
- Budget
- Allowed models
- Approval rules
- Data access rules
- Network access rules
- Deployment boundaries

Example:

> The Payments Migration Agent can read all checkout repos, open draft PRs, run unit tests, and modify non-auth payment adapter files, but cannot merge, cannot access production secrets, and must request review from Payments Infra.

### 4. Agent SLOs

Agents should be managed like services.

Example SLOs:

- Migration Agent: 70% of generated PRs accepted with less than 20% human rewrite
- Review Agent: catches 80% of policy violations before human review
- Test Agent: reduces flaky-test recurrence by 40%
- Docs Agent: keeps public API docs updated within 24 hours of relevant code changes
- Incident Agent: creates follow-up tests/runbook updates within one day of incident closure

This makes agents legible to enterprise leaders.

### 5. Evidence Packs

Every agent run should produce an evidence pack:

- Goal
- Plan
- Files read
- Files modified
- Reasoning summary
- Commands run
- Tests run
- Test results
- Risks
- Policy checks
- Reviewer suggestions
- Linked tickets
- Open questions
- Cost
- Confidence

This reduces review burden and increases trust.

### 6. Continuous Improvement Loop

Every run should improve Loopy.

Loopy should learn from:

- Failed tasks
- Rejected PRs
- Human edits
- Review comments
- Test failures
- Cost overruns
- Policy violations
- Missing context
- Successful playbooks

The memory loop:

1. Agent runs
2. Human reviews
3. Outcome is captured
4. Memory is updated
5. Skills and playbooks improve
6. Future routing gets better

### 7. Provider-Plural Agent Routing

Loopy should not depend on one model or one coding agent.

It should route work to the best worker for the task:

- Claude Code worker
- Codex worker
- OpenHands worker
- Custom internal worker
- Browser/computer-use worker
- Review-only worker
- Test-only worker
- Migration worker
- Lightweight local model worker

Loopy’s moat is not the worker. Loopy’s moat is knowing which worker to use, under what policy, with what context, and how to judge the result.

---

## Dream Feature Set

### Mission Control

A dashboard where teams define high-level software missions.

Examples:

- “Migrate all services from API v2 to API v3”
- “Reduce flaky tests in mobile CI by 30%”
- “Close 100 low-risk bugs from the backlog”
- “Add missing test coverage to high-churn modules”
- “Update runbooks after every P0/P1 incident”
- “Refactor deprecated auth middleware across all services”

Mission Control shows:

- Plan
- Progress
- Agents assigned
- PRs opened
- PRs merged
- Blockers
- Risks
- Owners
- Cost
- ROI
- Review status

### Agent Bench

Every engineer gets a personal/team bench of agents:

- Code Agent
- Test Agent
- Review Agent
- Debug Agent
- Docs Agent
- Migration Agent
- Incident Agent
- Infra Agent
- Security Agent
- Performance Agent
- Repo Archaeologist Agent

Engineers can launch, pause, redirect, or inspect agents.

### Repo Archaeologist

A specialized agent that answers:

- Why was this code written this way?
- Who owns this service?
- What broke last time this file changed?
- Which PR introduced this behavior?
- Which incidents involved this module?
- What are the unwritten rules for this repo?

This is one of the most useful enterprise features.

### Migration Factory

A system for large-scale migrations:

- Detect usage
- Cluster by risk
- Generate migration plan
- Create child tasks
- Open batched PRs
- Run tests
- Route reviews
- Learn from rejected PRs
- Update playbook
- Continue until complete

This should be the flagship enterprise demo.

### Flaky Test Killer

A loop that:

- Reads CI history
- Identifies flaky tests
- Clusters root causes
- Prioritizes by wasted time
- Opens PRs
- Runs repeated validation
- Tracks recurrence
- Shows CI time saved

### Review Bottleneck Breaker

A loop that:

- Reviews PRs before humans
- Flags risky diffs
- Suggests missing tests
- Checks policy violations
- Summarizes changes
- Routes to right reviewers
- Auto-fixes simple review comments

### Incident Follow-Through

After an incident, Loopy:

- Reads incident notes
- Finds related services/files
- Creates follow-up tasks
- Adds missing tests
- Updates runbooks
- Opens hardening PRs
- Tracks completion

### Agent Marketplace

Internal teams can create reusable agents:

- Payments Migration Agent
- Ads Ranking Review Agent
- Mobile Build Fixer
- Privacy Compliance Agent
- Frontend Accessibility Agent
- Infra Config Agent
- Dependency Upgrade Agent

Agents have templates, policies, skills, evals, and owners.

### Agent SLO Dashboard

Shows:

- Acceptance rate
- Merge rate
- Human rewrite rate
- Revert rate
- Review time saved
- Escaped defects
- Cost per accepted PR
- Token spend
- Tool failure rate
- Policy violations
- Agent quality by task type

### Policy Console

Admins define:

- Which agents can access which repos
- Which actions require approval
- Which files are sensitive
- Which tools are allowed
- Which models can be used
- Which environments can be touched
- Which tasks can run automatically
- What requires human approval

### Memory Explorer

A UI to inspect and edit what Loopy believes:

- Team conventions
- Repo rules
- Successful playbooks
- Common failure modes
- Service ownership
- API dependencies
- Known incidents
- Migration history
- Agent feedback

This is important because enterprise memory must be inspectable, correctable, and governable.

---

## Implementation Vision

### Product architecture

Loopy should be designed as two planes.

#### Control Plane

Owns:

- Identity
- Admin settings
- Work graph
- Memory graph
- Task router
- Policy engine
- Agent catalog
- Eval system
- Observability
- Cost controls
- Audit logs
- UI/API

#### Worker Plane

Owns:

- Code execution
- Repo checkout
- Shell commands
- Tests
- Tool calls
- Browser/computer use
- PR creation
- CI interaction
- Sandboxed environments

The worker plane should support:

- Loopy-hosted ephemeral containers
- Customer VPC workers
- On-prem runners
- BYOK/model routing
- Integration with existing coding agents

### Core data model

Important entities:

```text
Organization
Workspace
Team
User
Repo
Service
System
Dependency
Ticket
PullRequest
Incident
Runbook
Mission
Loop
Task
Run
Agent
Skill
Tool
Policy
Approval
EvidencePack
Eval
Memory
Artifact
```

### Core loop

```text
1. User creates Mission or Task
2. Loopy gathers context from Work Graph and Memory Graph
3. Router decomposes task
4. Policy Engine evaluates permissions and risk
5. Agent(s) execute in isolated worker environments
6. Agent produces artifacts and evidence pack
7. Tests/evals/policies run
8. Human reviews when required
9. Outcome is captured
10. Memory, playbooks, and evals are updated
```

### MVP architecture

For the first version, do not overbuild everything.

Build:

- GitHub app
- Linear/Jira integration
- Basic repo indexer
- Simple memory store
- Task runner
- Agent run timeline
- PR creation
- Evidence pack generation
- Basic policy rules
- Admin settings
- Eval dashboard v0

Avoid initially:

- Full agent marketplace
- Complex graph database
- Dozens of agents
- Full self-hosting
- Complex procurement/compliance packaging
- Trying to support every tool

---

## MVP Product

### MVP name

**Loopy Maintenance OS**

### MVP wedge

Autonomous engineering maintenance for enterprise teams.

This includes:

- Dependency upgrades
- Deprecated API migrations
- Flaky test fixes
- Small bug backlog execution
- Missing tests
- Docs drift
- Post-incident follow-ups

### Why this wedge works

It is:

- Painful
- Repetitive
- Measurable
- Enterprise-relevant
- Lower-risk than net-new product work
- Easy to evaluate by PR acceptance and cycle time
- Owned by platform/dev productivity teams

### MVP flow

1. Connect GitHub
2. Connect Linear/Jira
3. Pick a workflow: migration, flaky tests, backlog, docs
4. Loopy indexes repo and recent PRs
5. Loopy creates a mission plan
6. Human approves scope
7. Loopy runs agents in branches
8. Loopy opens draft PRs
9. Loopy attaches evidence packs
10. Human reviews
11. Loopy learns from outcome

### MVP success metrics

- 30+ PRs created per design partner
- 35%+ merge/acceptance rate initially
- 30%+ reduction in issue-to-PR time for scoped tasks
- Clear evidence that review burden does not increase
- Zero sensitive policy violations
- Repeat weekly usage by at least one team

---

## Flagship Demos

### Demo 1: Migration Swarm

Prompt:

> “Migrate all services from the deprecated payments API to the new adapter.”

Loopy:

- Finds usage across repos
- Groups by owner and risk
- Creates migration playbook
- Spawns child agents
- Opens PRs in batches
- Runs tests
- Routes reviews
- Learns from rejected PRs
- Updates remaining PRs
- Shows dashboard

Why it wins:

This looks like enterprise value, not a toy app demo.

### Demo 2: Flaky Test Killer

Prompt:

> “Reduce flaky tests in mobile CI by 30% this month.”

Loopy:

- Reads CI history
- Finds top flakes
- Clusters by root cause
- Opens fixes
- Re-runs tests repeatedly
- Tracks recurrence
- Reports CI time saved

Why it wins:

Every big engineering org understands this pain.

### Demo 3: Review Bottleneck Breaker

Prompt:

> “Review all PRs touching checkout and flag policy, security, and test coverage risks.”

Loopy:

- Reads PRs
- Runs review agents
- Generates evidence packs
- Suggests fixes
- Routes to owners
- Tracks review time saved

Why it wins:

AI creates more code; review becomes the bottleneck. Loopy solves the next problem.

### Demo 4: New Engineer Onboarding

Prompt:

> “Explain this service, its incidents, dependencies, owners, risky files, and five safe starter tasks.”

Loopy:

- Reads code
- Reads PR history
- Reads incidents
- Reads docs
- Maps ownership
- Suggests tasks
- Assigns support agents

Why it wins:

Shows memory, not just code generation.

---

## Roadmap

### Phase 0: Category and Design Partners

Goal:

Validate that Loopy should own enterprise agent operations, not just autonomous coding.

Tasks:

- Interview platform engineering leaders
- Interview staff engineers
- Interview security reviewers
- Identify top 3 painful workflows
- Pick one wedge: migrations, flaky tests, or backlog execution
- Build category narrative

Output:

- Landing page
- Future.md
- Design partner deck
- MVP workflow spec

### Phase 1: Vertical Slice

Goal:

One end-to-end loop from issue to PR with evidence.

Build:

- GitHub integration
- Linear/Jira issue intake
- Repo indexing
- Basic task planner
- Worker execution
- Branch/PR creation
- Test command execution
- Evidence pack
- Run timeline
- Manual approval

Exit criteria:

- A real customer repo gets a useful PR
- Human can inspect every step
- Agent outcome is reviewable

### Phase 2: Maintenance Loops

Goal:

Make Loopy useful weekly.

Build:

- Migration loop
- Flaky test loop
- Docs drift loop
- Dependency upgrade loop
- Small bug loop
- Playbook memory
- Basic evals

Exit criteria:

- 30+ PRs created for a design partner
- Multiple accepted/merged PRs
- Customer asks to run another loop

### Phase 3: Enterprise Controls

Goal:

Make Loopy safe enough for larger deployment.

Build:

- SSO/SAML
- RBAC
- Audit logs
- Model routing
- BYOK
- Secrets redaction
- Repo-level permissions
- Risk scoring
- Approval gates
- Private workers

Exit criteria:

- Security team can approve a pilot
- Platform team can administer usage
- Work can run in customer environment

### Phase 4: Memory Graph

Goal:

Make Loopy compound over time.

Build:

- Work graph
- Service graph
- Ownership graph
- PR/review memory
- Incident memory
- Playbook memory
- Human correction memory
- Memory Explorer UI

Exit criteria:

- Loopy performs better on repeated workflow
- Customer can inspect and edit memories
- Agents use prior failures to avoid repeat mistakes

### Phase 5: Agent Workforce

Goal:

Move from one worker to a governed bench of specialized agents.

Build:

- Agent catalog
- Agent templates
- Agent permissions
- Agent SLOs
- Agent quality dashboards
- Child-agent orchestration
- Internal agent marketplace

Exit criteria:

- Teams can create reusable internal agents
- Different agents are used for different workflow types
- Agent performance is measured like infrastructure

---

## Pricing Strategy

Loopy should not be priced only like a developer tool.

Recommended model:

### Pilot

- Annual platform fee
- Limited repos
- Limited workflows
- Included execution credits
- Hands-on onboarding

### Business

- Platform fee
- Active engineer seats
- Pooled execution usage
- Workflow packs
- Basic admin and policy controls

### Enterprise

- Custom platform fee
- Private worker deployment
- SSO/SCIM/RBAC
- Advanced audit logs
- BYOK/model routing
- Custom agent templates
- Advanced policy engine
- Dedicated support
- Usage pool or committed agent compute

Why hybrid pricing:

- Pure seat pricing makes Loopy look like another coding assistant
- Pure usage pricing creates unpredictable cost fear
- Platform + seats + usage matches enterprise value better

---

## Moat

Loopy’s moat should come from:

### 1. Company-specific memory

The more Loopy runs, the more it understands the company’s engineering system.

### 2. Workflow outcomes

Loopy learns which agents, models, prompts, tests, and playbooks work for each task type.

### 3. Policy and governance depth

Enterprise-specific permissions, approvals, and auditability are hard to bolt on later.

### 4. Cross-system graph

GitHub alone is not enough. The value is in connecting code, tickets, docs, CI, incidents, services, and people.

### 5. Agent SLOs and evals

The company that can measure agent quality best will route and improve agent work best.

### 6. Internal agent marketplace

Once teams build their own agents and playbooks inside Loopy, switching costs grow.

---

## Risks

### Risk 1: GitHub, Cursor, OpenAI, Anthropic, or Devin moves up-stack

Mitigation:

- Be provider-plural
- Own enterprise memory and policy
- Integrate with their agents instead of replacing them
- Focus on cross-system workflows they do not own

### Risk 2: Review burden increases

Mitigation:

- Evidence packs
- Risk scoring
- Scoped workflows
- Human approval gates
- Acceptance-rate dashboards
- Agent SLOs

### Risk 3: Security blocks adoption

Mitigation:

- Private workers early
- BYOK/model routing
- Audit logs
- Tool allowlists
- Secrets controls
- RBAC and approval gates

### Risk 4: The product becomes too abstract

Mitigation:

- Start with concrete workflows
- Migration factory
- Flaky test killer
- Backlog execution
- Review bottleneck breaker

### Risk 5: Cost is unpredictable

Mitigation:

- Per-run budgets
- Model routing
- Cheap model for simple tasks
- Approval thresholds
- Cost per accepted PR
- Usage analytics

---

## Five-Year Vision

In five years, Loopy should be the default operating layer for agentic software delivery.

Every engineering organization will have many coding agents. The scarce thing will not be code generation. The scarce thing will be coordination, trust, memory, governance, and evaluation.

Loopy should become the answer to:

- What are all our agents doing?
- Which agents are effective?
- Which agents are dangerous?
- What work should be delegated?
- What context do agents need?
- What approvals are required?
- How much value did agents create?
- What did the company learn from this run?
- How do we safely scale from 10 agents to 10,000 agents?

The future state:

> Loopy is where engineering leaders define missions, platform teams govern agent infrastructure, engineers manage agent benches, and agents continuously improve the company’s software system.

The endgame is not an autonomous coder.

The endgame is:

> **A company-wide operating system for human-agent software engineering.**

---

## Final Product Principle

Loopy should never be “agents for the sake of agents.”

Loopy should be the product that makes agent work:

- Useful
- Safe
- Measurable
- Governed
- Repeatable
- Observable
- Improving over time
- Native to how real engineering organizations ship software

That is how Loopy becomes viable and different.
