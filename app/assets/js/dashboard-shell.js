/** Flat dashboard shell interactions. */

(() => {
  const sidebar = document.querySelector("#project-sidebar");
  const toggle = document.querySelector("#sidebar-toggle");
  const close = document.querySelector("#sidebar-close");
  const runWorkspace = document.querySelector("#run-workspace");
  const runHeading = document.querySelector(".sf-run-heading > div");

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
    }
  });

  document.querySelector("#loop-btn")?.addEventListener("click", showRunWorkspace);
})();
