/* Career Scholar scroll and 3D motion (GSAP + ScrollTrigger).
   Motion is tiered for accessibility: with reduced motion, elements only fade; with no
   GSAP support everything stays visible because site.js and the CSS already show it. */
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);

const all = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const root = document.documentElement;
const GRIDS = ".cards, .tiles, .guide-list, .steps, .deadline-list, .chips-grid, .faq";

function ready(fn) {
  if (document.readyState !== "loading") fn(); else document.addEventListener("DOMContentLoaded", fn);
}

// Split a heading into words without changing its accessible text.
function splitWords(el) {
  if (!el || el.dataset.split) return [];
  el.dataset.split = "1";
  el.setAttribute("aria-label", el.textContent.trim());
  const words = el.textContent.trim().split(/\s+/);
  el.textContent = "";
  return words.map((w, i) => {
    const outer = document.createElement("span");
    outer.className = "w";
    outer.setAttribute("aria-hidden", "true");
    const inner = document.createElement("span");
    inner.className = "w-in";
    inner.textContent = w;
    outer.appendChild(inner);
    el.appendChild(outer);
    if (i < words.length - 1) el.appendChild(document.createTextNode(" "));
    return inner;
  });
}

function countUp(el) {
  const target = parseInt(el.textContent, 10);
  if (!Number.isFinite(target) || target <= 0 || String(target) !== el.textContent.trim()) return;
  const obj = { v: 0 };
  el.textContent = "0";
  gsap.to(obj, {
    v: target, duration: 1.4, ease: "power2.out", delay: 0.7,
    onUpdate: () => { el.textContent = String(Math.round(obj.v)); },
  });
}

function tilt(el) {
  const rx = gsap.quickTo(el, "rotationX", { duration: 0.45, ease: "power3.out" });
  const ry = gsap.quickTo(el, "rotationY", { duration: 0.45, ease: "power3.out" });
  const z = gsap.quickTo(el, "z", { duration: 0.45, ease: "power3.out" });
  el.addEventListener("pointerenter", () => gsap.set(el, { transformPerspective: 900 }));
  el.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse") return;
    const r = el.getBoundingClientRect();
    const px = (e.clientX - r.left) / r.width;
    const py = (e.clientY - r.top) / r.height;
    ry((px - 0.5) * 10);
    rx((0.5 - py) * 8);
    z(14);
    el.style.setProperty("--mx", (px * 100).toFixed(1) + "%");
    el.style.setProperty("--my", (py * 100).toFixed(1) + "%");
    el.classList.add("is-tilting");
  });
  el.addEventListener("pointerleave", () => { rx(0); ry(0); z(0); el.classList.remove("is-tilting"); });
}

ready(() => {
  root.classList.add("motion-ready");
  // GSAP now owns reveals: show everything first so no element can stay hidden.
  all(".reveal").forEach((el) => el.classList.add("in"));

  const mm = gsap.matchMedia();

  mm.add("(prefers-reduced-motion: no-preference)", () => {
    // Hero entrance
    const words = splitWords(document.querySelector(".hero h1"));
    const tl = gsap.timeline({ defaults: { ease: "power4.out" } });
    if (words.length) {
      tl.from(words, { yPercent: 110, rotationX: -70, transformOrigin: "50% 100%", opacity: 0, duration: 1.1, stagger: 0.08 });
    }
    if (document.querySelector(".hero")) {
      tl.from(".hero .lede", { y: 24, opacity: 0, duration: 0.8 }, "-=0.7")
        .from(".hero-actions > *", { y: 18, opacity: 0, rotationX: -40, transformPerspective: 600, duration: 0.7, stagger: 0.07 }, "-=0.55")
        .from(".hero .search-panel", { y: 40, opacity: 0, rotationX: 14, transformPerspective: 1200, transformOrigin: "50% 0%", duration: 1 }, "-=0.5")
        .from(".hero-figure", { scale: 0.82, opacity: 0, duration: 1.4, ease: "expo.out" }, 0.15)
        .from(".hero-stat", { opacity: 0, z: -200, rotationY: (i) => (i ? 35 : -35), transformPerspective: 900, duration: 1.1, stagger: 0.15 }, 0.7);
      all(".hero-stat strong").forEach(countUp);

    }
  });

  // Depth while the hero scrolls away (wide screens only, where text and globe sit side by side)
  mm.add("(prefers-reduced-motion: no-preference) and (min-width: 900px)", () => {
    if (!document.querySelector(".hero")) return;
    const st = () => ({ trigger: ".hero", start: "top top", end: "bottom top", scrub: true });
    gsap.to(".hero-grid > div:first-child", { yPercent: -10, opacity: 0.4, ease: "none", scrollTrigger: st() });
    gsap.to(".hero-stat.s2", { y: -60, ease: "none", scrollTrigger: st() });
    gsap.to(".hero-stat.s1", { y: -110, ease: "none", scrollTrigger: st() });
  });

  mm.add("(prefers-reduced-motion: no-preference)", () => {

    // Page titles on inner pages
    const heads = all(".page-head h1, .discover-head h1, .page-body > h1");
    if (heads.length) {
      gsap.from(heads, { y: 30, opacity: 0, rotationX: -35, transformPerspective: 800, transformOrigin: "50% 100%", duration: 0.9, ease: "power3.out" });
    }

    // Section reveals: grids stagger their children in 3D, other blocks rise and un-tilt
    all(".reveal").forEach((el) => {
      const kids = el.matches(GRIDS) ? Array.from(el.children) : [];
      gsap.from(kids.length ? kids : el, {
        y: 46, opacity: 0, rotationX: -18, transformPerspective: 1000, transformOrigin: "50% 0%",
        duration: 0.9, ease: "power3.out", stagger: kids.length ? 0.08 : 0,
        clearProps: "opacity",
        scrollTrigger: { trigger: el, start: "top 88%", once: true },
      });
    });

    // Cards on listing and guide pages (not wrapped in .reveal)
    const loose = all(GRIDS.split(", ").map((g) => g + " > *").join(", ")).filter((c) => !c.closest(".reveal"));
    if (loose.length) {
      ScrollTrigger.batch(loose, {
        start: "top 92%", once: true,
        onEnter: (batch) => gsap.from(batch, {
          y: 40, opacity: 0, rotationX: -16, transformPerspective: 1000, transformOrigin: "50% 0%",
          duration: 0.8, ease: "power3.out", stagger: 0.07, clearProps: "opacity",
        }),
      });
    }

    // Guide cover drifts inside its frame
    all(".guide-hero").forEach((img) => gsap.fromTo(img, { scale: 1.08, yPercent: -3 }, {
      scale: 1, yPercent: 3, ease: "none",
      scrollTrigger: { trigger: img, start: "top bottom", end: "bottom top", scrub: true },
    }));

    // 3D tilt for mouse users
    if (window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
      all(".card, .guide-card, .tile, .hero-stat").forEach(tilt);
    }
  });

  mm.add("(prefers-reduced-motion: reduce)", () => {
    // Tier 2: a short fade so content doesn't pop in, with no movement or depth.
    const els = all(".hero h1, .hero .lede, .hero .search-panel");
    if (els.length) gsap.from(els, { opacity: 0, duration: 0.25, stagger: 0.05 });
  });

  window.addEventListener("load", () => ScrollTrigger.refresh());
});
