/** Circular dashboard — live SSE progress */

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];

let activeProjectId = null;
let activeRunId = null;
let eventSource = null;
let agentPollTimer = null;
let pipeline = [];
let currentTurn = 0;
let setupCollapsed = false;

const SETUP_PHASES = new Set([
  "tavily",
  "firecrawl",
  "composio",
  "plan",
  "brand",
  "composio-setup",
  "ops",
]);

const TOOL_ICONS = {
  tavily: "🔍",
  firecrawl: "🕸",
  composio: "⚡",
  supercompress: "🗜",
  plan: "📋",
  brand: "✦",
  agent: "⌨",
  ops: "🚀",
  qa: "✓",
  route: "🧠",
};

async function api(path, opts = {}) {
  const r = await fetch(`/api${path}`, {
    headers: { "Content-Type": "application/json", ...opts.headers },
    ...opts,
  });
  if (!r.ok) {
    const text = await r.text();
    try {
      const j = JSON.parse(text);
      throw new Error(j.detail || j.error || text);
    } catch (err) {
      if (err instanceof Error && err.message !== text) throw err;
      throw new Error(text || `Request failed (${r.status})`);
    }
  }
  return r.json();
}

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function showView(name) {
  $$(".sf-nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.view === name));
  $("#view-factory").classList.toggle("hidden", name !== "factory");
  $("#view-portfolio").classList.toggle("hidden", name !== "portfolio");
  $("#view-keys").classList.toggle("hidden", name !== "keys");
  if (name === "keys") loadSecrets();
  if (name === "portfolio") loadPortfolio();
}

function switchMissionPane(name) {
  $$(".sf-mtab").forEach((t) => t.classList.toggle("active", t.dataset.pane === name));
  $$(".sf-mpane").forEach((p) => p.classList.add("hidden"));
  $(`#pane-${name}`)?.classList.remove("hidden");
}

function showMissionPanes() {
  $("#mission-panes")?.classList.remove("hidden");
}

function showToast(msg) {
  const root = $("#toast-root");
  if (!root) return;
  const el = document.createElement("div");
  el.className = "sf-toast";
  el.textContent = msg;
  root.appendChild(el);
  setTimeout(() => el.remove(), 3600);
}

let runProgressPct = 0;

function setRunProgress(pct) {
  runProgressPct = Math.min(100, Math.max(0, pct));
  const bar = $("#run-progress");
  const fill = $("#run-progress-fill");
  if (!bar || !fill) return;
  bar.classList.toggle("hidden", runProgressPct <= 0);
  fill.style.width = `${runProgressPct}%`;
  bar.setAttribute("aria-valuenow", String(Math.round(runProgressPct)));
}

function renderPillarDots(pillars) {
  const el = $("#pillar-dots");
  if (!el || !pillars) return;
  const keys = ["composio", "tavily", "nebius", "agent"];
  el.innerHTML = keys
    .map((k) => `<span class="sf-pillar-dot ${pillars[k] ? "on" : ""}" title="${k}"></span>`)
    .join("");
}

function renderKeysPillars(pillars) {
  const el = $("#keys-pillar-bar");
  if (!el || !pillars) return;
  const labels = { composio: "Composio", tavily: "Tavily", nebius: "Nebius", agent: "Agent" };
  el.innerHTML = Object.entries(labels)
    .map(
      ([k, label]) =>
        `<span class="sf-pillar-pill ${pillars[k] ? "ready" : ""}"><span class="dot"></span>${label}</span>`
    )
    .join("");
}

async function loadPortfolio() {
  try {
    const rows = await api("/portfolio");
    const el = $("#portfolio-grid");
    el.innerHTML = rows.length
      ? rows
          .map(
            (r) => `
        <article class="sf-portfolio-card" data-open="${esc(r.id)}">
          <h3>${esc(r.name)}</h3>
          <div class="sf-portfolio-meta">
            <span class="sf-project-status ${statusClass(r.status)}">${esc(r.status)}</span>
            <span>${r.turns != null ? `${r.turns} turns` : "no runs"}</span>
            <span>${esc(r.agent || "")}</span>
          </div>
          <div class="sf-portfolio-links">
            ${r.github_url ? `<a href="${esc(r.github_url)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">GitHub</a>` : ""}
            ${r.linear_url ? `<a href="${esc(r.linear_url)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">Linear</a>` : ""}
          </div>
        </article>`
          )
          .join("")
      : "<p class='sf-dim'>No projects yet — create one on the Loop tab.</p>";
    el.querySelectorAll(".sf-portfolio-card[data-open]").forEach((card) => {
      card.addEventListener("click", () => {
        showView("factory");
        selectProject(card.dataset.open);
      });
    });
    const q = await api("/queue");
    const qs = $("#queue-status");
    if (qs) {
      qs.innerHTML = `<strong>Scheduler</strong>${q.enabled ? `On · every ${q.interval_hours}h` : "Off"}<br>${q.queue?.length || 0} project(s) queued`;
    }
  } catch (e) {
    const el = $("#portfolio-grid");
    if (el) el.innerHTML = `<p class="sf-dim">${esc(e.message)}</p>`;
  }
}

function phaseIcon(phaseId) {
  if (phaseId.startsWith("compress")) return "🗜";
  if (phaseId.startsWith("route")) return "🧠";
  if (phaseId.startsWith("agent")) return "⌨";
  if (phaseId.startsWith("qa")) return "✓";
  if (phaseId.startsWith("research-refresh")) return "🔍";
  return TOOL_ICONS[phaseId] || "•";
}

function timelineForPhase(phaseId, stage) {
  if (stage === "setup" || SETUP_PHASES.has(phaseId)) return $("#setup-timeline");
  return $("#loop-timeline");
}

function ensureStep(phaseId, tool, label, stage) {
  if ($(`#step-${phaseId}`)) return;
  const icon = phaseIcon(phaseId);
  const host = timelineForPhase(phaseId, stage);
  host.insertAdjacentHTML(
    "beforeend",
    `<div class="sf-step pending" data-phase="${phaseId}" id="step-${phaseId}">
      <div class="sf-step-icon">${icon}</div>
      <div class="sf-step-body">
        <div class="sf-step-tool">${esc(tool)}</div>
        <div class="sf-step-detail">${esc(label)}</div>
      </div>
    </div>`
  );
}

function buildTimeline() {
  const setupEl = $("#setup-timeline");
  const loopEl = $("#loop-timeline");
  setupEl.innerHTML = "";
  loopEl.innerHTML = "";
  pipeline
    .filter((p) => SETUP_PHASES.has(p.id))
    .forEach((p) => {
      setupEl.insertAdjacentHTML(
        "beforeend",
        `<div class="sf-step pending" data-phase="${p.id}" id="step-${p.id}">
      <div class="sf-step-icon">${TOOL_ICONS[p.id] || "•"}</div>
      <div class="sf-step-body">
        <div class="sf-step-tool">${esc(p.tool)}</div>
        <div class="sf-step-detail">${esc(p.label)}</div>
      </div>
    </div>`
      );
    });
  ensureStep("brand", "Nebius", "Product name & repo slug", "setup");
  ensureStep("composio-setup", "Composio", "Linear · GitHub · kickoff email", "setup");
  $("#loop-section").classList.add("hidden");
  $("#setup-section").classList.remove("sf-setup-collapsed");
  setupCollapsed = false;
  updateTurnBadge(0);
}

function updateTurnBadge(turn) {
  currentTurn = turn;
  const badge = $("#turn-badge");
  const loopLabel = $("#loop-turn-label");
  if (!turn) {
    badge.classList.add("hidden");
    badge.textContent = "";
    if (loopLabel) loopLabel.textContent = "";
    return;
  }
  badge.classList.remove("hidden");
  badge.textContent = `Turn ${turn}`;
  if (loopLabel) loopLabel.textContent = `turn ${turn}`;
}

function collapseSetup() {
  if (setupCollapsed) return;
  setupCollapsed = true;
  $("#setup-section").classList.add("sf-setup-collapsed");
}

function revealLoop() {
  $("#loop-section").classList.remove("hidden");
}

function setStep(phaseId, status, detail) {
  const step = $(`#step-${phaseId}`);
  if (!step) return;
  step.className = `sf-step ${status}`;
  if (detail) step.querySelector(".sf-step-detail").textContent = detail;
}

function showMissionStrip(on = true) {
  $("#mission-strip").classList.toggle("hidden", !on);
}

function setMissionChip(id, text, on = false) {
  const el = $(id);
  if (!el) return;
  el.textContent = text;
  el.classList.toggle("is-on", on);
}

function resetMissionStrip() {
  showMissionStrip(false);
  setMissionChip("#mission-research", "Research once", false);
  setMissionChip("#mission-skills", "Skills", false);
  setMissionChip("#mission-route", "Routing…", false);
}

async function loadSuggestions() {
  const btn = $("#suggest-btn");
  const seed = $("#project-idea").value.trim();
  btn.disabled = true;
  btn.textContent = "Searching…";
  try {
    const data = await api("/suggest", { method: "POST", body: JSON.stringify({ seed, count: 3 }) });
    const suggestions = data.suggestions || [];
    const list = $("#suggest-list");
    list.innerHTML = suggestions
      .map((s) => {
        const pct = Math.round((s.score || 0) * 100);
        return `
      <button type="button" class="sf-suggest-card">
        <div class="sf-suggest-score-ring" style="--pct: ${pct}"><span>${pct}</span></div>
        <div class="sf-suggest-title">${esc(s.title)}</div>
        <div class="sf-suggest-idea">${esc(s.idea)}</div>
        ${s.pitch ? `<div class="sf-suggest-pitch">${esc(s.pitch)}</div>` : ""}
      </button>`;
      })
      .join("");
    list.querySelectorAll(".sf-suggest-card").forEach((card, i) => {
      const s = suggestions[i];
      card.addEventListener("click", () => {
        $("#project-idea").value = s.idea || "";
        const name = $("#project-name");
        if (!name.value.trim() || name.value === "New project") {
          name.value = s.title || name.value;
        }
        $("#suggest-panel").classList.add("hidden");
        showToast(`Selected: ${s.title}`);
      });
    });
    $("#suggest-panel").classList.remove("hidden");
    if (data.synthesis) {
      appendPlay({ message: `Autosuggest: ${data.synthesis.slice(0, 120)}…`, kind: "info" });
    }
  } catch (e) {
    appendPlay({ message: e?.message || "Suggest failed", kind: "error" });
  } finally {
    btn.disabled = false;
    btn.textContent = "Suggest ideas";
  }
}

function resetTimeline() {
  buildTimeline();
  currentTurn = 0;
  setupCollapsed = false;
  setRunProgress(0);
  resetMissionStrip();
  $("#suggest-panel")?.classList.add("hidden");
  $("#mission-panes")?.classList.add("hidden");
  $("#nebius-panel").classList.add("hidden");
  $("#playbook-panel").classList.add("hidden");
  $("#play-by-play").innerHTML = "";
  $("#tracking-panel").classList.add("hidden");
  $("#link-linear").classList.add("hidden");
  $("#link-github").classList.add("hidden");
  $("#agent-log").textContent = "";
  setAgentLive(false);
  $("#follow-up-list").innerHTML = "";
  $("#stats-row").classList.add("hidden");
  $("#live-status").textContent = "Idle";
  $("#live-status").classList.remove("running");
}

function appendFollowUp(turn, prompt, kind) {
  $("#nebius-panel").classList.remove("hidden");
  const label = kind === "plan" ? "Initial plan" : `Follow-up turn ${turn}`;
  $("#follow-up-list").insertAdjacentHTML(
    "beforeend",
    `<li><span class="turn-tag">${esc(label)}</span>${esc(prompt)}</li>`
  );
}

function setAgentLive(on) {
  $("#agent-panel").classList.toggle("is-live", on);
  $("#agent-live-dot").classList.toggle("hidden", !on);
}

function showAgentPanel(message = "") {
  showMissionPanes();
  if (message && !$("#agent-log").textContent.trim()) {
    $("#agent-log").textContent = message + "\n";
  }
}

function appendAgentLine(line) {
  showAgentPanel();
  const pre = $("#agent-log");
  pre.textContent += line + "\n";
  pre.scrollTop = pre.scrollHeight;
}

function syncAgentLog(log, running = false) {
  if (!log) return;
  showAgentPanel();
  $("#agent-log").textContent = log;
  $("#agent-log").scrollTop = $("#agent-log").scrollHeight;
  setAgentLive(running);
}

function setLiveStatus(text, running = false) {
  const el = $("#live-status");
  el.textContent = text;
  el.classList.toggle("running", running);
}

function showMemory(mem) {
  if (!mem) return;
  $("#stats-row").classList.remove("hidden");
  $("#stat-in").textContent = mem.original_tokens ?? "—";
  $("#stat-kept").textContent = mem.kept_tokens ?? "—";
  $("#stat-saved").textContent = `${Math.round(mem.kv_savings_pct ?? 0)}%`;
}

function appendPlay(entry) {
  $("#playbook-panel").classList.remove("hidden");
  const time = entry.ts ? new Date(entry.ts).toLocaleTimeString() : new Date().toLocaleTimeString();
  const kind = entry.kind || "info";
  const href = entry.linear_url || entry.url || "";
  const link = href
    ? `<a href="${esc(href)}" target="_blank" rel="noopener">${kind === "linear" ? "Open Linear →" : kind === "github" ? "Open GitHub →" : "Open →"}</a>`
    : "";
  $("#play-by-play").insertAdjacentHTML(
    "beforeend",
    `<li class="sf-play-item sf-play-${esc(kind)}">
      <span class="sf-play-time">${esc(time)}</span>
      <span class="sf-play-msg">${esc(entry.message)}</span>
      ${link}
    </li>`
  );
  $("#play-by-play").lastElementChild?.scrollIntoView({ block: "nearest" });
  if (entry.linear_url || entry.github_url) {
    showTracking({
      linear_url: entry.linear_url,
      github_url: entry.github_url,
      linear_project: entry.linear_project,
      detail: entry.message,
    });
  }
}

function showTracking(data) {
  $("#tracking-panel").classList.remove("hidden");
  const lin = $("#link-linear");
  const gh = $("#link-github");
  if (data.linear_url) {
    lin.href = data.linear_url;
    lin.classList.remove("hidden");
    lin.textContent = data.linear_project ? `Open Linear · ${data.linear_project} →` : "Open Linear project →";
  }
  if (data.github_url) {
    gh.href = data.github_url;
    gh.classList.remove("hidden");
    gh.textContent = "GitHub repo";
  }
  if (data.detail) $("#tracking-detail").textContent = data.detail;
}

function handleEvent(data) {
  if (data.type === "snapshot") {
    applyRun(data.run);
    return;
  }
  if (data.type === "started") {
    resetTimeline();
    setRunProgress(8);
    showMissionStrip(true);
    setMissionChip("#mission-research", "Research once at kickoff", false);
    const orch = data.orchestration === "smart_router" ? " · smart routing" : "";
    const mode = data.completion_mode === "linear" ? " · until done" : "";
    setLiveStatus(`Running${mode}${orch}…`, true);
    showAgentPanel("Setup runs once — then Nebius routes each build turn");
    $("#run-factory-btn").disabled = true;
    $("#run-factory-btn").classList.add("running");
    return;
  }
  if (data.type === "skills_loaded") {
    showMissionStrip(true);
    const n = data.lesson_count || 0;
    setMissionChip("#mission-skills", n ? `Skills · ${n} lessons` : "Skills loaded", true);
    return;
  }
  if (data.type === "setup_complete") {
    collapseSetup();
    revealLoop();
    setRunProgress(28);
    setMissionChip("#mission-research", "Research done ✓", true);
    appendPlay({ message: "Setup complete — build loop started", kind: "info" });
    return;
  }
  if (data.type === "turn_started") {
    updateTurnBadge(data.turn);
    revealLoop();
    setRunProgress(28 + Math.min(60, data.turn * 6));
    return;
  }
  if (data.type === "qa_output") {
    showMissionPanes();
    const pre = $("#terminal-log");
    if (pre) {
      pre.textContent = data.output || "(no test output)";
      pre.scrollTop = pre.scrollHeight;
    }
    const shots = $("#browser-shots");
    if (shots && data.screenshots?.length) {
      shots.innerHTML = data.screenshots
        .map((p) => `<img src="/api/projects/${activeProjectId}/artifact?path=${encodeURIComponent(p)}" alt="screenshot" />`)
        .join("");
    }
    return;
  }
  if (data.type === "git_diff") {
    showMissionPanes();
    const pre = $("#diff-log");
    if (pre && data.diff) {
      pre.textContent = data.diff;
      pre.scrollTop = pre.scrollHeight;
    }
    return;
  }
  if (data.type === "turn_plan") {
    const skips = [];
    if (!data.run_agent) skips.push("agent");
    if (!data.run_qa) skips.push("QA");
    const hint = data.refresh_research ? " · research refresh next turn" : "";
    setMissionChip("#mission-route", data.reason || "Continue build", true);
    appendPlay({
      message: `Turn ${data.turn} route: ${data.reason || "continue"}${hint}${skips.length ? ` (skip: ${skips.join(", ")})` : ""}`,
      kind: "route",
    });
    return;
  }
  if (data.type === "phase") {
    ensureStep(data.phase, data.tool || data.phase, data.detail || "", data.stage);
    if (data.stage === "loop" || !SETUP_PHASES.has(data.phase)) revealLoop();
    if (data.phase === "composio-setup" && data.status === "done") collapseSetup();
    if (data.status === "running") {
      $$(`.sf-step.running`).forEach((s) => {
        if (s.id !== `step-${data.phase}`) {
          s.classList.remove("running");
          s.classList.add("done");
        }
      });
      setStep(data.phase, "running", data.detail);
      setLiveStatus(`${data.tool || data.phase}…`, true);
      if (data.phase.startsWith("agent")) {
        showAgentPanel();
        setAgentLive(true);
        $("#agent-tool").textContent = data.tool || "agent";
      } else if (data.phase.startsWith("nebius-review")) {
        setAgentLive(false);
      }
    }
    if (data.status === "done") {
      setStep(data.phase, "done", data.detail);
      if (data.memory) showMemory(data.memory);
      if (data.phase === "composio-setup") setRunProgress(25);
    }
    return;
  }
  if (data.type === "follow_up") {
    appendFollowUp(data.turn, data.prompt, data.kind || "follow_up");
    if (data.done) setLiveStatus("Nebius: build complete", true);
    return;
  }
  if (data.type === "agent_turn") {
    appendAgentLine(`\n─── Turn ${data.turn} · ${data.agent} ───`);
    return;
  }
  if (data.type === "agent_line") {
    appendAgentLine(data.line);
    setAgentLive(true);
    setLiveStatus("Coding agent running…", true);
    return;
  }
  if (data.type === "play_by_play") {
    appendPlay(data);
    return;
  }
  if (data.type === "tracking") {
    showTracking(data);
    return;
  }
  if (data.type === "complete") {
    stopAgentPoll();
    setAgentLive(false);
    setRunProgress(data.status === "completed" ? 100 : runProgressPct);
    setLiveStatus(data.status === "completed" ? "Complete ✓" : "Finished with errors", false);
    showToast(data.status === "completed" ? "Build complete" : "Run finished with errors");
    $("#run-factory-btn").disabled = false;
    $("#run-factory-btn").classList.remove("running");
    if (data.result?.memory) showMemory(data.result.memory);
    loadProjects();
    if (activeProjectId) loadFiles(activeProjectId);
    return;
  }
  if (data.type === "error") {
    stopAgentPoll();
    setAgentLive(false);
    setLiveStatus(`Error: ${data.message}`, false);
    $("#run-factory-btn").disabled = false;
    $("#run-factory-btn").classList.remove("running");
  }
}

function applyRun(run) {
  if (!run) return;
  buildTimeline();
  let maxTurn = 0;
  (run.phases || []).forEach((ph) => {
    ensureStep(ph.phase, ph.tool || ph.phase, ph.detail || "", ph.stage);
    if (ph.status === "done") setStep(ph.phase, "done", ph.detail);
    else if (ph.status === "running") setStep(ph.phase, "running", ph.detail);
    if (ph.stage === "loop" || !SETUP_PHASES.has(ph.phase)) revealLoop();
    const m = String(ph.phase).match(/^(?:agent|route|qa|compress)-(\d+)/);
    if (m) maxTurn = Math.max(maxTurn, parseInt(m[1], 10));
  });
  if (maxTurn) updateTurnBadge(maxTurn);
  if ((run.phases || []).some((p) => p.phase === "composio-setup" && p.status === "done")) collapseSetup();
  if (run.agent_log) {
    syncAgentLog(run.agent_log, run.status === "running");
  }
  const memPhase = (run.phases || []).find((p) => p.memory)?.memory || run.result?.memory;
  if (memPhase) showMemory(memPhase);
  const tr = run.result?.tracking;
  if (tr?.linear_project_url || tr?.github_url) {
    showTracking({
      linear_url: tr.linear_project_url,
      github_url: tr.github_url,
      linear_project: tr.linear_project_name,
    });
  }
  if (run.status === "running") {
    setLiveStatus("Running…", true);
    $("#run-factory-btn").disabled = true;
    $("#run-factory-btn").classList.add("running");
  }
}

function stopAgentPoll() {
  if (agentPollTimer) {
    clearInterval(agentPollTimer);
    agentPollTimer = null;
  }
  activeRunId = null;
}

function startAgentPoll(rid) {
  stopAgentPoll();
  activeRunId = rid;
  agentPollTimer = setInterval(async () => {
    if (!activeRunId) return;
    try {
      const run = await api(`/runs/${activeRunId}`);
      if (run.agent_log) syncAgentLog(run.agent_log, run.status === "running");
      if (run.status !== "running") stopAgentPoll();
    } catch (_) {}
  }, 1500);
}

function connectStream(rid) {
  if (eventSource) eventSource.close();
  startAgentPoll(rid);
  eventSource = new EventSource(`/api/runs/${rid}/stream`);
  eventSource.onmessage = (e) => {
    try {
      handleEvent(JSON.parse(e.data));
    } catch (_) {}
  };
  eventSource.onerror = () => {
    eventSource?.close();
    eventSource = null;
  };
}

async function loadHealth() {
  try {
    const h = await api("/health");
    if ((h.api_version || 0) < 8) {
      $("#health-badge").textContent = "Restart circular serve";
      $("#health-badge").title = "Server outdated — restart for mission control, PR ship, portfolio";
    }
    pipeline = h.pipeline || [];
    buildTimeline();
    const pillars = h.pillars || h.keys_configured || {};
    renderPillarDots(pillars);
    const n = ["composio", "tavily", "nebius", "agent"].filter((k) => pillars[k]).length;
    const demo = h.demo ? "Demo mode" : `${n}/4 ready`;
    $("#health-badge").textContent = demo;
    updateAgentSelect(h.agents || []);
  } catch {
    $("#health-badge").textContent = "Offline";
  }
}

function updateAgentSelect(agents) {
  const sel = $("#project-agent");
  if (!sel || !agents.length) return;
  const current = sel.value;
  sel.innerHTML = agents
    .map((a) => {
      const tag = a.available ? "" : " (not installed)";
      return `<option value="${a.id}" ${a.available ? "" : "disabled"}>${esc(a.label)}${tag}</option>`;
    })
    .join("");
  if (current) sel.value = current;
}

function statusClass(status) {
  const s = String(status || "draft").toLowerCase();
  if (s === "built") return "sf-status-built";
  if (s === "researching") return "sf-status-researching";
  if (s === "error") return "sf-status-error";
  return "sf-status-draft";
}

async function loadProjects() {
  const projects = await api("/projects");
  const ul = $("#project-list");
  ul.innerHTML = projects.length
    ? projects
        .map((p) => {
          const active = p.id === activeProjectId ? " active" : "";
          return `<li class="sf-project-item${active}">
        <button type="button" class="sf-project-card" data-id="${p.id}">
          <span class="sf-project-card-top">
            <span class="sf-project-status ${statusClass(p.status)}">${esc(p.status || "draft")}</span>
            <span class="sf-project-agent">${esc(p.agent || "codex")}</span>
          </span>
          <span class="sf-project-name">${esc(p.name || "Untitled")}</span>
        </button>
        <button type="button" class="sf-project-delete" data-delete="${p.id}" aria-label="Delete project" title="Delete">×</button>
      </li>`;
        })
        .join("")
    : '<li class="sf-project-empty">No projects yet</li>';
  ul.querySelectorAll(".sf-project-card[data-id]").forEach((btn) => {
    btn.addEventListener("click", () => selectProject(btn.dataset.id));
  });
  ul.querySelectorAll(".sf-project-delete[data-delete]").forEach((btn) => {
    btn.addEventListener("click", (e) => deleteProject(btn.dataset.delete, e));
  });
}

async function selectProject(id) {
  activeProjectId = id;
  $("#empty-state").classList.add("hidden");
  $("#project-panel").classList.remove("hidden");
  await loadProjects();
  const p = await api(`/projects/${id}`);
  $("#project-name").value = p.name || "";
  $("#project-idea").value = p.idea || "";
  $("#project-agent").value = p.agent || "codex";
  if ($("#project-template")) $("#project-template").value = p.template_id || "greenfield";
  resetTimeline();
  if (p.runs?.[0]) {
    applyRun(p.runs[0]);
    if (p.runs[0].status === "running") connectStream(p.runs[0].id);
  }
  await loadFiles(id);
}

async function loadFiles(id) {
  try {
    const files = await api(`/projects/${id}/files`);
    const sec = $("#files-section");
    if (files.length) {
      sec.classList.remove("hidden");
      $("#file-list").innerHTML = files.map((f) => `<li>${esc(f)}</li>`).join("");
    } else {
      sec.classList.add("hidden");
    }
  } catch {
    $("#files-section").classList.add("hidden");
  }
}

async function createProject() {
  const tpl = $("#project-template")?.value || "greenfield";
  const p = await api("/projects", {
    method: "POST",
    body: JSON.stringify({ name: "New project", agent: "codex", template_id: tpl }),
  });
  await loadProjects();
  selectProject(p.id);
}

async function deleteProject(id, e) {
  e?.stopPropagation();
  e?.preventDefault();
  if (
    !confirm(
      "Delete this project and all its runs?\n\nBuilt files in ~/.circular/projects will also be removed."
    )
  ) {
    return;
  }
  try {
    await api(`/projects/${id}/delete`, { method: "POST" });
  } catch (err) {
    appendPlay({ message: err?.message || "Failed to delete project", kind: "error" });
    return;
  }
  if (activeProjectId === id) {
    activeProjectId = null;
    eventSource?.close();
    eventSource = null;
    $("#project-panel").classList.add("hidden");
    $("#empty-state").classList.remove("hidden");
  }
  await loadProjects();
}

async function runFactory() {
  if (!activeProjectId) return;
  await api(`/projects/${activeProjectId}`, {
    method: "PATCH",
    body: JSON.stringify({
      name: $("#project-name").value,
      idea: $("#project-idea").value,
      agent: $("#project-agent").value,
      template_id: $("#project-template")?.value || "greenfield",
    }),
  });
  resetTimeline();
  setLiveStatus("Starting…", true);
  $("#run-factory-btn").disabled = true;
  $("#run-factory-btn").classList.add("running");
  try {
    const { run_id } = await api(`/projects/${activeProjectId}/run`, {
      method: "POST",
      body: JSON.stringify({ seed: $("#project-idea").value }),
    });
    connectStream(run_id);
  } catch (e) {
    const msg = e?.message || "Failed to start";
    setLiveStatus(msg, false);
    appendPlay({ message: msg, kind: "error" });
    $("#run-factory-btn").disabled = false;
    $("#run-factory-btn").classList.remove("running");
  }
}

async function loadSecrets() {
  const s = await api("/secrets");
  const form = $("#secrets-form");
  for (const [k, v] of Object.entries(s)) {
    const el = form.elements.namedItem(k);
    if (el && v !== undefined && v !== null && v !== "") {
      if (el.type === "select-one" && typeof v === "boolean") el.value = v ? "true" : "false";
      else el.value = v;
    }
  }
  try {
    const h = await api("/health");
    renderKeysPillars(h.pillars || {});
  } catch (_) {}
}

async function saveSecrets(e) {
  e.preventDefault();
  const fd = new FormData(e.target);
  const body = {};
  for (const [k, v] of fd.entries()) {
    if (v !== "" && !String(v).includes("••••")) body[k] = v;
  }
  if (body.memory_budget) body.memory_budget = parseFloat(body.memory_budget);
  if (body.max_turn_budget) body.max_turn_budget = parseInt(body.max_turn_budget, 10);
  if (body.schedule_interval_hours) body.schedule_interval_hours = parseInt(body.schedule_interval_hours, 10);
  if (body.schedule_enabled !== undefined) body.schedule_enabled = body.schedule_enabled === "true";
  await api("/secrets", { method: "PUT", body: JSON.stringify(body) });
  $("#secrets-status").textContent = "Saved ✓";
  loadHealth();
  setTimeout(() => ($("#secrets-status").textContent = ""), 3000);
}

$$(".sf-nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => showView(btn.dataset.view));
});

$("#new-project-btn")?.addEventListener("click", createProject);
$("#empty-new-btn")?.addEventListener("click", createProject);
$("#delete-project-btn")?.addEventListener("click", () => activeProjectId && deleteProject(activeProjectId));
$("#run-factory-btn")?.addEventListener("click", runFactory);
$("#suggest-btn")?.addEventListener("click", loadSuggestions);
$("#queue-btn")?.addEventListener("click", async () => {
  if (!activeProjectId) return;
  await api(`/projects/${activeProjectId}`, {
    method: "PATCH",
    body: JSON.stringify({
      name: $("#project-name").value,
      idea: $("#project-idea").value,
      agent: $("#project-agent").value,
      template_id: $("#project-template")?.value || "greenfield",
    }),
  });
  await api(`/projects/${activeProjectId}/queue`, {
    method: "POST",
    body: JSON.stringify({ seed: $("#project-idea").value }),
  });
  showToast("Queued for overnight build");
  appendPlay({ message: "Added to overnight queue", kind: "info" });
});
$$(".sf-mtab").forEach((btn) => {
  btn.addEventListener("click", () => switchMissionPane(btn.dataset.pane));
});
$("#secrets-form")?.addEventListener("submit", saveSecrets);

loadHealth().then(loadProjects);
