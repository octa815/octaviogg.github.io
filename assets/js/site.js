/* Octavio Gregorio — portfolio. No dependencies. */
(() => {
  "use strict";

  // ---- Config -------------------------------------------------------------
  const EMAIL = "octavio.ogg+pf@gmail.com";

  const root = document.documentElement;
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } },
  };
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
  // Declared up here: applyLang() runs before the theme section and calls syncThemeLabel()
  const themeMeta = $('meta[name="theme-color"]');

  // ---- Strings used from JS ----------------------------------------------
  const T = {
    es: {
      copied: "Copiado",
      menuOpen: "Abrir menú",
      menuClose: "Cerrar menú",
      toDark: "Activar modo oscuro",
      toLight: "Activar modo claro",
    },
    en: {
      copied: "Copied",
      menuOpen: "Open menu",
      menuClose: "Close menu",
      toDark: "Switch to dark mode",
      toLight: "Switch to light mode",
    },
    zh: {
      copied: "已复制",
      menuOpen: "打开菜单",
      menuClose: "关闭菜单",
      toDark: "切换为深色模式",
      toLight: "切换为浅色模式",
    },
  };
  // Visible language code ("es" | "en" | "zh") <-> <html lang> value.
  const LANG_ATTR = { es: "es", en: "en", zh: "zh-Hans" };
  const lang = () => (root.lang === "en" ? "en" : root.lang === "zh-Hans" ? "zh" : "es");
  const t = (k, ...a) => { const v = (T[lang()] || T.en)[k]; return typeof v === "function" ? v(...a) : v; };

  // ---- Language -----------------------------------------------------------
  // Long copy lives in sibling elements (lang="es" / "en" / "zh-Hans") and CSS
  // hides the inactive ones. Attributes use data-es-* / data-en-* / data-zh-*.
  function applyLang(l) {
    root.lang = LANG_ATTR[l];
    $$("*").forEach((el) => {
      for (const { name, value } of Array.from(el.attributes)) {
        if (!name.startsWith(`data-${l}-`)) continue;
        const attr = name.slice(l.length + 6);
        if (attr === "text") el.textContent = value;
        else el.setAttribute(attr, value);
      }
    });
    const title = root.getAttribute(`data-${l}-title`);
    if (title) document.title = title;
    $$("[data-set-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.setLang === l)));
    syncThemeLabel();
    document.dispatchEvent(new CustomEvent("langchange"));
  }

  $$("[data-set-lang]").forEach((btn) =>
    btn.addEventListener("click", () => {
      const next = btn.dataset.setLang;
      if (next === lang()) return;
      store.set("lang", next);
      applyLang(next);
    })
  );
  if (lang() !== "es") applyLang(lang());
  else $$("[data-set-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.setLang === "es")));

  // ---- Theme --------------------------------------------------------------
  function syncThemeLabel() {
    const dark = root.dataset.theme === "dark";
    $$(".theme-toggle").forEach((b) => {
      b.setAttribute("aria-label", dark ? t("toLight") : t("toDark"));
      b.setAttribute("aria-pressed", String(dark));
    });
    if (themeMeta) themeMeta.content = dark ? "#121019" : "#f4f1ea";
  }
  function setTheme(v) { root.dataset.theme = v; syncThemeLabel(); }

  $$(".theme-toggle").forEach((btn) =>
    btn.addEventListener("click", () => {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      store.set("theme", next);
      // Swap without every transition on the page firing at once
      root.classList.add("theme-swap");
      setTheme(next);
      requestAnimationFrame(() => requestAnimationFrame(() => root.classList.remove("theme-swap")));
    })
  );
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", (e) => {
    if (!store.get("theme")) setTheme(e.matches ? "dark" : "light");
  });
  syncThemeLabel();

  // ---- Header / menu ------------------------------------------------------
  const header = $(".site-header");
  const menuBtn = $(".menu-btn");
  const menu = $("#mobile-menu");

  function setMenu(open) {
    if (!menu || !menuBtn) return;
    menuBtn.setAttribute("aria-expanded", String(open));
    menuBtn.setAttribute("aria-label", open ? t("menuClose") : t("menuOpen"));
    menu.toggleAttribute("data-open", open);
    menu.inert = !open;
  }
  if (menu) {
    menu.inert = true;
    menuBtn.addEventListener("click", () => setMenu(menuBtn.getAttribute("aria-expanded") !== "true"));
    $$("a", menu).forEach((a) => a.addEventListener("click", () => setMenu(false)));
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && menu.hasAttribute("data-open")) { setMenu(false); menuBtn.focus(); }
    });
    matchMedia("(min-width: 1101px)").addEventListener("change", (e) => e.matches && setMenu(false));
  }

  // ---- Pixel octopus that trails the cursor (mouse only) ------------------
  // Reduced motion: no pet at all; the pixel arrow cursor stays.
  if (matchMedia("(hover: hover) and (pointer: fine)").matches && !reduceMotion.matches) {
    const pet = document.createElement("div");
    pet.className = "pet";
    pet.setAttribute("aria-hidden", "true");
    pet.innerHTML = '<img class="off" src="assets/img/pet-octo.svg" alt=""><img class="on" src="assets/img/pet-octo-hover.svg" alt="">';
    document.body.appendChild(pet);
    const HOT = "a, button, summary, label[for], select, [role='button']";
    let mx = 0, my = 0, px = 0, py = 0, running = false;
    const step = () => {
      px += (mx + 14 - px) * 0.14;
      py += (my + 16 - py) * 0.14;
      pet.style.transform = `translate3d(${px}px, ${py}px, 0)`;
      if (Math.abs(mx + 14 - px) + Math.abs(my + 16 - py) > 0.3) requestAnimationFrame(step);
      else running = false;
    };
    addEventListener("pointermove", (e) => {
      if (e.pointerType !== "mouse") return;
      if (!pet.hasAttribute("data-show")) { px = e.clientX + 14; py = e.clientY + 16; }
      mx = e.clientX; my = e.clientY;
      pet.setAttribute("data-show", "");
      pet.toggleAttribute("data-hover", !!(e.target.closest && e.target.closest(HOT)));
      if (!running) { running = true; requestAnimationFrame(step); }
    }, { passive: true });
    document.addEventListener("mouseout", (e) => { if (!e.relatedTarget) pet.removeAttribute("data-show"); });
    addEventListener("pointerdown", () => pet.setAttribute("data-down", ""));
    addEventListener("pointerup", () => pet.removeAttribute("data-down"));
  }

  // ---- Scroll-driven bits (one passive listener) --------------------------
  const toTop = $(".to-top");
  let ticking = false;
  function onScroll() {
    const y = scrollY;
    header && header.toggleAttribute("data-scrolled", y > 8);
    toTop && toTop.toggleAttribute("data-show", y > 900);
    ticking = false;
  }
  addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  toTop && toTop.addEventListener("click", () => {
    scrollTo({ top: 0, behavior: reduceMotion.matches ? "auto" : "smooth" });
    const target = $("#main");
    target && target.focus({ preventScroll: true });
  });

  // ---- Mobile CTA: visible once the hero CTA is gone, hidden near contact --
  const mcta = $(".mobile-cta");
  if (mcta && "IntersectionObserver" in window) {
    document.body.classList.add("has-mobile-cta");
    const trigger = $("[data-cta-trigger]");
    const hideZones = $$("[data-cta-hide]");
    let pastTrigger = !trigger;
    const hidden = new Set();
    const sync = () => {
      const show = pastTrigger && hidden.size === 0;
      mcta.toggleAttribute("data-show", show);
      mcta.inert = !show;
      toTop && toTop.toggleAttribute("data-lift", show);
    };
    if (trigger) {
      new IntersectionObserver(([e]) => {
        pastTrigger = !e.isIntersecting && e.boundingClientRect.top < 0;
        sync();
      }).observe(trigger);
    }
    const hz = new IntersectionObserver((entries) => {
      entries.forEach((e) => (e.isIntersecting ? hidden.add(e.target) : hidden.delete(e.target)));
      sync();
    });
    hideZones.forEach((z) => hz.observe(z));
    sync();
  }

  // ---- Scroll reveal (once) ----------------------------------------------
  const revealables = $$("[data-reveal]");
  if ("IntersectionObserver" in window && !reduceMotion.matches) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (!e.isIntersecting) return;
        e.target.classList.add("is-in");
        io.unobserve(e.target);
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    revealables.forEach((el) => io.observe(el));
  } else {
    revealables.forEach((el) => el.classList.add("is-in"));
  }

  // ---- Active section in nav / table of contents --------------------------
  function trackActive(links) {
    const map = new Map();
    links.forEach((a) => {
      const id = decodeURIComponent(a.hash.slice(1));
      const sec = id && document.getElementById(id);
      if (!sec) return;
      if (!map.has(sec)) map.set(sec, []);
      map.get(sec).push(a);
    });
    if (!map.size) return;
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (!e.isIntersecting) return;
        links.forEach((l) => l.classList.remove("is-active"));
        map.get(e.target).forEach((l) => l.classList.add("is-active"));
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    map.forEach((_, sec) => io.observe(sec));
  }
  // Home page: header nav, desktop rail and mobile tab bar follow the scroll.
  if ($(".rail")) trackActive($$(".site-nav a, .rail a, .tabbar a").filter((a) => a.hash));
  trackActive($$(".toc a"));

  // ---- Hero: the pixel grid lights up around the pointer (mouse only) ------
  const hero = $(".hero");
  const pixels = $(".hero-pixels");
  if (hero && pixels && matchMedia("(hover: hover) and (pointer: fine)").matches && !reduceMotion.matches) {
    let raf = 0, hx = 0, hy = 0;
    hero.addEventListener("pointermove", (e) => {
      const r = hero.getBoundingClientRect();
      hx = e.clientX - r.left; hy = e.clientY - r.top;
      if (raf) return;
      raf = requestAnimationFrame(() => {
        pixels.style.setProperty("--mx", hx + "px");
        pixels.style.setProperty("--my", hy + "px");
        raf = 0;
      });
    }, { passive: true });
  }

  // ---- Skeletons: fade media in once decoded ------------------------------
  $$(".skel img").forEach((img) => {
    const done = () => img.closest(".skel").classList.add("is-loaded");
    if (img.complete && img.naturalWidth) done();
    else { img.addEventListener("load", done, { once: true }); img.addEventListener("error", done, { once: true }); }
  });

  // ---- Copy email ---------------------------------------------------------
  $$(".copy-email").forEach((btn) => {
    let timer;
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(btn.dataset.copy || EMAIL);
        btn.setAttribute("data-copied", "");
        const live = $(".done", btn);
        live && live.setAttribute("aria-live", "polite");
        clearTimeout(timer);
        timer = setTimeout(() => btn.removeAttribute("data-copied"), 1800);
      } catch {
        location.href = `mailto:${btn.dataset.copy || EMAIL}`;
      }
    });
  });

  // ---- YouTube facade -----------------------------------------------------
  $$(".yt[data-id]").forEach((box) => {
    const btn = $("button", box);
    btn && btn.addEventListener("click", () => {
      const f = document.createElement("iframe");
      f.src = `https://www.youtube-nocookie.com/embed/${box.dataset.id}?autoplay=1&rel=0`;
      f.title = box.dataset.title || "YouTube";
      f.allow = "accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen";
      f.allowFullscreen = true;
      box.replaceChildren(f);
    });
  });

  // ---- Lightbox -----------------------------------------------------------
  const lb = $("#lightbox");
  if (lb) {
    const img = $("img", lb);
    const cap = $("p", lb);
    $$(".gallery button[data-full]").forEach((b) =>
      b.addEventListener("click", () => {
        const thumb = $("img", b);
        img.src = b.dataset.full;
        img.alt = thumb ? thumb.alt : "";
        cap.textContent = thumb ? thumb.alt : "";
        lb.showModal();
      })
    );
    lb.addEventListener("click", (e) => { if (e.target === lb) lb.close(); });
    $(".close", lb).addEventListener("click", () => lb.close());
  }

  // Everything is wired up: the head script's 4 s fallback can stand down.
  root.setAttribute("data-ready", "");
})();
