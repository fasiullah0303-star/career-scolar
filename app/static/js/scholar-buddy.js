/* Scholar Buddy 2.0: the companion's behaviour engine, dragging, speech bubble and Buddy Playground. Plain JavaScript, no dependencies.
   Entertainment only: clicking the Buddy follows the link to the existing Scholar AI page; nothing here talks to any AI service or reads any student data.
   The animations themselves live in scholar-buddy-fx.js, which is loaded on demand.
   Reads/writes only: localStorage "cs_buddy" (position, hidden flag, Quiet Mode) and sessionStorage "cs_buddy_seen" (welcome shown this visit).
   Engine parts: Situation Detector (the event listeners), Decision Engine (request: priority, cooldowns, no repeats), Mood Controller + Animation Controller (the fx file). */
(function () {
  "use strict";
  var root = document.querySelector("[data-sb]");
  if (!root) return;
  var link = root.querySelector("[data-sb-open]"), bubble = root.querySelector("[data-sb-bubble]"), minBtn = root.querySelector("[data-sb-min]");
  var funBtn = root.querySelector("[data-sb-fun]"), menu = root.querySelector("[data-sb-menu]"), quietBtn = root.querySelector("[data-sb-quiet]"), sleepT = root.querySelector("[data-sb-sleep-t]");
  var restore = document.querySelector("[data-sb-restore]");
  var KEY = "cs_buddy", SEEN = "cs_buddy_seen";
  var mqReduce = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
  var reduce = !!(mqReduce && mqReduce.matches);
  var small = window.matchMedia ? window.matchMedia("(max-width: 720px), (pointer: coarse)") : { matches: false };
  var MESSAGES = ["Hey! Welcome to Scholar Career! \uD83D\uDC4B", "Looking for your next scholarship?", "Need help finding university opportunities?",
    "Let's discover opportunities for your future!", "I'm here whenever you need help!"];
  var T = { bubble: 0, auto: 0, idle: 0, sleep: 0, think: 0 };
  var saved = load(), lastCel = 0, hiddenAt = 0, lastAct = Date.now();
  var idleDone = false, dragging = false, moved = false, playing = false, asleep = false, curPri = 0, token = 0, longHit = false, longTimer = 0, menuOpen = false;

  function load() { try { var v = JSON.parse(localStorage.getItem(KEY) || "{}"); return v && typeof v === "object" ? v : {}; } catch (e) { return {}; } }
  function store() { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) { /* storage unavailable */ } }
  function seen(v) { try { if (v === undefined) return sessionStorage.getItem(SEEN); sessionStorage.setItem(SEEN, v); } catch (e) { return null; } }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function visible(n) { return !!n && !n.hidden && n.getClientRects().length > 0; }

  /* ---------- animation loader (the animations are only downloaded when the Buddy first needs them) ---------- */
  var fx = null, loading = false, queue = [];
  function withFx(cb) {
    if (window.CSBuddyFX) { fx = window.CSBuddyFX; fx.setReduced(reduce); cb(fx); return; }
    queue.push(cb);
    if (loading) return;
    loading = true;
    var s = document.createElement("script"); s.src = root.getAttribute("data-fx"); s.async = true;
    s.onload = function () { loading = false; fx = window.CSBuddyFX; var q = queue.splice(0); if (fx) { fx.setReduced(reduce); q.forEach(function (f) { f(fx); }); } };
    s.onerror = function () { loading = false; queue.length = 0; };
    document.head.appendChild(s);
  }

  /* ---------- Decision Engine ---------- */
  var PRI = { user: 4, context: 3, reactive: 2, auto: 1 };
  var CD = { happy: 20, sleepy: 180, dancing: 90, crazy: 120, shy: 90, angry: 180, surprised: 15, curious: 30, excited: 60, bored: 120, glass: 540, peekaboo: 90, edgewalk: 600, fall: 600,
    ball: 300, examine: 300, throw: 300, floatobj: 300, stretch: 120, hands: 180, adjust: 90, poses: 180, spin: 60, magic: 300, sit: 420, explorer: 600 };
  var AUTO = { curious: 3, happy: 2, stretch: 2, bored: 2, hands: 1.5, adjust: 1.5, spin: 1, poses: 1, magic: .7, ball: .8, examine: .8, throw: .6, floatobj: .6, dancing: .8, peekaboo: .5, shy: .3, sit: .5, explorer: .4, glass: .25, edgewalk: .3, fall: .15 };
  var HEAVY = { glass: 1, edgewalk: 1, fall: 1, sit: 1, explorer: 1, peekaboo: 1, dancing: 1 };      // long or wide movements: not started on their own on a phone
  var EDGE = { glass: 0, peekaboo: 1, edgewalk: 1, fall: 1, sit: 1, explorer: 1 };
  var last = {}, recent = [];

  /* ask for an animation; returns true if it will play. pri: user > context > reactive > auto */
  function request(id, pri, o) {
    o = o || {};
    if (root.hidden || (dragging && !o.drag) || (document.hidden && pri !== "user")) return false;
    var p = PRI[pri], now = Date.now();
    if (!o.force && now - (last[id] || 0) < (CD[id] || 30) * 1000) return false;
    if (playing && curPri >= p && !o.force) return false;
    if (asleep && p < 3) return false;
    last[id] = now; recent.push(id); if (recent.length > 4) recent.shift();
    var my = ++token; playing = true; curPri = p; asleep = false; syncSleep();
    clearLook(); hideBubble();
    withFx(function (f) {
      if (my !== token) return;
      f.play(id).then(function (ok) {
        if (my !== token) return;
        playing = false; curPri = 0;
        if (!ok && o.explain) say("Reduced motion is on, so I'm staying still.", 3000);
        armTimers();
      });
    });
    return true;
  }
  function stopAll() { token++; playing = false; curPri = 0; if (window.CSBuddyFX) window.CSBuddyFX.stop(); }
  function autoPool() {
    var g = root.getBoundingClientRect(), nearEdge = window.innerHeight - g.bottom < 320;
    return Object.keys(AUTO).filter(function (id) {
      if (recent.slice(-3).indexOf(id) >= 0) return false;
      if (Date.now() - (last[id] || 0) < (CD[id] || 30) * 1000) return false;
      if (small.matches && HEAVY[id]) return false;
      if (EDGE[id] && !nearEdge) return false;
      return true;
    });
  }
  function autoTick() {
    T.auto = 0;
    var act = document.activeElement, typing = act && /^(INPUT|TEXTAREA|SELECT)$/.test(act.tagName);
    var calm = saved.quiet || reduce || document.hidden || root.hidden || playing || asleep || dragging || menuOpen || typing || Date.now() - lastAct < 2500;
    if (!calm && Math.random() > .5) {                                        // half of the time it simply does nothing: stillness is the default
      var pool = autoPool(), tot = pool.reduce(function (s, a) { return s + AUTO[a]; }, 0), x = Math.random() * tot, ch = pool[0];
      for (var i = 0; i < pool.length; i++) { x -= AUTO[pool[i]]; if (x <= 0) { ch = pool[i]; break; } }
      if (ch) request(ch, "auto");
    }
    armTimers();
  }
  function armTimers() {
    window.clearTimeout(T.auto); window.clearTimeout(T.idle); window.clearTimeout(T.sleep);
    if (document.hidden || root.hidden) return;
    var since = Date.now() - lastAct;                                       // idle and sleep are counted from the user's last activity, not from the last animation
    T.auto = window.setTimeout(autoTick, (small.matches ? 45000 : 30000) + Math.random() * 30000);        // a check every 30 to 60 s (45 to 75 s on a phone)
    if (!idleDone) T.idle = window.setTimeout(function () { idleDone = true; if (!saved.quiet && !reduce && !playing && !asleep && !dragging && !menuOpen) request(pick(["bored", "stretch"]), "auto"); }, Math.max(200, 30000 - since));
    T.sleep = window.setTimeout(function () { if (!playing && !asleep && !dragging && !menuOpen) goSleep(); }, Math.max(200, 60000 - since));
  }
  function clearTimers() { window.clearTimeout(T.auto); window.clearTimeout(T.idle); window.clearTimeout(T.sleep); window.clearTimeout(T.think); }

  /* ---------- sleeping ---------- */
  function syncSleep() { if (sleepT) sleepT.textContent = asleep ? "Wake Up" : "Sleep"; }
  function goSleep() {
    if (root.hidden) return; stopAll(); asleep = true; syncSleep(); hideBubble();
    withFx(function (f) { if (asleep) f.hold("sleeping"); });
  }
  function wakeUp(quiet) {
    if (!asleep) return; asleep = false; syncSleep(); stopAll();
    if (!quiet && !reduce) request("stretch", "reactive", { force: true });
  }
  function activity() {
    var n = Date.now(); if (n - lastAct < 800 && !asleep) return;
    lastAct = n; idleDone = false; if (asleep) wakeUp(); else if (!playing) armTimers();
  }

  /* ---------- speech bubble ---------- */
  function say(text, ms) {
    window.clearTimeout(T.bubble); bubble.textContent = text; bubble.hidden = false; root.classList.add("sb-speaking");
    T.bubble = window.setTimeout(hideBubble, ms || 5000);
  }
  function hideBubble() { window.clearTimeout(T.bubble); bubble.hidden = true; root.classList.remove("sb-speaking"); }
  function welcome() {
    if (seen() || saved.hidden || document.hidden) return;
    seen("1");
    var last0 = parseInt(saved.msg, 10); if (isNaN(last0)) last0 = -1;
    var i; do { i = Math.floor(Math.random() * MESSAGES.length); } while (i === last0 && MESSAGES.length > 1);
    saved.msg = i; store();
    request("happy", "context", { force: true }); say(MESSAGES[i], 5000);
  }

  /* ---------- position: stored as a share of the free space so a resize keeps it sensible ---------- */
  function size() { return { w: root.offsetWidth, h: root.offsetHeight }; }
  function barTop() { var bar = document.querySelector(".dc-bottom"); return visible(bar) && window.getComputedStyle(bar).position === "fixed" ? bar.getBoundingClientRect().top : window.innerHeight; }
  function clamp(x, y) {
    var s = size(), floor = Math.min(window.innerHeight - s.h - 4, barTop() - s.h - 10);          // never sits on the phone's bottom bar
    return { x: Math.max(4, Math.min(window.innerWidth - s.w - 4, x)), y: Math.max(4, Math.min(Math.max(4, floor), y)) };
  }
  function place(x, y) {
    var c = clamp(x, y);
    root.style.setProperty("--sb-lift", "0px");
    root.style.left = c.x + "px"; root.style.top = c.y + "px"; root.style.right = "auto"; root.style.bottom = "auto";
    root.classList.toggle("sb-right", c.x > window.innerWidth / 2 - size().w / 2);
    root.classList.toggle("sb-top", c.y < 190);
    return c;
  }
  function applySaved() {
    if (typeof saved.fx === "number" && typeof saved.fy === "number") {
      var s = size(); place(saved.fx * Math.max(1, window.innerWidth - s.w), saved.fy * Math.max(1, window.innerHeight - s.h));
    } else { root.style.left = root.style.top = ""; root.style.right = root.style.bottom = ""; root.classList.remove("sb-right", "sb-top"); lift(); }
  }
  function remember() {
    var r = root.getBoundingClientRect(), s = size();
    saved.fx = r.left / Math.max(1, window.innerWidth - s.w); saved.fy = r.top / Math.max(1, window.innerHeight - s.h); store();
  }
  /* at the default spot the buddy rises above the cookie banner and the Discover bottom bar instead of covering them */
  var cookie = document.querySelector("[data-cookie-bar]");
  function lift() {
    if (root.style.left) return;
    var cur = parseFloat(root.style.getPropertyValue("--sb-lift")) || 0, r = root.getBoundingClientRect(), nb = r.bottom + cur, need = 0;
    [cookie, document.querySelector(".dc-bottom")].forEach(function (n) {
      if (!visible(n) || window.getComputedStyle(n).position !== "fixed") return;
      var c = n.getBoundingClientRect();
      if (c.left < r.right && c.right > r.left && c.top < nb) need = Math.max(need, nb - c.top + 12);
    });
    root.style.setProperty("--sb-lift", need + "px");
  }

  /* ---------- dragging: pointer events (mouse, pen, touch); a move under 6px is a click ---------- */
  var drag = null, drags = [], rev = { sx: 0, n: 0, t: 0, lx: 0 };
  link.addEventListener("pointerdown", function (e) {
    if (e.button && e.button !== 0) return;
    var r = root.getBoundingClientRect();
    drag = { id: e.pointerId, sx: e.clientX, sy: e.clientY, ox: r.left, oy: r.top }; moved = false; longHit = false; rev = { sx: 0, n: 0, t: 0, lx: e.clientX };
    if (e.pointerType === "touch") root.classList.add("sb-touch");
    try { link.setPointerCapture(e.pointerId); } catch (err) { /* not capturable */ }
    window.clearTimeout(longTimer);                                         // optional shortcut: press and hold opens the Playground; the sparkle button is the main way
    longTimer = window.setTimeout(function () { if (drag && !moved) { longHit = true; setMenu(true); } }, 750);
    activity();
  });
  link.addEventListener("pointermove", function (e) {
    if (!drag || e.pointerId !== drag.id) return;
    var dx = e.clientX - drag.sx, dy = e.clientY - drag.sy;
    if (!moved && Math.abs(dx) + Math.abs(dy) < 6) return;
    if (!moved) {
      moved = true; dragging = true; window.clearTimeout(longTimer); root.classList.add("sb-drag"); hideBubble(); setMenu(false); stopAll(); asleep = false; syncSleep();
      var n = Date.now(); drags = drags.filter(function (t) { return n - t < 10000; }); drags.push(n);
      request("surprised", "user", { drag: true });
    }
    e.preventDefault(); place(drag.ox + dx, drag.oy + dy);
    var step = e.clientX - rev.lx;                                          // a quick back-and-forth shake makes it dizzy
    if (Math.abs(step) > 6) { var sg = step > 0 ? 1 : -1; if (rev.sx && sg !== rev.sx) { var t = Date.now(); rev.n = t - rev.t < 1200 ? rev.n + 1 : 1; rev.t = t; } rev.sx = sg; rev.lx = e.clientX; }
  });
  function endDrag(e) {
    if (!drag || (e && e.pointerId !== drag.id)) return;
    window.clearTimeout(longTimer);
    try { link.releasePointerCapture(drag.id); } catch (err) { /* already released */ }
    drag = null;
    if (moved) {
      remember();
      var shook = rev.n >= 4, third = drags.length >= 3;
      window.setTimeout(function () {
        root.classList.remove("sb-drag"); moved = false; dragging = false; armTimers();
        if (shook) request("crazy", "user", { force: true }); else if (third) { drags.length = 0; request("angry", "user"); } else request("adjust", "user");
      }, 0);
    }
  }
  link.addEventListener("pointerup", endDrag); link.addEventListener("pointercancel", endDrag);
  link.addEventListener("click", function (e) {
    if (moved || dragging || longHit) { e.preventDefault(); longHit = false; return; }
    request("happy", "user", { force: true });                              // a real click follows the link to Scholar AI
  });
  link.addEventListener("dragstart", function (e) { e.preventDefault(); });
  link.addEventListener("keydown", function (e) {                          // keyboard users can move it with Shift + arrow keys
    var d = { ArrowLeft: [-24, 0], ArrowRight: [24, 0], ArrowUp: [0, -24], ArrowDown: [0, 24] }[e.key];
    if (!d || !e.shiftKey) return;
    e.preventDefault(); var r = root.getBoundingClientRect(); place(r.left + d[0], r.top + d[1]); remember();
  });

  /* ---------- hide / restore ---------- */
  function setHidden(h) {
    saved.hidden = !!h; store(); root.hidden = !!h; restore.hidden = !h;
    if (h) { hideBubble(); setMenu(false); stopAll(); asleep = false; clearTimers(); restore.focus(); } else { applySaved(); activity(); armTimers(); link.focus(); }
  }
  minBtn.addEventListener("click", function () { setHidden(true); });
  restore.addEventListener("click", function () { setHidden(false); });

  /* ---------- Buddy Playground (opened by the sparkle button; tapping the Buddy itself always opens Scholar AI) ---------- */
  var OBJECTS = ["ball", "examine", "throw", "floatobj"], MOODS = ["happy", "sleepy", "dancing", "crazy", "shy", "angry", "surprised", "curious", "excited", "bored"];
  var SURPRISE = ["glass", "peekaboo", "edgewalk", "fall", "magic", "spin", "poses", "sit", "explorer", "dancing", "ball", "examine", "throw", "floatobj", "hands"];
  function go(id) { if (asleep) { asleep = false; syncSleep(); stopAll(); } request(id, "user", { force: true, explain: true }); }
  var ACT = {
    surprise: function () { go(pick(SURPRISE.filter(function (i) { return i !== recent.slice(-1)[0]; }))); },
    peekaboo: function () { go("peekaboo"); }, magic: function () { go("magic"); }, dance: function () { go("dancing"); }, pose: function () { go("poses"); },
    object: function () { go(pick(OBJECTS)); }, sit: function () { go("sit"); }, explorer: function () { go("explorer"); },
    roulette: function () { go(pick(MOODS.filter(function (m) { return recent.slice(-1)[0] !== m; }))); },
    sleep: function () { if (asleep) wakeUp(); else goSleep(); }
  };
  function setMenu(open) {
    if (open === menuOpen) return;
    menuOpen = open; menu.hidden = !open; funBtn.setAttribute("aria-expanded", open ? "true" : "false"); root.classList.toggle("sb-menu-open", open);
    if (open) { hideBubble(); window.clearTimeout(T.auto); var first = menu.querySelector("button"); if (first && !longHit) first.focus({ preventScroll: true }); } else armTimers();
  }
  funBtn.addEventListener("click", function () { setMenu(!menuOpen); if (menuOpen) activity(); });
  menu.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest("[data-sb-act]") : null;
    if (!b) return;
    var a = ACT[b.getAttribute("data-sb-act")]; setMenu(false); funBtn.focus({ preventScroll: true }); if (a) a();
  });
  function setQuiet(on) {
    saved.quiet = !!on; store(); quietBtn.setAttribute("aria-checked", on ? "true" : "false");
  }
  quietBtn.addEventListener("click", function () {
    setQuiet(!saved.quiet);
    if (saved.quiet) { if (playing && curPri === PRI.auto) stopAll(); say("Quiet Mode is on. I'll stay calm.", 2600); } else say("Quiet Mode is off.", 2000);
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && menuOpen) { setMenu(false); funBtn.focus({ preventScroll: true }); } });
  document.addEventListener("pointerdown", function (e) { if (menuOpen && !root.contains(e.target)) setMenu(false); });

  /* ---------- eyes follow the pointer, and a fast approach makes it duck ---------- */
  function clearLook() { root.style.setProperty("--sb-lx", "0px"); root.style.setProperty("--sb-ly", "0px"); }
  var lp = null;
  if (!reduce && window.matchMedia && window.matchMedia("(hover: hover)").matches) {
    document.addEventListener("pointermove", function (e) {
      if (root.hidden || playing || asleep || dragging) return;
      var r = root.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2, dx = e.clientX - cx, dy = e.clientY - cy, m = Math.max(1, Math.hypot(dx, dy));
      root.style.setProperty("--sb-lx", (dx / m * 5).toFixed(1) + "px"); root.style.setProperty("--sb-ly", (dy / m * 4).toFixed(1) + "px");
      var n = performance.now();
      if (lp && !saved.quiet && n - lp.t > 16) {                           // fast pointer heading straight for the Buddy
        var v = Math.hypot(e.clientX - lp.x, e.clientY - lp.y) / (n - lp.t) * 1000, closing = Math.hypot(lp.x - cx, lp.y - cy) - m > 20;
        if (v > 2400 && m < 240 && closing && Math.random() < .5) request("peekaboo", "reactive");
      }
      lp = { x: e.clientX, y: e.clientY, t: n };
    }, { passive: true });
  }
  link.addEventListener("pointerenter", function () { if (!window.CSBuddyFX) withFx(function () {}); });

  /* ---------- other scripts can ask for a mood: document.dispatchEvent(new CustomEvent("cs-buddy", { detail: "celebrate" })) ---------- */
  document.addEventListener("cs-buddy", function (e) {
    if (root.hidden) return;
    var d = e.detail;
    if (d === "thinking") { stopAll(); asleep = false; withFx(function (f) { f.hold("thinking"); }); window.clearTimeout(T.think); T.think = window.setTimeout(function () { if (!playing) stopAll(); }, 8000); }
    else if (d === "celebrate") { if (Date.now() - lastCel < 90000) return; lastCel = Date.now(); if (asleep) { asleep = false; syncSleep(); } request("excited", "context", { force: true }); say("Great news \u2014 I found matches for you!", 4000); }
    else if (d === "idle") stopAll();
    activity();
  });

  /* ---------- situation detector: activity, tab visibility, size changes ---------- */
  ["pointerdown", "pointermove", "keydown", "scroll", "touchstart", "wheel"].forEach(function (n) { window.addEventListener(n, activity, { passive: true }); });
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) { hiddenAt = Date.now(); clearTimers(); hideBubble(); setMenu(false); stopAll(); asleep = false; syncSleep(); return; }
    var away = Date.now() - hiddenAt; lastAct = Date.now(); idleDone = false; armTimers();
    if (away > 20000 && !root.hidden && !reduce) request(pick(["surprised", "happy"]), "reactive");
  });
  window.addEventListener("resize", function () { if (!root.hidden) { applySaved(); lift(); } });
  if (mqReduce) { var onRM = function () { reduce = mqReduce.matches; if (window.CSBuddyFX) window.CSBuddyFX.setReduced(reduce); if (reduce) stopAll(); }; if (mqReduce.addEventListener) mqReduce.addEventListener("change", onRM); }
  if (cookie) { lift(); if (window.MutationObserver) new MutationObserver(lift).observe(cookie, { attributes: true, attributeFilter: ["hidden"] }); }

  /* ---------- start ---------- */
  setQuiet(!!saved.quiet);
  if (saved.hidden) { root.hidden = true; restore.hidden = false; } else { applySaved(); window.setTimeout(welcome, 2400); armTimers(); }
})();
