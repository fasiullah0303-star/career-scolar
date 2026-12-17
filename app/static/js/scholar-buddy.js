/* Scholar Buddy: animation states, dragging, speech bubble. Plain JavaScript, no dependencies.
   Clicking opens the existing Scholar AI page (the link in the markup); nothing here talks to any AI service.
   Reads/writes only: localStorage "cs_buddy" (position and hidden flag) and sessionStorage "cs_buddy_seen" (welcome shown this visit). */
(function () {
  "use strict";
  var root = document.querySelector("[data-sb]");
  if (!root) return;
  var link = root.querySelector("[data-sb-open]"), bubble = root.querySelector("[data-sb-bubble]"), minBtn = root.querySelector("[data-sb-min]");
  var restore = document.querySelector("[data-sb-restore]");
  var KEY = "cs_buddy", SEEN = "cs_buddy_seen";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var MESSAGES = ["Hey! Welcome to Scholar Career! \uD83D\uDC4B", "Looking for your next scholarship?", "Need help finding university opportunities?",
    "Let's discover opportunities for your future!", "I'm here whenever you need help!"];
  var timers = { bubble: 0, idle: 0, sleep: 0, state: 0 };
  var lastCel = 0, state = "idle", busyUntil = 0, saved = load();

  function load() { try { var v = JSON.parse(localStorage.getItem(KEY) || "{}"); return v && typeof v === "object" ? v : {}; } catch (e) { return {}; } }
  function store() { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) { /* storage unavailable */ } }
  function seen(v) { try { if (v === undefined) return sessionStorage.getItem(SEEN); sessionStorage.setItem(SEEN, v); } catch (e) { return null; } }

  /* ---- states: idle is the base; welcome, thinking and celebration are not interrupted by random idle moves ---- */
  var PROTECTED = { welcome: 1, thinking: 1, celebration: 1 };
  function setState(name, ms) {
    window.clearTimeout(timers.state);
    state = name; root.setAttribute("data-state", name);
    busyUntil = PROTECTED[name] ? Date.now() + (ms || 2200) : 0;
    if (name !== "idle") timers.state = window.setTimeout(function () { state = "idle"; busyUntil = 0; root.setAttribute("data-state", "idle"); }, ms || 2200);
    if (name === "sleeping") window.clearTimeout(timers.state);
  }
  function busy() { return Date.now() < busyUntil || root.classList.contains("sb-drag") || state === "sleeping"; }
  function nextIdle() {
    window.clearTimeout(timers.idle);
    timers.idle = window.setTimeout(function () {
      if (!busy() && !document.hidden && !reduce) { var pick = ["happy", "curious", "welcome"]; setState(pick[Math.floor(Math.random() * pick.length)], 2000); }
      nextIdle();
    }, 8000 + Math.random() * 7000);                 // every 8 to 15 seconds
  }
  function armSleep() {
    window.clearTimeout(timers.sleep);
    timers.sleep = window.setTimeout(function () { if (!root.classList.contains("sb-drag") && !busy()) setState("sleeping"); }, 60000);
  }
  function wake() { if (state === "sleeping") setState("idle"); armSleep(); }

  /* ---- speech bubble ---- */
  function say(text, ms) {
    window.clearTimeout(timers.bubble);
    bubble.textContent = text; bubble.hidden = false; root.classList.add("sb-speaking");
    timers.bubble = window.setTimeout(hideBubble, ms || 5000);
  }
  function hideBubble() { bubble.hidden = true; root.classList.remove("sb-speaking"); }
  function welcome() {
    if (seen() || saved.hidden || document.hidden) return;
    seen("1");
    var last = parseInt(saved.msg, 10); if (isNaN(last)) last = -1;
    var i; do { i = Math.floor(Math.random() * MESSAGES.length); } while (i === last && MESSAGES.length > 1);
    saved.msg = i; store();
    setState("welcome", 2400); say(MESSAGES[i], 5000);
  }

  /* ---- position: stored as a share of the free space so a resize keeps it sensible ---- */
  function size() { return { w: root.offsetWidth, h: root.offsetHeight }; }
  function clamp(x, y) { var s = size(); return { x: Math.max(4, Math.min(window.innerWidth - s.w - 4, x)), y: Math.max(4, Math.min(window.innerHeight - s.h - 4, y)) }; }
  function place(x, y) {
    var c = clamp(x, y);
    root.style.setProperty("--sb-lift", "0px");
    root.style.left = c.x + "px"; root.style.top = c.y + "px"; root.style.right = "auto"; root.style.bottom = "auto";
    root.classList.toggle("sb-left", c.x < window.innerWidth / 2 - size().w / 2);
    root.classList.toggle("sb-top", c.y < 140);
    return c;
  }
  function applySaved() {
    if (typeof saved.fx === "number" && typeof saved.fy === "number") {
      var s = size(); place(saved.fx * Math.max(1, window.innerWidth - s.w), saved.fy * Math.max(1, window.innerHeight - s.h));
    } else { root.style.left = root.style.top = ""; root.style.right = root.style.bottom = ""; root.classList.remove("sb-left", "sb-top"); }
  }
  function remember() {
    var r = root.getBoundingClientRect(), s = size();
    saved.fx = r.left / Math.max(1, window.innerWidth - s.w); saved.fy = r.top / Math.max(1, window.innerHeight - s.h); store();
  }

  /* ---- dragging: pointer events (mouse, pen, touch); a move under 6px is a click ---- */
  var drag = null, moved = false;
  link.addEventListener("pointerdown", function (e) {
    if (e.button && e.button !== 0) return;
    var r = root.getBoundingClientRect();
    drag = { id: e.pointerId, sx: e.clientX, sy: e.clientY, ox: r.left, oy: r.top }; moved = false;
    if (e.pointerType === "touch") root.classList.add("sb-touch");
    try { link.setPointerCapture(e.pointerId); } catch (err) { /* not capturable */ }
    wake();
  });
  link.addEventListener("pointermove", function (e) {
    if (!drag || e.pointerId !== drag.id) return;
    var dx = e.clientX - drag.sx, dy = e.clientY - drag.sy;
    if (!moved && Math.abs(dx) + Math.abs(dy) < 6) return;
    if (!moved) { moved = true; root.classList.add("sb-drag"); hideBubble(); }
    e.preventDefault(); place(drag.ox + dx, drag.oy + dy);
  });
  function endDrag(e) {
    if (!drag || (e && e.pointerId !== drag.id)) return;
    try { link.releasePointerCapture(drag.id); } catch (err) { /* already released */ }
    drag = null;
    if (moved) { remember(); window.setTimeout(function () { root.classList.remove("sb-drag"); moved = false; }, 0); }
  }
  link.addEventListener("pointerup", endDrag); link.addEventListener("pointercancel", endDrag);
  link.addEventListener("click", function (e) { if (moved || root.classList.contains("sb-drag")) { e.preventDefault(); return; } setState("happy", 600); });   // a real click follows the link to Scholar AI
  link.addEventListener("dragstart", function (e) { e.preventDefault(); });
  link.addEventListener("keydown", function (e) {                       // keyboard users can move it with Shift + arrow keys
    var d = { ArrowLeft: [-24, 0], ArrowRight: [24, 0], ArrowUp: [0, -24], ArrowDown: [0, 24] }[e.key];
    if (!d || !e.shiftKey) return;
    e.preventDefault(); var r = root.getBoundingClientRect(); place(r.left + d[0], r.top + d[1]); remember();
  });

  /* ---- hide / restore ---- */
  function setHidden(h) {
    saved.hidden = !!h; store(); root.hidden = !!h; restore.hidden = !h;
    if (h) { hideBubble(); (restore).focus(); } else { applySaved(); wake(); link.focus(); }
  }
  minBtn.addEventListener("click", function () { setHidden(true); });
  restore.addEventListener("click", function () { setHidden(false); });

  /* ---- looks toward the pointer, listens on hover/focus ---- */
  if (!reduce && window.matchMedia && window.matchMedia("(hover: hover)").matches) {
    document.addEventListener("pointermove", function (e) {
      if (root.hidden || busy()) return;
      var r = root.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2), m = Math.max(1, Math.hypot(dx, dy));
      root.style.setProperty("--sb-lx", (dx / m * 2.5).toFixed(1) + "px"); root.style.setProperty("--sb-ly", (dy / m * 2).toFixed(1) + "px");
    }, { passive: true });
  }
  link.addEventListener("pointerenter", function () { if (!busy()) setState("listening", 1500); wake(); });
  link.addEventListener("focus", function () { if (!busy()) setState("listening", 1500); });

  /* ---- other scripts can ask for a mood: document.dispatchEvent(new CustomEvent("cs-buddy", { detail: "celebrate" })) ---- */
  document.addEventListener("cs-buddy", function (e) {
    if (root.hidden) return;
    var d = e.detail;
    if (d === "thinking") setState("thinking", 8000);
    else if (d === "celebrate") { if (Date.now() - lastCel < 90000) return; lastCel = Date.now(); setState("celebration", 2600); say("Great news \u2014 I found matches for you!", 4000); }
    else if (d === "idle") setState("idle");
    wake();
  });

  ["pointerdown", "keydown", "scroll", "touchstart"].forEach(function (n) { window.addEventListener(n, function () { if (state === "sleeping") wake(); }, { passive: true }); });
  window.addEventListener("resize", function () { if (!root.hidden) applySaved(); });

  /* ---- the cookie banner always wins: at the default spot the buddy sits above it until it is answered ---- */
  var cookie = document.querySelector("[data-cookie-bar]");
  function lift() {
    var up = 0;
    if (cookie && !cookie.hidden && !root.style.left) {            // only the default spot, and only if the banner really reaches under it
      var c = cookie.getBoundingClientRect(), s = size();
      if (window.innerWidth - 18 - s.w < c.right) up = cookie.offsetHeight + 12;
    }
    root.style.setProperty("--sb-lift", up + "px");
  }
  if (cookie) { lift(); if (window.MutationObserver) new MutationObserver(lift).observe(cookie, { attributes: true, attributeFilter: ["hidden"] }); window.addEventListener("resize", lift); }

  /* ---- start ---- */
  if (saved.hidden) { root.hidden = true; restore.hidden = false; } else { applySaved(); window.setTimeout(welcome, 1800); }
  if (!reduce) nextIdle();
  armSleep();
})();
