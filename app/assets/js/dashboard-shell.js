/** Flat dashboard shell interactions. */

(() => {
  const sidebar = document.querySelector("#project-sidebar");
  const toggle = document.querySelector("#sidebar-toggle");
  const close = document.querySelector("#sidebar-close");
  const runWorkspace = document.querySelector("#run-workspace");
  const runHeading = document.querySelector(".sf-run-heading > div");

  function prepareAutomaticIntegrations() {
    const form = document.querySelector("#secrets-form");
    const owner = form?.elements.namedItem("github_owner");
    const integrationSection = owner?.closest(".sf-keys-card");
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

  if (runHeading && !document.querySelector("#turn-badge")) {
    const turnBadge = document.createElement("span");
    turnBadge.id = "turn-badge";
    turnBadge.className = "sf-turn-badge hidden";
    runHeading.appendChild(turnBadge);
  }

  function setSidebar(open) {
    if (!sidebar || !toggle) return;
    sidebar.classList.toggle("is-open", open);
    sidebar.setAttribute("aria-hidden", String(!open));
    toggle.setAttribute("aria-expanded", String(open));
  }

  function showRunWorkspace() {
    runWorkspace?.classList.remove("hidden");
  }

  toggle?.addEventListener("click", () => {
    setSidebar(!sidebar?.classList.contains("is-open"));
  });

  close?.addEventListener("click", () => setSidebar(false));

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") setSidebar(false);
  });

  document.addEventListener("click", (event) => {
    const project = event.target.closest(".sf-project-card[data-id]");
    if (project) {
      showRunWorkspace();
      setSidebar(false);
    }

    if (event.target.closest(".sf-nav-btn[data-view='settings']")) {
      setSidebar(false);
      setTimeout(prepareAutomaticIntegrations, 0);
      setTimeout(prepareAutomaticIntegrations, 250);
    }
  });

  document.querySelector("#secrets-form")?.addEventListener(
    "submit",
    prepareAutomaticIntegrations,
    true
  );
  document.querySelector("#loop-btn")?.addEventListener("click", showRunWorkspace);
  prepareAutomaticIntegrations();
})();
