/** Hero chat mock, requirements scroll, editorial scroll, logo marquee */

(function () {
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function sleep(ms) {
    return new Promise((r) => setTimeout(r, ms));
  }

  async function runHeroMock() {
    const root = document.getElementById("hero-mock");
    if (!root || reduced) {
      root?.querySelectorAll(".mock-step").forEach((el) => el.classList.add("is-visible"));
      return;
    }
    const steps = [...root.querySelectorAll(".mock-step")];
    steps.forEach((s) => s.classList.remove("is-visible"));
    await sleep(900);
    for (const step of steps) {
      step.classList.add("is-visible");
      await sleep(step.dataset.delay ? Number(step.dataset.delay) : 650);
    }
    root.classList.add("is-looping");
  }

  function initReqScroll() {
    const track = document.getElementById("req-scroll");
    const wrap = track?.closest(".req-scroll-wrap");
    if (!track || !wrap || reduced) return;

    let animId = 0;
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            wrap.classList.add("is-scrolling");
            animId = requestAnimationFrame(function tick() {
              if (!wrap.classList.contains("is-scrolling")) return;
              track.scrollTop += 0.35;
              if (track.scrollTop >= track.scrollHeight - track.clientHeight - 2) {
                track.scrollTop = 0;
              }
              animId = requestAnimationFrame(tick);
            });
          } else {
            wrap.classList.remove("is-scrolling");
            cancelAnimationFrame(animId);
          }
        });
      },
      { threshold: 0.35 }
    );
    io.observe(wrap);
  }

  function initEditorialScroll() {
    const section = document.querySelector(".editorial-scroll");
    const words = section?.querySelectorAll(".editorial-word");
    if (!section || !words?.length) return;

    if (reduced) {
      words.forEach((w) => w.classList.add("lit"));
      return;
    }

    function update() {
      const rect = section.getBoundingClientRect();
      const vh = window.innerHeight;
      const total = section.offsetHeight - vh;
      const scrolled = Math.min(Math.max(-rect.top, 0), total);
      const progress = total > 0 ? scrolled / total : 1;
      const litCount = Math.floor(progress * words.length * 1.08);
      words.forEach((w, i) => {
        w.classList.toggle("lit", i < litCount);
      });
    }

    window.addEventListener("scroll", update, { passive: true });
    update();
  }

  function initAgentCycle() {
    const items = [...document.querySelectorAll("#agent-cycle li")];
    if (!items.length || reduced) return;
    let idx = 0;
    setInterval(() => {
      items.forEach((li) => li.classList.remove("active"));
      items[idx]?.classList.add("active");
      idx = (idx + 1) % items.length;
    }, 1800);
  }

  function initOpsPulse() {
    const items = [...document.querySelectorAll("#ops-cycle li")];
    if (!items.length || reduced) return;
    let idx = 0;
    setInterval(() => {
      items.forEach((li) => li.classList.remove("active"));
      items[idx]?.classList.add("active");
      idx = (idx + 1) % items.length;
    }, 1400);
  }

  function initParallax() {
    const frame = document.getElementById("hero-mock");
    if (!frame || reduced) return;
    window.addEventListener(
      "scroll",
      () => {
        const y = window.scrollY;
        if (y < window.innerHeight) {
          frame.style.transform = `translate3d(0, ${y * 0.035}px, 0)`;
        }
      },
      { passive: true }
    );
  }

  window.MockAnimations = {
    runHeroMock,
    initReqScroll,
    initEditorialScroll,
    initAgentCycle,
    initOpsPulse,
    initParallax,
  };
})();
