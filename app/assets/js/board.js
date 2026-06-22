/* Loopy Board — live ticket board over /api/work/*. Vanilla JS, no build step. */
(() => {
  const API = "/api/work";
  const COLUMNS = [
    ["backlog", "Backlog", "#9ca3af"],
    ["todo", "Todo", "#4389a4"],
    ["in_progress", "In progress", "#e8a23d"],
    ["in_review", "In review", "#a06cd5"],
    ["blocked", "Blocked", "#d6485f"],
    ["done", "Done", "#2bbf6a"],
  ];
  const KINDS = ["code", "migration", "test", "review", "debug", "docs", "security", "performance"];

  const state = {
    view: "board",
    tickets: [],
    agents: [],
    repos: [],
    project: localStorage.getItem("loopy.board.project") || "",
    enabled: true,
    drawerId: null,
    sse: false,
  };
  let refreshTimer = null;

  // ── helpers ────────────────────────────────────────────
  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmtTime = (iso) => (iso || "").replace("T", " ").slice(0, 19);

  async function api(path, opts) {
    const res = await fetch(API + path, {
      headers: { "Content-Type": "application/json" },
      ...opts,
    });
    if (!res.ok) {
      let msg = res.status + "";
      try { msg = (await res.json()).detail || msg; } catch (_) {}
      throw new Error(msg);
    }
    return res.status === 204 ? null : res.json();
  }

  function toast(msg, err) {
    const t = document.createElement("div");
    t.className = "bd-toast" + (err ? " err" : "");
    t.textContent = msg;
    $("#toast-root").appendChild(t);
    setTimeout(() => t.remove(), 2800);
  }

  function setLive(ok) {
    $("#live-dot").classList.toggle("stale", !ok);
    $("#live-label").textContent = ok ? (state.sse ? "live" : "polling") : "offline";
  }

  // ── SSE live stream (with debounced refresh) ───────────
  let debounceTimer = null;
  function scheduleRefresh(delay) {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(refresh, delay || 200);
  }

  function connectStream() {
    let es;
    try { es = new EventSource(API + "/stream"); } catch (_) { return startPolling(800); }
    es.onopen = () => { state.sse = true; setLive(true); stopPolling(); };
    es.onmessage = (e) => {
      let data = {};
      try { data = JSON.parse(e.data); } catch (_) {}
      if (data.type === "ping" || data.type === "hello") { setLive(true); return; }
      if (data.type === "work.update") scheduleRefresh(150);
    };
    es.onerror = () => {
      state.sse = false; setLive(false);
      // EventSource auto-reconnects; meanwhile poll faster so the board stays fresh.
      stopPolling(); startPolling(3000);
    };
  }

  function startPolling(ms) { if (!refreshTimer) refreshTimer = setInterval(refresh, ms || 3000); }
  function stopPolling() { if (refreshTimer) { clearInterval(refreshTimer); refreshTimer = null; } }

  // ── board render ───────────────────────────────────────
  function renderStats() {
    const tickets = visibleTickets();
    const by = {};
    tickets.forEach((t) => (by[t.status] = (by[t.status] || 0) + 1));
    const cells = [
      ["Tickets", tickets.length],
      ["Agents", state.agents.length],
      ...COLUMNS.map(([k, label]) => [label, by[k] || 0]),
    ];
    $("#stats").innerHTML = cells
      .map(([l, n]) => `<div class="bd-stat"><div class="bd-stat-n">${n}</div><div class="bd-stat-l">${esc(l)}</div></div>`)
      .join("");
    const summary = $("#board-summary");
    if (summary) {
      const scope = state.project ? `${esc(state.project)}` : `${state.repos.length} project${state.repos.length === 1 ? "" : "s"}`;
      summary.textContent = `${tickets.length} ticket${tickets.length === 1 ? "" : "s"} · ${scope}`;
    }
  }

  function agentName(id) {
    const a = state.agents.find((x) => x.id === id);
    return a ? a.name : id;
  }

  function ticketCard(t) {
    const cls = ["bd-card", `prio-${t.priority}`, `risk-${t.risk_tier}`].join(" ");
    const assignee =
      t.assignee_type === "agent" && t.assignee_id
        ? `<span class="bd-chip bd-chip-agent">⤳ ${esc(agentName(t.assignee_id))}</span>`
        : t.assignee_type === "user"
        ? `<span class="bd-chip">@${esc(t.assignee_id || "user")}</span>`
        : `<span class="bd-chip bd-chip-idle">unassigned</span>`;
    const repo = t.repo ? `<span class="bd-chip bd-chip-repo">${esc(t.repo)}</span>` : "";
    const risk = t.risk_tier === "high" ? `<span class="bd-chip bd-chip-risk">high risk</span>` : "";
    const runs = (t.run_ids || []).length
      ? `<span class="bd-chip bd-chip-runs" title="agent runs on this ticket">↻ ${t.run_ids.length}</span>`
      : "";
    const prio =
      t.priority === "urgent" || t.priority === "high"
        ? `<span class="bd-chip bd-chip-prio bd-prio-${t.priority}">${esc(t.priority)}</span>`
        : "";
    return `<div class="${cls}" data-id="${t.id}">
      <div class="bd-card-title">${esc(t.title)}</div>
      <div class="bd-card-meta">${assignee}${prio}${repo}${risk}${runs}</div>
    </div>`;
  }

  function visibleTickets() {
    return state.project ? state.tickets.filter((t) => t.repo === state.project) : state.tickets;
  }

  function renderProjectFilter() {
    const sel = $("#project-filter");
    if (!sel) return;
    const current = state.project;
    const opts = ['<option value="">All projects</option>'].concat(
      state.repos.map((r) => `<option value="${esc(r)}" ${r === current ? "selected" : ""}>${esc(r)}</option>`)
    );
    sel.innerHTML = opts.join("");
    if (current && !state.repos.includes(current)) sel.value = "";
  }

  function renderBoard() {
    const grouped = {};
    COLUMNS.forEach(([k]) => (grouped[k] = []));
    visibleTickets().forEach((t) => (grouped[t.status] = grouped[t.status] || []).push(t));
    $("#board").innerHTML = COLUMNS.map(([k, label, color]) => {
      const items = grouped[k] || [];
      const body = items.length
        ? items.map(ticketCard).join("")
        : `<div class="bd-empty">—</div>`;
      return `<div class="bd-col" data-col="${k}">
        <div class="bd-col-head">
          <span class="bd-col-title"><span class="bd-col-dot" style="background:${color}"></span>${label}</span>
          <span class="bd-col-count">${items.length}</span>
        </div>
        <div class="bd-col-body">${body}</div>
      </div>`;
    }).join("");
    $("#board").querySelectorAll(".bd-card").forEach((c) =>
      c.addEventListener("click", () => openDrawer(c.dataset.id))
    );
  }

  // ── drawer (ticket detail) ─────────────────────────────
  async function openDrawer(id) {
    state.drawerId = id;
    $("#drawer-overlay").classList.remove("hidden");
    $("#drawer").classList.remove("hidden");
    $("#drawer").setAttribute("aria-hidden", "false");
    await renderDrawer();
  }
  function closeDrawer() {
    state.drawerId = null;
    $("#drawer").classList.add("hidden");
    $("#drawer-overlay").classList.add("hidden");
  }

  async function renderDrawer() {
    if (!state.drawerId) return;
    let t;
    try { t = await api(`/tickets/${state.drawerId}`); } catch (e) { return; }
    $("#drawer-id").textContent = t.id;

    const agentOpts = ['<option value="">Unassigned</option>']
      .concat(state.agents.map((a) => `<option value="${a.id}" ${t.assignee_id === a.id ? "selected" : ""}>${esc(a.name)} (${a.kind})</option>`))
      .join("");
    const statusOpts = COLUMNS.map(([k, l]) => `<option value="${k}" ${t.status === k ? "selected" : ""}>${l}</option>`).join("");

    const reviewActions =
      t.status === "in_review"
        ? `<button class="bd-btn bd-btn-ok bd-btn-sm" id="d-approve">Approve</button>
           <button class="bd-btn bd-btn-ok bd-btn-sm" id="d-approve-ship">Approve &amp; ship PR</button>
           <button class="bd-btn bd-btn-danger bd-btn-sm" id="d-reject">Reject</button>`
        : "";
    const routeAction =
      t.assignee_type !== "agent"
        ? `<button class="bd-btn bd-btn-sm" id="d-route" title="Append to a running loop, or trigger a new agent">⤳ Auto-route</button>`
        : "";
    const topActions = `${reviewActions}${routeAction}<button class="bd-btn bd-btn-danger bd-btn-sm" id="d-delete">Delete</button>`;

    const evidence = (t.evidence || []).length
      ? t.evidence
          .map((e) => {
            const conf = Math.round((e.confidence || 0) * 100);
            const risks = (e.risks || []).length ? `<div class="row risk">⚠ ${esc(e.risks.join("; "))}</div>` : "";
            const files = (e.files_modified || []).length ? `<div class="row files">${esc(e.files_modified.join(", "))}</div>` : "";
            return `<div class="bd-evidence">
              <div class="row"><b>Plan:</b> ${esc(e.plan || "—")}</div>
              ${files}
              <div class="row"><b>Tests:</b> ${esc(e.tests_run || "—")}</div>
              ${risks}
              <div class="row"><b>Confidence:</b> ${conf}% <span class="bd-conf"><i style="width:${conf}%"></i></span></div>
            </div>`;
          })
          .join("")
      : `<div class="bd-empty">No runs yet.</div>`;

    $("#drawer-body").innerHTML = `
      <h3 class="bd-d-title">${esc(t.title)}</h3>
      <div class="bd-d-meta">
        <span class="bd-chip">${esc(t.priority)}</span>
        <span class="bd-chip">${esc(t.risk_tier)} risk</span>
        ${t.repo ? `<span class="bd-chip bd-chip-repo">${esc(t.repo)}</span>` : ""}
        <span class="bd-chip">${esc(t.source)}</span>
      </div>
      <div class="bd-d-actions">${topActions}</div>
      <div class="bd-d-section">
        <h4>Assignee</h4>
        <select class="bd-select" id="d-assign" style="width:100%">${agentOpts}</select>
      </div>
      <div class="bd-d-section">
        <h4>Status</h4>
        <select class="bd-select" id="d-status" style="width:100%">${statusOpts}</select>
      </div>
      ${t.description ? `<div class="bd-d-section"><h4>Description</h4><div class="bd-d-desc">${esc(t.description)}</div></div>` : ""}
      <div class="bd-d-section"><h4>Evidence</h4>${evidence}</div>
    `;

    $("#d-assign").addEventListener("change", async (ev) => {
      const v = ev.target.value;
      try {
        if (v) await api(`/tickets/${t.id}/assign`, { method: "POST", body: JSON.stringify({ agent: v }) });
        else await api(`/tickets/${t.id}/status`, { method: "POST", body: JSON.stringify({ status: t.status }) });
        toast("Assigned"); await refresh(); await renderDrawer();
      } catch (e) { toast(e.message, true); }
    });
    $("#d-status").addEventListener("change", async (ev) => {
      try { await api(`/tickets/${t.id}/status`, { method: "POST", body: JSON.stringify({ status: ev.target.value }) }); toast("Status updated"); await refresh(); await renderDrawer(); }
      catch (e) { toast(e.message, true); }
    });
    const approve = async (ship) => {
      try { const r = await api(`/tickets/${t.id}/approve`, { method: "POST", body: JSON.stringify({ ship }) }); toast(r.pr_url ? `Approved · ${r.pr_url}` : "Approved"); await refresh(); await renderDrawer(); }
      catch (e) { toast(e.message, true); }
    };
    $("#d-approve") && $("#d-approve").addEventListener("click", () => approve(false));
    $("#d-approve-ship") && $("#d-approve-ship").addEventListener("click", () => approve(true));
    $("#d-route") && $("#d-route").addEventListener("click", async () => {
      try {
        const r = await api(`/tickets/${t.id}/route`, { method: "POST", body: JSON.stringify({}) });
        toast(r.routing ? r.routing.reason : "Routed");
        await refresh(); await renderDrawer();
      } catch (e) { toast(e.message, true); }
    });
    $("#d-delete") && $("#d-delete").addEventListener("click", async () => {
      if (!confirm("Delete this ticket? This cannot be undone.")) return;
      try { await api(`/tickets/${t.id}`, { method: "DELETE" }); toast("Ticket deleted"); closeDrawer(); await refresh(); }
      catch (e) { toast(e.message, true); }
    });
    $("#d-reject") && $("#d-reject").addEventListener("click", async () => {
      const fb = prompt("What needs to change?");
      if (fb === null) return;
      try { await api(`/tickets/${t.id}/reject`, { method: "POST", body: JSON.stringify({ feedback: fb }) }); toast("Rejected — requeued"); await refresh(); await renderDrawer(); }
      catch (e) { toast(e.message, true); }
    });
  }

  // ── modal: new ticket ──────────────────────────────────
  function openModal(title, bodyHtml) {
    $("#modal-title").textContent = title;
    $("#modal-body").innerHTML = bodyHtml;
    $("#modal-overlay").classList.remove("hidden");
  }
  const closeModal = () => $("#modal-overlay").classList.add("hidden");

  function newTicketModal() {
    const agentOpts = ['<option value="">Unassigned</option>']
      .concat(state.agents.map((a) => `<option value="${a.id}">${esc(a.name)} (${a.kind})</option>`))
      .join("");
    const repoList = state.repos.map((r) => `<option value="${esc(r)}"></option>`).join("");
    openModal("New ticket", `
      <div class="bd-field"><span>Title</span><input class="bd-input" id="f-title" placeholder="e.g. Upgrade to React 19" /></div>
      <div class="bd-field"><span>Description</span><textarea class="bd-textarea" id="f-desc" placeholder="The change request…"></textarea></div>
      <div class="bd-field-row">
        <div class="bd-field"><span>Project / repo</span><input class="bd-input" id="f-repo" list="f-repo-list" placeholder="acme/api or ~/code/api" value="${esc(state.project)}" /><datalist id="f-repo-list">${repoList}</datalist></div>
        <div class="bd-field"><span>Priority</span><select class="bd-select" id="f-prio"><option>low</option><option selected>medium</option><option>high</option><option>urgent</option></select></div>
      </div>
      <label class="bd-check"><input type="checkbox" id="f-auto" checked /><span><b>Auto-route</b> — append to a running loop on this project, or trigger a fresh agent</span></label>
      <div class="bd-field-row" id="f-manual" hidden>
        <div class="bd-field"><span>Assignee</span><select class="bd-select" id="f-agent">${agentOpts}</select></div>
        <div class="bd-field"><span>Risk</span><select class="bd-select" id="f-risk"><option selected>low</option><option>medium</option><option>high</option></select></div>
      </div>
      <button class="bd-btn bd-btn-primary" id="f-submit">Create ticket</button>
    `);
    const auto = $("#f-auto");
    const manual = $("#f-manual");
    const syncMode = () => (manual.hidden = auto.checked);
    auto.addEventListener("change", syncMode);
    syncMode();
    $("#f-submit").addEventListener("click", async () => {
      const title = $("#f-title").value.trim();
      if (!title) { toast("Title required", true); return; }
      const autoRoute = auto.checked;
      const body = {
        title,
        description: $("#f-desc").value,
        repo: $("#f-repo").value.trim(),
        priority: $("#f-prio").value,
        risk_tier: autoRoute ? "low" : $("#f-risk").value,
        assign_agent_id: autoRoute ? "" : $("#f-agent").value,
        auto_route: autoRoute,
        ready: !autoRoute && !!$("#f-agent").value,
      };
      try {
        const res = await api("/tickets", { method: "POST", body: JSON.stringify(body) });
        closeModal();
        toast(res.routing ? res.routing.reason : "Ticket created");
        await refresh();
      } catch (e) { toast(e.message, true); }
    });
  }

  function newMissionModal() {
    openModal("New mission", `
      <div class="bd-field"><span>Title</span><input class="bd-input" id="m-title" placeholder="Migrate everything to React 19" /></div>
      <div class="bd-field"><span>Goal</span><input class="bd-input" id="m-goal" placeholder="Outcome you want" /></div>
      <div class="bd-field"><span>Team (optional)</span><input class="bd-input" id="m-team" placeholder="platform" /></div>
      <button class="bd-btn bd-btn-primary" id="m-submit">Create mission</button>
    `);
    $("#m-submit").addEventListener("click", async () => {
      const title = $("#m-title").value.trim();
      if (!title) { toast("Title required", true); return; }
      try {
        await api("/missions", { method: "POST", body: JSON.stringify({ title, goal: $("#m-goal").value, team_id: $("#m-team").value.trim() }) });
        closeModal(); toast("Mission created"); renderView("missions");
      } catch (e) { toast(e.message, true); }
    });
  }

  // ── secondary views ────────────────────────────────────
  async function renderView(view) {
    state.view = view;
    document.querySelectorAll(".bd-tab").forEach((t) => t.classList.toggle("active", t.dataset.view === view));
    document.querySelectorAll(".bd-view").forEach((v) => v.classList.remove("active"));
    $("#view-" + view).classList.add("active");

    if (view === "board") return renderBoard();
    if (view === "agents") return renderAgents();
    if (view === "missions") return renderMissions();
    if (view === "playbook") return renderPlaybook();
    if (view === "audit") return renderAudit();
    if (view === "metrics") return renderMetrics();
  }

  function renderAgents() {
    const c = $("#agents");
    if (!state.agents.length) { c.innerHTML = `<div class="bd-empty">No agents. Seed the default bench to start.</div>`; return; }
    c.innerHTML = state.agents.map((a) => `
      <div class="bd-tile">
        <h3>${esc(a.name)}</h3>
        <div class="bd-tile-sub">${esc(a.kind)} · ${esc(a.coding_agent)} · ${esc(a.bench_type)}</div>
        <div class="bd-tile-row"><span>Risk</span><span>${esc(a.risk_tier)}</span></div>
        <div class="bd-tile-row"><span>Approval</span><span>${a.require_approval ? "required" : "auto"}</span></div>
        <div class="bd-tile-row"><span>Status</span><span>${esc(a.status)}</span></div>
      </div>`).join("");
  }

  async function renderMissions() {
    const list = await api("/missions").catch(() => []);
    const c = $("#missions");
    if (!list.length) { c.innerHTML = `<div class="bd-empty">No missions yet.</div>`; return; }
    const tiles = await Promise.all(list.map(async (m) => {
      const full = await api(`/missions/${m.id}`).catch(() => ({ progress: { done: 0, total: 0, done_pct: 0 } }));
      const p = full.progress || { done: 0, total: 0, done_pct: 0 };
      return `<div class="bd-tile">
        <h3>${esc(m.title)}</h3>
        <div class="bd-tile-sub">${esc(m.status)} · ${esc(m.team_id || "personal")}</div>
        <div class="bd-tile-row"><span>${p.done}/${p.total} done</span><span>${p.done_pct}%</span></div>
        <div class="bd-progress"><div class="bd-progress-fill" style="width:${p.done_pct}%"></div></div>
      </div>`;
    }));
    c.innerHTML = tiles.join("");
  }

  async function renderPlaybook() {
    const rows = await api("/playbook").catch(() => []);
    $("#playbook").innerHTML = rows.length
      ? rows.map((l) => `<li><span class="${l.outcome === "blocked" ? "warn" : ""}">${l.outcome === "blocked" ? "⚠" : "•"}</span><span>[${esc(l.kind)}] ${esc(l.repo || "—")}: ${esc(l.lesson)}</span></li>`).join("")
      : `<div class="bd-empty">No lessons yet — they accrue as agents run.</div>`;
  }

  async function renderAudit() {
    const rows = await api("/audit?limit=80").catch(() => []);
    $("#audit").innerHTML = rows.length
      ? rows.map((e) => `<li><span class="when">${fmtTime(e.created_at)}</span><span>${esc(e.actor_type)}:${esc(e.actor)}</span><span><b>${esc(e.action)}</b> ${esc(e.entity_type)}/${esc(e.entity_id)}</span></li>`).join("")
      : `<div class="bd-empty">No events yet.</div>`;
  }

  async function renderMetrics() {
    const rows = await api("/metrics").catch(() => []);
    $("#metrics").innerHTML = rows.length
      ? rows.map((m) => `<div class="bd-metric">
          <h3>${esc(m.name)}</h3><div class="kind">${esc(m.kind)}</div>
          <div class="bd-metric-grid">
            <div><span class="v">${m.assigned}</span><span class="k">Assigned</span></div>
            <div><span class="v">${m.done}</span><span class="k">Done</span></div>
            <div><span class="v">${m.in_review}</span><span class="k">In review</span></div>
            <div><span class="v">${m.blocked}</span><span class="k">Blocked</span></div>
            <div><span class="v">${Math.round((m.acceptance_rate || 0) * 100)}%</span><span class="k">Accept</span></div>
            <div><span class="v">${(m.avg_confidence || 0).toFixed(2)}</span><span class="k">Confidence</span></div>
          </div>
        </div>`).join("")
      : `<div class="bd-empty">No agents yet.</div>`;
  }

  // ── data refresh ───────────────────────────────────────
  async function refresh() {
    try {
      const [status, tickets, agents] = await Promise.all([
        api("/status"), api("/tickets"), api("/agents"),
      ]);
      state.enabled = status.enabled;
      state.tickets = tickets;
      state.agents = agents;
      state.repos = status.repos || [];
      setLive(true);
      $("#disabled-banner").classList.toggle("hidden", status.enabled);
      renderProjectFilter();
      renderStats();
      if (state.view === "board") renderBoard();
      else if (["agents", "missions", "playbook", "audit", "metrics"].includes(state.view)) renderView(state.view);
    } catch (e) {
      setLive(false);
    }
  }

  // ── wire up ────────────────────────────────────────────
  function init() {
    document.querySelectorAll(".bd-tab").forEach((t) => t.addEventListener("click", () => renderView(t.dataset.view)));
    $("#btn-new").addEventListener("click", newTicketModal);
    $("#btn-new-mission").addEventListener("click", newMissionModal);
    $("#modal-close").addEventListener("click", closeModal);
    $("#modal-overlay").addEventListener("click", (e) => { if (e.target.id === "modal-overlay") closeModal(); });
    $("#drawer-close").addEventListener("click", closeDrawer);
    $("#drawer-overlay").addEventListener("click", closeDrawer);

    $("#btn-tick").addEventListener("click", async () => {
      try { const r = await api("/tick", { method: "POST" }); toast(`Fired → ${r.count} new ticket(s)`); await refresh(); }
      catch (e) { toast(e.message, true); }
    });
    $("#btn-dispatch").addEventListener("click", async () => {
      try { const r = await api("/dispatch", { method: "POST" }); toast(`Dispatching ${r.queued} ticket(s)…`); setTimeout(refresh, 1500); }
      catch (e) { toast(e.message, true); }
    });
    $("#btn-enable").addEventListener("click", async () => {
      try { await api("/enable", { method: "POST", body: JSON.stringify({ enabled: true }) }); toast("Work graph enabled"); await refresh(); }
      catch (e) { toast(e.message, true); }
    });
    $("#btn-seed").addEventListener("click", async () => {
      try { await api("/bench/seed", { method: "POST" }); toast("Bench seeded"); await refresh(); renderView("agents"); }
      catch (e) { toast(e.message, true); }
    });
    $("#loop-template").addEventListener("change", async (e) => {
      const tpl = e.target.value; e.target.value = "";
      if (!tpl) return;
      const repo = prompt("Scope this loop to a repo (optional):", "") || "";
      try {
        const r = await api("/agents/loop", { method: "POST", body: JSON.stringify({ template: tpl, repo }) });
        toast(r.trigger ? `${r.agent.name} created + cron loop` : `${r.agent.name} created`);
        await refresh(); renderView("agents");
      } catch (err) { toast(err.message, true); }
    });

    const projectFilter = $("#project-filter");
    if (projectFilter) {
      projectFilter.addEventListener("change", (e) => {
        state.project = e.target.value;
        localStorage.setItem("loopy.board.project", state.project);
        renderStats();
        renderBoard();
      });
    }

    document.addEventListener("keydown", (e) => { if (e.key === "Escape") { closeModal(); closeDrawer(); } });

    refresh();
    connectStream();        // live updates via SSE
    startPolling(8000);     // safety-net poll; paused while SSE is healthy
  }

  document.addEventListener("DOMContentLoaded", init);
})();
