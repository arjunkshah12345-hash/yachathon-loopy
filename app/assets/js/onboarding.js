const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];

let step = 0;
const total = 4;

const REQUIRED = ["tavily_api_key", "nebius_api_key", "composio_api_key", "composio_user_id"];

function prepareAutomaticIntegrations() {
  const form = $("#ob-keys-form");
  const owner = form?.elements.namedItem("github_owner");
  const integrationSection = owner?.closest("fieldset");
  if (integrationSection) integrationSection.hidden = true;

  const automatic = {
    github_owner: "__composio__",
    github_repo: "__composio__",
    linear_team_id: "__composio__",
    composio_firecrawl_user_id: "__composio__",
    gmail_notify_to: "me",
  };
  for (const [name, value] of Object.entries(automatic)) {
    const el = form?.elements.namedItem(name);
    if (el) el.value = value;
  }
}

function renderSteps() {
  const el = $("#ob-steps");
  if (!el) return;
  el.innerHTML = Array.from({ length: total }, (_, i) => {
    let cls = "";
    if (i === step) cls = "active";
    else if (i < step) cls = "done";
    return `<span class="${cls}" aria-hidden="true"></span>`;
  }).join("");
}

function showStep(n) {
  step = Math.max(0, Math.min(total - 1, n));
  $$(".ob-panel").forEach((p) => {
    p.classList.toggle("hidden", Number(p.dataset.step) !== step);
  });
  renderSteps();
}

async function api(path, opts = {}) {
  const r = await fetch(`/api${path}`, {
    headers: { "Content-Type": "application/json", ...opts.headers },
    ...opts,
  });
  if (!r.ok) {
    const text = await r.text();
    try {
      const j = JSON.parse(text);
      throw new Error(j.detail || text);
    } catch (err) {
      if (err instanceof Error && err.message !== text) throw err;
      throw new Error(text || `Request failed (${r.status})`);
    }
  }
  return r.json();
}

async function validateRequired(form) {
  const missing = [];
  let checkServer = false;
  for (const name of REQUIRED) {
    const el = form.elements.namedItem(name);
    const val = el?.value?.trim() || "";
    const label = el?.closest("label")?.querySelector("span")?.textContent || name;
    if (!val) missing.push(label);
    else if (val.includes("••••")) checkServer = true;
  }
  if (missing.length) return missing;
  if (checkServer) {
    const h = await api("/health");
    const ok = {
      tavily_api_key: h.pillars?.tavily,
      nebius_api_key: h.pillars?.nebius,
      composio_api_key: h.pillars?.composio,
      composio_user_id: true,
    };
    return REQUIRED.filter((k) => !ok[k]).map((k) => k.replace(/_api_key$/, "").replace("_", " "));
  }
  return [];
}

async function loadAgents() {
  try {
    const h = await api("/health");
    const sel = $("#ob-default-agent");
    if (!sel || !h.agents?.length) return;
    const current = sel.value;
    sel.innerHTML = h.agents
      .map((a) => {
        const local = a.id === "codex" || a.id === "claude";
        const tag = a.available ? (local ? " · local CLI" : "") : " (not installed)";
        return `<option value="${a.id}" ${a.available ? "" : "disabled"}>${a.label}${tag}</option>`;
      })
      .join("");
    if (current) sel.value = current;
  } catch (_) {}
}

async function loadExistingKeys() {
  try {
    const s = await api("/secrets");
    const form = $("#ob-keys-form");
    for (const [k, v] of Object.entries(s)) {
      const el = form?.elements.namedItem(k);
      if (el && v !== undefined && v !== null && v !== "" && !String(v).includes("••••")) {
        el.value = v;
      }
    }
    prepareAutomaticIntegrations();
  } catch (_) {}
}

$$(".ob-next").forEach((btn) => {
  btn.addEventListener("click", () => showStep(step + 1));
});

$$(".ob-back").forEach((btn) => {
  btn.addEventListener("click", () => showStep(step - 1));
});

$("#ob-keys-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const status = $("#ob-keys-status");
  const form = e.target;
  prepareAutomaticIntegrations();
  const missing = await validateRequired(form);
  if (missing.length) {
    if (status) status.textContent = `Required: ${missing.join(", ")}`;
    return;
  }
  const fd = new FormData(form);
  const body = {};
  for (const [k, v] of fd.entries()) {
    if (v !== "" && !String(v).includes("••••")) body[k] = v;
  }
  try {
    await api("/secrets", { method: "PUT", body: JSON.stringify(body) });
    if (status) status.textContent = "Saved ✓";
    showStep(step + 1);
  } catch (err) {
    if (status) status.textContent = err.message || "Could not save";
  }
});

$("#ob-finish")?.addEventListener("click", () => {
  localStorage.setItem("loopy-onboarded", "1");
});

prepareAutomaticIntegrations();

if (localStorage.getItem("loopy-onboarded") === "1") {
  window.location.replace("/dashboard");
} else {
  renderSteps();
  loadAgents();
  loadExistingKeys();
}
