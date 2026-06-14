/** Datafruit-style landing — nav, FAQ, hero motion, video, scroll reveal */

(function () {
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function initMobileNav() {
    const btn = document.getElementById("menu-btn");
    const nav = document.getElementById("mobile-nav");
    if (!btn || !nav) return;
    btn.addEventListener("click", () => {
      const hidden = nav.classList.toggle("hidden");
      btn.setAttribute("aria-expanded", hidden ? "false" : "true");
    });
    nav.querySelectorAll("a").forEach((a) => {
      a.addEventListener("click", () => {
        nav.classList.add("hidden");
        btn.setAttribute("aria-expanded", "false");
      });
    });
  }

  function initHeroWords() {
    const title = document.querySelector(".hero-title");
    if (!title || title.dataset.split) return;
    const text = title.textContent.replace(/\s+/g, " ").trim();
    title.dataset.split = "1";
    title.setAttribute("aria-label", text);
    title.textContent = "";
    text.split(" ").forEach((word, i) => {
      const span = document.createElement("span");
      span.className = "hero-word";
      span.style.setProperty("--i", String(i));
      span.textContent = word;
      title.appendChild(span);
      if (i < text.split(" ").length - 1) title.appendChild(document.createTextNode(" "));
    });
    if (reduced) {
      title.querySelectorAll(".hero-word").forEach((w) => w.classList.add("is-in"));
      return;
    }
    requestAnimationFrame(() => {
      title.querySelectorAll(".hero-word").forEach((w, i) => {
        setTimeout(() => w.classList.add("is-in"), 80 + i * 70);
      });
    });
  }

  function initHeroEnter() {
    ["hero-lead", "hero-actions", "hero-visual"].forEach((cls) => {
      document.querySelector("." + cls)?.classList.add("is-in");
    });
  }

  function initHeroVideo() {
    const video = document.querySelector(".hero-video");
    if (!video) return;
    const play = () => {
      const p = video.play();
      if (p?.catch) p.catch(() => {});
    };
    play();
    video.addEventListener("loadeddata", play, { once: true });
  }

  function initFaq() {
    document.querySelectorAll(".faq-item").forEach((item) => {
      const trigger = item.querySelector(".faq-trigger");
      if (!trigger) return;
      trigger.addEventListener("click", () => {
        const open = item.classList.toggle("is-open");
        trigger.setAttribute("aria-expanded", open ? "true" : "false");
      });
    });
  }

  function initReveal() {
    const els = document.querySelectorAll(".reveal");
    if (reduced) {
      els.forEach((el) => el.classList.add("is-in"));
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          e.target.classList.add("is-in");
          io.unobserve(e.target);
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -8% 0px" }
    );
    els.forEach((el) => io.observe(el));
  }

  function initEditorial() {
    const quote = document.querySelector(".editorial-quote");
    if (!quote || reduced) return;
    const words = quote.querySelectorAll(".editorial-word");
    if (!words.length) return;

    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          words.forEach((w, i) => {
            setTimeout(() => w.classList.add("lit"), i * 28);
          });
          io.disconnect();
        });
      },
      { threshold: 0.35 }
    );
    io.observe(quote);
  }

  function initStackCycle() {
    const items = [...document.querySelectorAll(".stack-list li")];
    if (!items.length || reduced) return;
    let idx = 0;
    setInterval(() => {
      items.forEach((li) => li.classList.remove("active"));
      items[idx]?.classList.add("active");
      idx = (idx + 1) % items.length;
    }, 2000);
  }

  function init() {
    initMobileNav();
    initHeroWords();
    initHeroEnter();
    initHeroVideo();
    initFaq();
    initReveal();
    initEditorial();
    initStackCycle();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
