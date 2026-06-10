const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];

let step = 0;
const total = 4;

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
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

async function loadAgents() {
  try {
    const h = await api("/health");
    const sel = $("#ob-default-agent");
    if (!sel || !h.agents?.length) return;
    const current = sel.value;
    sel.innerHTML = h.agents
      .map((a) => `<option value="${a.id}" ${a.available ? "" : "disabled"}>${a.label}${a.available ? "" : " (not installed)"}</option>`)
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
      if (el && v && !String(v).includes("••••")) el.value = v;
    }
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
  const fd = new FormData(e.target);
  const body = {};
  for (const [k, v] of fd.entries()) {
    if (v !== "" && !String(v).includes("••••")) body[k] = v;
  }
  try {
    if (Object.keys(body).length) await api("/secrets", { method: "PUT", body: JSON.stringify(body) });
    if (status) status.textContent = "Saved ✓";
    showStep(step + 1);
  } catch (err) {
    if (status) status.textContent = err.message || "Could not save";
  }
});

$("#ob-finish")?.addEventListener("click", () => {
  localStorage.setItem("loopy-onboarded", "1");
});

if (localStorage.getItem("loopy-onboarded") === "1") {
  window.location.replace("/dashboard");
} else {
  renderSteps();
  loadAgents();
  loadExistingKeys();
}
