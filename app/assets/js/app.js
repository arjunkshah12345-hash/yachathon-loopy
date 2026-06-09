/** Software Factory — local management UI */

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];

let activeProjectId = null;
let pollTimer = null;
let activeRunId = null;

async function api(path, opts = {}) {
  const r = await fetch(`/api${path}`, {
    headers: { "Content-Type": "application/json", ...opts.headers },
    ...opts,
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

async function loadHealth() {
  try {
    const h = await api("/health");
    const badge = $("#health-badge");
    if (badge) {
      const keys = Object.values(h.keys_configured || {}).filter(Boolean).length;
      badge.textContent = h.demo ? "Demo mode" : `${keys}/6 keys · local`;
    }
  } catch {
    $("#health-badge").textContent = "Offline";
  }
}

async function loadProjects() {
  const projects = await api("/projects");
  const ul = $("#project-list");
  ul.innerHTML = projects.length
    ? projects.map((p) => `
      <li><button type="button" data-id="${p.id}" class="${p.id === activeProjectId ? "active" : ""}">
        ${esc(p.name || "Untitled")}<span class="status">${p.status} · ${p.agent}</span>
      </button></li>`).join("")
    : "<li class='dim'>No projects yet</li>";
  ul.querySelectorAll("button[data-id]").forEach((btn) => {
    btn.addEventListener("click", () => selectProject(btn.dataset.id));
  });
}

async function selectProject(id) {
  activeProjectId = id;
  $("#empty-state").classList.add("hidden");
  $("#project-detail").classList.remove("hidden");
  await loadProjects();
  const p = await api(`/projects/${id}`);
  $("#project-name").value = p.name || "";
  $("#project-idea").value = p.idea || "";
  $("#project-agent").value = p.agent || "codex";
  if (p.runs?.[0]) renderRun(p.runs[0]);
  await loadFiles(id);
}

async function loadFiles(id) {
  try {
    const files = await api(`/projects/${id}/files`);
    $("#file-list").innerHTML = files.length
      ? files.map((f) => `<li>${esc(f)}</li>`).join("")
      : "<li class='dim'>No files yet — run the factory</li>";
  } catch {
    $("#file-list").innerHTML = "";
  }
}

function renderRun(run) {
  const phases = run.phases || [];
  $("#phase-list").innerHTML = phases.map((ph) =>
    `<li><code>${esc(ph.phase)}</code> ${esc(ph.detail)}</li>`
  ).join("") || "<li class='dim'>Run the factory to see phases</li>";

  const mem = phases.find((p) => p.memory)?.memory || run.result?.memory;
  if (mem) {
    $("#memory-stats").innerHTML = `
      <div class="stat"><span class="stat-n">${mem.original_tokens}</span><span class="stat-l">tokens in</span></div>
      <div class="stat"><span class="stat-n">${mem.kept_tokens}</span><span class="stat-l">kept</span></div>
      <div class="stat accent"><span class="stat-n">${Math.round(mem.kv_savings_pct)}%</span><span class="stat-l">KV saved</span></div>`;
  }
}

async function pollRun(rid) {
  clearInterval(pollTimer);
  pollTimer = setInterval(async () => {
    try {
      const run = await api(`/runs/${rid}`);
      renderRun(run);
      if (run.status === "completed" || run.status === "failed") {
        clearInterval(pollTimer);
        await loadProjects();
        if (activeProjectId) await loadFiles(activeProjectId);
      }
    } catch (_) {}
  }, 1500);
}

async function createProject() {
  const p = await api("/projects", { method: "POST", body: JSON.stringify({ name: "New project", agent: "codex" }) });
  await loadProjects();
  selectProject(p.id);
}

async function runFactory() {
  if (!activeProjectId) return;
  await api(`/projects/${activeProjectId}`, {
    method: "PATCH",
    body: JSON.stringify({
      name: $("#project-name").value,
      idea: $("#project-idea").value,
      agent: $("#project-agent").value,
    }),
  });
  const btn = $("#run-factory-btn");
  btn.disabled = true;
  btn.textContent = "Running…";
  try {
    const { run_id } = await api(`/projects/${activeProjectId}/run`, {
      method: "POST",
      body: JSON.stringify({ seed: $("#project-idea").value }),
    });
    activeRunId = run_id;
    pollRun(run_id);
  } finally {
    btn.disabled = false;
    btn.textContent = "Run factory";
  }
}

async function loadSecrets() {
  const s = await api("/secrets");
  const form = $("#secrets-form");
  for (const [k, v] of Object.entries(s)) {
    const el = form.elements.namedItem(k);
    if (el && v) el.value = v;
  }
}

async function saveSecrets(e) {
  e.preventDefault();
  const fd = new FormData(e.target);
  const body = {};
  for (const [k, v] of fd.entries()) {
    if (v !== "" && !String(v).includes("••••")) body[k] = v;
  }
  if (body.memory_budget) body.memory_budget = parseFloat(body.memory_budget);
  await api("/secrets", { method: "PUT", body: JSON.stringify(body) });
  $("#secrets-status").textContent = "Saved locally.";
  loadHealth();
}

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

$$(".nav-tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    $$(".nav-tab").forEach((t) => t.classList.remove("active"));
    tab.classList.add("active");
    $$(".factory-tab").forEach((p) => p.classList.add("hidden"));
    $(`#tab-${tab.dataset.tab}`).classList.remove("hidden");
    if (tab.dataset.tab === "settings") loadSecrets();
  });
});

$("#new-project-btn")?.addEventListener("click", createProject);
$("#run-factory-btn")?.addEventListener("click", runFactory);
$("#secrets-form")?.addEventListener("submit", saveSecrets);

loadHealth();
loadProjects();
