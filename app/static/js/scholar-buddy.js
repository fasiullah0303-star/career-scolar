/* Scholar Buddy 3.0: an event-based companion. A small Director watches meaningful moments (a visit, matches found, a save, a tracker change, a quiet pause)
   and picks a fitting animation by itself; scrolling, mouse moves and ordinary clicks never trigger anything. Also: dragging, speech bubble and the optional Buddy Playground. Plain JavaScript, no dependencies.
   Entertainment only: clicking the Buddy follows the link to the existing Scholar AI page; nothing here talks to any AI service or reads any student data.
   The animations themselves live in scholar-buddy-fx.js, which is loaded on demand.
   Reads/writes only: localStorage "cs_buddy" (position, hidden flag, Quiet Mode, time of the last visit) and sessionStorage "cs_buddy_seen" (welcome shown this visit) and
   "cs_buddy_s" (this tab's small reaction counters and cooldowns).
   Engine parts: Situation Detector (the event listeners), Decision Engine (request: priority, cooldowns, no repeats), Mood Controller + Animation Controller (the fx file). */
(function () {
  "use strict";
  var root = document.querySelector("[data-sb]");
  if (!root) return;
  var link = root.querySelector("[data-sb-open]"), bubble = root.querySelector("[data-sb-bubble]"), minBtn = root.querySelector("[data-sb-min]");
  var funBtn = root.querySelector("[data-sb-fun]"), menu = root.querySelector("[data-sb-menu]"), quietBtn = root.querySelector("[data-sb-quiet]"), sleepT = root.querySelector("[data-sb-sleep-t]");
  var restore = document.querySelector("[data-sb-restore]");
  var KEY = "cs_buddy", SEEN = "cs_buddy_seen", SES = "cs_buddy_s";
  var mqReduce = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
  var reduce = !!(mqReduce && mqReduce.matches);
  var small = window.matchMedia ? window.matchMedia("(max-width: 720px), (pointer: coarse)") : { matches: false };
  var T = { bubble: 0, auto: 0, idle: 0, rest: 0, sleep: 0, think: 0, pend: 0 };
  var saved = load(), hiddenAt = 0, lastAct = Date.now();
  var idleDone = false, restDone = false, pending = null, lastScroll = 0, lastType = 0, lastSel = 0, ambAt = 0, showAt = 0, idleFrom = 0, dragging = false, moved = false, playing = false, asleep = false, curPri = 0, token = 0, longHit = false, longTimer = 0, menuOpen = false;

  function load() { try { var v = JSON.parse(localStorage.getItem(KEY) || "{}"); return v && typeof v === "object" ? v : {}; } catch (e) { return {}; } }
  function store() { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) { /* storage unavailable */ } }
  var ses = (function () { try { var v = JSON.parse(sessionStorage.getItem(SES) || "{}"); v = v && typeof v === "object" ? v : {}; v.n = v.n || {}; v.l = v.l || {}; v.b = v.b || []; v.v = v.v || {}; return v; } catch (e) { return { n: {}, l: {}, b: [], v: {} }; } })();
  function keep() { try { sessionStorage.setItem(SES, JSON.stringify(ses)); } catch (e) { /* storage unavailable */ } }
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
  var PN = ["", "auto", "reactive", "context", "user"];
  var CD = { happy: 20, sleepy: 180, dancing: 90, crazy: 120, shy: 90, angry: 180, surprised: 15, curious: 30, excited: 60, bored: 120, glass: 540, peekaboo: 90, edgewalk: 600, fall: 600,
    ball: 300, examine: 300, throw: 300, floatobj: 300, stretch: 120, hands: 180, adjust: 90, poses: 180, spin: 60, magic: 300, sit: 420, explorer: 600 };
  /* how visible each animation is: 1 micro-gesture, 2 small, 3 big, 4 showpiece. On reading pages only tier 1 happens on its own. */
  var TIER = { look: 1, nod: 1, ponder: 1, wave: 2, thumbs: 2, cheer: 2, shrug: 2, alert: 2, hum: 2, happy: 2, curious: 2, hands: 2, adjust: 2, stretch: 2, settle: 2, surprised: 2, sleepy: 2, shy: 2, bored: 2,
    sit: 3, excited: 3, peekaboo: 3, magic: 3, spin: 3, poses: 3, dancing: 3, crazy: 3, angry: 3, clap: 4, glass: 4, edgewalk: 4, fall: 4 };
  /* what it does by itself while idle, per section (weights); sections never mix pools */
  var AMB = { home: { look: 3, hum: 2, happy: 1, stretch: 1, hands: 1 }, scholarships: { look: 3, hands: 2, curious: 2, adjust: 1, hum: 1 }, detail: { look: 4, ponder: 1, adjust: 1 },
    discover: { curious: 3, look: 2, hands: 1, hum: 1 }, saved: { happy: 2, look: 2, hum: 1 }, compare: { ponder: 2, look: 2, hands: 1 }, alerts: { look: 2, hum: 1, nod: 1 },
    guides: { look: 3, stretch: 1 }, notfound: { look: 2, shrug: 1 } };
  var READ = { detail: 1, guides: 1 };
  var SHOW = ["glass", "peekaboo", "magic", "edgewalk"];
  var HEAVY = { glass: 1, edgewalk: 1, peekaboo: 1 };
  var EDGE = { glass: 0, peekaboo: 1, edgewalk: 1 };
  var last = {}, recent = [];

  /* ask for an animation; returns true if it will play. pri: user > context > reactive > auto */
  function request(id, pri, o) {
    o = o || {};
    if (root.hidden || (dragging && !o.drag) || (document.hidden && pri !== "user")) return false;
    var p = PRI[pri], now = Date.now();
    if (!o.force && now - (last[id] || 0) < (CD[id] || 30) * 1000) return false;
    if (playing && curPri >= p && !o.force) return false;
    if (asleep && p < 3 && !o.force) return false;
    last[id] = now; recent.push(id); if (recent.length > 4) recent.shift();
    var my = ++token; playing = true; curPri = p; asleep = false; syncSleep();
    clearLook(); if (!o.keepBubble) hideBubble();
    root.setAttribute("data-state", id);                                    // visible at once, even while the animation file is still loading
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
  function stopAll() { token++; playing = false; curPri = 0; if (window.CSBuddyFX) window.CSBuddyFX.stop(); else root.setAttribute("data-state", "idle"); }

  /* ---------- the reaction table: every automatic reaction is one row ----------
     ev: the event  a: animations to choose from  p: 4 major, 3 direct feedback, 2 section, 1 ambient  cd: cooldown in seconds (-1 = once per tab session)  max: per tab session
     g: shared cooldown group  say: speech bubble (only for major moments; everything else is a face or a gesture)  dir: feedback to the visitor's own action (exempt from the attention budget)  amb: autonomous  ok: extra condition */
  var R = [
    { k: "welcome", ev: "visit", a: ["wave"], p: 4, cd: -1, say: "Welcome to Scholar Career!", dir: 1, ok: function (d) { return !d.back; } },
    { k: "welcomeBack", ev: "visit", a: ["wave", "happy"], p: 4, cd: -1, say: "Welcome back!", dir: 1, ok: function (d) { return !!d.back; } },
    { k: "pgDiscover", ev: "page", a: ["curious"], p: 2, cd: -1, ok: function (d) { return d.page === "discover"; } },
    { k: "pgScholarships", ev: "page", a: ["look"], p: 2, cd: -1, ok: function (d) { return d.page === "scholarships"; } },
    { k: "pgDetail", ev: "page", a: ["look"], p: 2, cd: 5, max: 2, ok: function (d) { return d.page === "detail"; } },
    { k: "pgCompare", ev: "page", a: ["ponder"], p: 2, cd: -1, ok: function (d) { return d.page === "compare"; } },
    { k: "pgSavedFull", ev: "page", a: ["happy"], p: 2, cd: -1, ok: function (d) { return d.page === "saved" && d.full; } },
    { k: "pgSavedEmpty", ev: "page", a: ["look"], p: 2, cd: -1, ok: function (d) { return d.page === "saved" && !d.full; } },
    { k: "pgAlerts", ev: "page", a: ["nod"], p: 2, cd: -1, ok: function (d) { return d.page === "alerts"; } },
    { k: "pg404", ev: "page", a: ["shrug"], p: 2, cd: 30, max: 2, say: "This page wandered off.", ok: function (d) { return d.page === "notfound"; } },
    { k: "article", ev: "article50", a: ["settle"], p: 1, cd: 0 },
    { k: "matchesFirst", ev: "matches", a: ["excited"], p: 4, cd: 90, say: "Great news \u2014 I found matches for you!", dir: 1, ok: function (d) { return d.n > 0 && ses.runs === 1; } },
    { k: "matchesMore", ev: "matches", a: ["cheer"], p: 3, cd: 60, say: "New opportunities for you!", dir: 1, ok: function (d) { return d.n > d.prev && ses.runs > 1; } },
    { k: "zero", ev: "search", a: ["shrug"], p: 2, cd: 120, max: 2, dir: 1, ok: function (d) { return d.count === 0; } },
    { k: "eligYes", g: "elig", ev: "elig", a: ["thumbs"], p: 3, cd: 30, dir: 1, ok: function (d) { return d.status === "eligible" || d.status === "likely_match"; } },
    { k: "eligVerify", g: "elig", ev: "elig", a: ["ponder"], p: 3, cd: 30, dir: 1, ok: function (d) { return d.status === "needs_verification" || d.status === "insufficient_information"; } },
    { k: "eligNo", g: "elig", ev: "elig", a: ["nod"], p: 3, cd: 30, dir: 1, ok: function (d) { return d.status === "not_eligible"; } },
    { k: "profile", ev: "profile", a: ["nod"], p: 3, cd: 20, dir: 1, ok: function (d) { return d.pct < 100; } },
    { k: "profileFull", ev: "profile", a: ["cheer"], p: 3, cd: -1, dir: 1, ok: function (d) { return d.pct >= 100; } },
    { k: "deadline", ev: "deadline", a: ["alert"], p: 3, cd: 60, max: 2, say: "This one closes soon.", dir: 1 },
    { k: "save", ev: "save", a: ["thumbs"], p: 3, cd: 20, dir: 1, ok: function (d) { return d.n !== 5; } },
    { k: "save5", ev: "save", a: ["cheer"], p: 3, cd: -1, dir: 1, ok: function (d) { return d.n === 5; } },
    { k: "compare", ev: "compare", a: ["nod"], p: 2, cd: 15, dir: 1, ok: function (d) { return d.n !== 2; } },
    { k: "compare2", ev: "compare", a: ["ponder"], p: 3, cd: -1, dir: 1, ok: function (d) { return d.n === 2; } },
    { k: "remind", ev: "remind", a: ["thumbs"], p: 3, cd: 20, dir: 1 },
    { k: "calendar", ev: "calendar", a: ["nod"], p: 2, cd: 20, dir: 1 },
    { k: "apply", ev: "apply", a: ["wave"], p: 3, cd: 60, dir: 1 },
    { k: "appPrep", g: "app", ev: "appstatus", a: ["nod"], p: 3, cd: 10, dir: 1, ok: function (d) { return d.st === "Preparing"; } },
    { k: "appSub", g: "app", ev: "appstatus", a: ["cheer"], p: 3, cd: 10, dir: 1, ok: function (d) { return d.st === "Submitted"; } },
    { k: "appReview", g: "app", ev: "appstatus", a: ["ponder"], p: 3, cd: 10, dir: 1, ok: function (d) { return d.st === "Under review"; } },
    { k: "appYes", g: "app", ev: "appstatus", a: ["clap"], p: 4, cd: 10, say: "Congratulations!", dir: 1, ok: function (d) { return d.st === "Accepted"; } },
    { k: "appNo", g: "app", ev: "appstatus", a: ["nod"], p: 3, cd: 10, say: "Keep going. Every application counts.", dir: 1, ok: function (d) { return d.st === "Rejected"; } },
    { k: "sub", ev: "subscribe", a: ["thumbs"], p: 3, cd: 60, dir: 1 },
    { k: "copy", ev: "copy", a: ["nod"], p: 2, cd: 30, dir: 1 },
    { k: "palette", ev: "palette", a: ["look"], p: 2, cd: -1 },
    { k: "error", ev: "error", a: ["shrug"], p: 3, cd: 60, dir: 1 },
    { k: "tabShort", ev: "tabReturn", a: ["happy"], p: 2, cd: 60, ok: function (d) { return d.away >= 120 && d.away < 300; } },
    { k: "tabLong", ev: "tabReturn", a: ["surprised"], p: 3, cd: 120, say: "Welcome back!", ok: function (d) { return d.away >= 300; } },
    { k: "wake", ev: "wake", a: ["stretch"], p: 3, cd: 30, dir: 1, ok: function (d) { return d.idle < 300; } },
    { k: "wakeLong", ev: "wake", a: ["surprised"], p: 3, cd: 30, dir: 1, ok: function (d) { return d.idle >= 300; } },
    { k: "idleRest", ev: "idleRest", a: ["stretch", "sit"], p: 1, cd: 600, amb: 1 },
    { k: "idle30", ev: "idle30", a: "AMB", p: 1, cd: 0, amb: 1 },
    { k: "ambient", ev: "ambient", a: "AMB", p: 1, cd: 0, amb: 1 },
    { k: "show", ev: "showpiece", a: SHOW, p: 1, cd: 0, amb: 1 }
  ];

  /* ---------- Situation Detector: where we are, and whether this is a calm moment ---------- */
  function pageType() {
    var p = location.pathname.replace(/\/+$/, "") || "/";
    if (document.querySelector(".error-page .code") && /404/.test(document.querySelector(".error-page .code").textContent)) return "notfound";
    if (p === "/") return "home";
    if (/^\/scholarship-matcher\/(discover\/\d+|scholarship\/\d+)$/.test(p) || /^\/(scholarships|jobs|internships)\/[^/]+$/.test(p) && !/\/(country|degree)\//.test(p)) return "detail";
    if (/\/discover\/saved$/.test(p) || p === "/saved") return "saved";
    if (/\/discover\/compare$/.test(p) || /^\/compare/.test(p)) return "compare";
    if (/\/discover\/alerts$/.test(p)) return "alerts";
    if (/^\/scholarship-matcher(\/discover(\/profile)?)?$/.test(p)) return "discover";
    if (/^\/guides\/[^/]+/.test(p)) return "guides";
    if (/^\/(scholarships|jobs|internships)/.test(p)) return "scholarships";
    return "home";
  }
  var page = pageType();
  function typingNow() { var a = document.activeElement; return !!a && (a.tagName === "TEXTAREA" || a.isContentEditable || (a.tagName === "INPUT" && !/^(checkbox|radio|button|submit|range)$/.test(a.type))) && Date.now() - lastType < 4000; }
  function calm() {
    var n = Date.now(), sel = window.getSelection ? String(window.getSelection()) : "";
    return n - lastScroll > 2500 && !typingNow() && !(sel && n - lastSel < 6000) && !menuOpen && !dragging && !document.querySelector("dialog[open]");
  }
  function tierOf(id) { return TIER[id] || 2; }
  function chooseAmb(maxTier) {
    var w = AMB[page] || AMB.home, now = Date.now();
    var pool = Object.keys(w).filter(function (id) {
      return recent.slice(-3).indexOf(id) < 0 && tierOf(id) <= maxTier && now - (last[id] || 0) > 60000 && (!window.CSBuddyFX || window.CSBuddyFX.has(id));
    });
    var tot = pool.reduce(function (s, a) { return s + w[a]; }, 0), x = Math.random() * tot;
    for (var i = 0; i < pool.length; i++) { x -= w[pool[i]]; if (x <= 0) return pool[i]; }
    return pool[0] || null;
  }
  function chooseShow() {
    var g = root.getBoundingClientRect(), nearEdge = window.innerHeight - g.bottom < 320, now = Date.now();
    var pool = SHOW.filter(function (id) { return recent.slice(-3).indexOf(id) < 0 && now - (last[id] || 0) > (CD[id] || 30) * 1000 && !(small.matches && HEAVY[id]) && (!EDGE[id] || nearEdge); });
    return pool.length ? pick(pool) : null;
  }

  /* ---------- Director: event -> gates -> animation ----------
     gates, in order: tab hidden, asleep, Quiet Mode, cooldown, session cap, ambient spacing, attention budget (3 unprompted reactions per 5 minutes), busy, reading guard */
  var BUDGET = 3, WINDOW = 300000;
  function direct(ev, d, o) {
    o = o || {}; d = d || {};
    if (root.hidden || dragging || menuOpen) return false;
    var rs = R.filter(function (r) { return r.ev === ev && (!r.ok || r.ok(d)); });
    if (!rs.length) return false;
    var r = rs[0], now = Date.now();
    if (document.hidden && ev !== "tabReturn") return false;
    if (asleep && r.p < 3 && ev !== "wake") return false;
    if (saved.quiet && (r.amb || (!r.dir && r.p < 3))) return false;
    if (r.amb && reduce) return false;
    var ck = r.g || r.k, n = ses.n[r.k] || 0, since = now - (ses.l[ck] || 0);
    if (!o.force && (r.cd < 0 ? n > 0 : since < r.cd * 1000)) return false;
    if (!o.force && n >= (r.max || 99)) return false;
    if (!o.force && r.k === "ambient" && now - (ses.la || 0) < 180000) return false;
    if (!o.force && r.k === "show" && (now - (ses.ls || 0) < 900000 || READ[page] || small.matches)) return false;
    var anim;
    if (r.a === "AMB") anim = chooseAmb(READ[page] ? 1 : 2);
    else if (r.k === "show") anim = chooseShow();
    else { var c = r.a.filter(function (a) { return a !== recent[recent.length - 1] && (!window.CSBuddyFX || window.CSBuddyFX.has(a)); }); anim = pick(c.length ? c : r.a); }
    if (!anim) return false;
    ses.b = ses.b.filter(function (t) { return now - t < WINDOW; });
    if (!o.force && !r.dir && r.p >= 2 && ses.b.length >= BUDGET) return false;
    if (!o.force && r.amb && ses.b.length >= 2) return false;
    if (!o.force && playing && curPri >= r.p) return false;
    if (tierOf(anim) >= 2 && !calm() && !o.force) {                         // never act over someone who is reading or typing; important moments wait a few seconds
      if (r.p >= 3 && !o.retry) { pending = { ev: ev, d: d, at: Date.now(), o: { retry: 1 } }; pollPending(); }
      return false;
    }
    ses.l[ck] = now; ses.l[r.k] = now; ses.n[r.k] = n + 1;
    if (r.amb) { if (r.k === "ambient") ses.la = now; if (r.k === "show") ses.ls = now; }
    if (!r.dir && r.p >= 2) ses.b.push(now);
    pending = null; keep();
    if (asleep) { asleep = false; syncSleep(); }
    var speak = !!r.say && !typingNow() && !document.hidden;
    request(anim, PN[r.p], { force: true, keepBubble: speak });
    if (speak) say(r.say, ev === "matches" ? 4200 : 3600);
    return true;
  }
  function pollPending() {
    window.clearTimeout(T.pend);
    if (!pending) return;
    if (Date.now() - pending.at > 8000) { pending = null; return; }
    if (calm() && !document.hidden) { var q = pending; pending = null; direct(q.ev, q.d, q.o); return; }
    T.pend = window.setTimeout(pollPending, 500);
  }
  /* events carry only small facts (counts, a status name); preprocessing keeps the session counters */
  function fire(ev, d) {
    d = d || {};
    if (ev === "matches") { ses.runs = (ses.runs || 0) + 1; d.prev = ses.prev || 0; ses.prev = d.n; keep(); }
    if (ev === "search" && d.count !== 0) return;
    direct(ev, d);
  }
  function idleFor() { return Date.now() - lastAct; }
  function autoTick() {
    T.auto = 0;
    if (!asleep && !playing && !saved.quiet && !reduce && !document.hidden) {
      if (Math.random() > .5) {                                             // half of the checks simply do nothing: stillness is the default
        if (idleFor() >= 90000 && Math.random() < .35 && direct("showpiece")) { /* a rare showpiece */ } else direct("ambient");
      }
    }
    armTimers();
  }
  function armTimers() {
    window.clearTimeout(T.auto); window.clearTimeout(T.idle); window.clearTimeout(T.rest); window.clearTimeout(T.sleep);
    if (document.hidden || root.hidden) return;
    var since = Date.now() - lastAct;                                       // idle and sleep are counted from the user's last activity, not from the last animation
    T.auto = window.setTimeout(autoTick, (small.matches ? 60000 : 40000) + Math.random() * 40000);        // a check every 40 to 80 s (60 to 100 s on a phone)
    if (!idleDone) T.idle = window.setTimeout(function () { idleDone = true; if (!playing && !asleep) direct("idle30"); }, Math.max(200, 30000 - since));
    if (!restDone) T.rest = window.setTimeout(function () {                // a stretch or a sit now and then, only when nobody is reading
      restDone = true; if (!playing && !asleep && !READ[page] && Math.random() > .5) direct("idleRest");
    }, Math.max(200, 45000 - since));
    T.sleep = window.setTimeout(function () { if (!playing && !asleep && !dragging && !menuOpen) goSleep(); }, Math.max(200, 60000 - since));
  }
  function clearTimers() { window.clearTimeout(T.auto); window.clearTimeout(T.idle); window.clearTimeout(T.rest); window.clearTimeout(T.sleep); window.clearTimeout(T.think); window.clearTimeout(T.pend); }

  /* ---------- sleeping ---------- */
  function syncSleep() { if (sleepT) sleepT.textContent = asleep ? "Wake Up" : "Sleep"; }
  function goSleep() {
    if (root.hidden) return; stopAll(); asleep = true; syncSleep(); hideBubble();
    withFx(function (f) { if (asleep) f.hold("sleeping"); });
  }
  function wakeUp(quiet, idle) {
    if (!asleep) return; asleep = false; syncSleep(); stopAll();
    if (!quiet) direct("wake", { idle: (idle || 0) / 1000 }, { force: true });
  }
  function activity() {
    var n = Date.now(); if (n - lastAct < 800 && !asleep) return;
    var gap = n - lastAct; lastAct = n; idleDone = false; restDone = false; if (asleep) wakeUp(false, gap); else if (!playing) armTimers();
  }

  /* ---------- speech bubble ---------- */
  function say(text, ms) {
    window.clearTimeout(T.bubble); bubble.textContent = text; bubble.hidden = false; root.classList.add("sb-speaking");
    T.bubble = window.setTimeout(hideBubble, ms || 5000);
  }
  function hideBubble() { window.clearTimeout(T.bubble); bubble.hidden = true; root.classList.remove("sb-speaking"); }
  function welcome() {
    if (seen() || saved.hidden || document.hidden) return false;
    seen("1");
    return direct("visit", { back: returning }, { force: true });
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

  /* ---------- other scripts report meaningful moments: document.dispatchEvent(new CustomEvent("cs-buddy", { detail: { ev: "save", n: 3 } })).
     Events: save {n}, compare {n}, remind, appstatus {st}, elig {status}, matches {n}, search {count}, profile {pct}, error, subscribe. The strings "thinking", "celebrate" and "idle" still work. ---------- */
  document.addEventListener("cs-buddy", function (e) {
    if (root.hidden) return;
    var d = e.detail;
    if (d && typeof d === "object" && typeof d.ev === "string") { fire(d.ev, d); return; }
    if (d === "thinking") { stopAll(); asleep = false; withFx(function (f) { f.hold("thinking"); }); window.clearTimeout(T.think); T.think = window.setTimeout(function () { if (!playing) stopAll(); }, 8000); }
    else if (d === "celebrate") fire("matches", { n: 1 });
    else if (d === "idle") stopAll();
    activity();
  });

  /* ---------- generic detectors: the page markup tells us what happened, so no page needs to know about the Buddy ---------- */
  document.addEventListener("click", function (e) {
    var t = e.target && e.target.closest ? e.target : null; if (!t) return;
    if (t.closest("a[href$='.ics']")) fire("calendar");
    else if (t.closest("[data-copy]")) fire("copy");
    else if (t.closest("a.btn[rel~='nofollow'][target='_blank']")) fire("apply");
  });
  document.addEventListener("keydown", function (e) {
    if (e.target && /^(INPUT|TEXTAREA)$/.test(e.target.tagName) && e.key.length === 1) lastType = Date.now();
    if ((e.ctrlKey || e.metaKey) && (e.key === "k" || e.key === "K")) fire("palette");
  });
  document.addEventListener("selectionchange", function () { lastSel = Date.now(); });
  window.addEventListener("scroll", function () { lastScroll = Date.now(); }, { passive: true });
  window.addEventListener("wheel", function () { lastScroll = Date.now(); }, { passive: true });
  window.addEventListener("touchmove", function () { lastScroll = Date.now(); }, { passive: true });

  /* ---------- situation detector: activity, tab visibility, size changes ---------- */
  ["pointerdown", "pointermove", "keydown", "scroll", "touchstart", "wheel"].forEach(function (n) { window.addEventListener(n, activity, { passive: true }); });
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) { hiddenAt = Date.now(); clearTimers(); hideBubble(); setMenu(false); stopAll(); asleep = false; syncSleep(); return; }
    var away = Date.now() - hiddenAt; lastAct = Date.now(); idleDone = false; armTimers();
    if (!root.hidden) direct("tabReturn", { away: away / 1000 });
  });
  window.addEventListener("resize", function () { if (!root.hidden) { applySaved(); lift(); } });
  if (mqReduce) { var onRM = function () { reduce = mqReduce.matches; if (window.CSBuddyFX) window.CSBuddyFX.setReduced(reduce); if (reduce) stopAll(); }; if (mqReduce.addEventListener) mqReduce.addEventListener("change", onRM); }
  if (cookie) { lift(); if (window.MutationObserver) new MutationObserver(lift).observe(cookie, { attributes: true, attributeFilter: ["hidden"] }); }

  /* ---------- start: say hello once per visit, then notice the section we are in ---------- */
  var returning = !!saved.lv && Date.now() - saved.lv > 12 * 3600 * 1000;
  saved.lv = Date.now(); store();
  function pageReaction() {
    var d = { page: page };
    if (page === "saved") { var em = document.querySelector("[data-dc-empty]"), gr = document.querySelector("[data-dc-grid]"); d.full = !!gr && gr.children.length > 0 && !(em && !em.hidden); }
    direct("page", d);
    if (page === "detail" && document.querySelector(".ap-deadline.urgent")) window.setTimeout(function () { fire("deadline"); }, 1800);
  }
  /* long articles: once the reader is past halfway and has paused, it settles quietly at the edge */
  if (page === "guides") {
    var artT = 0, artDone = false;
    window.addEventListener("scroll", function () {
      window.clearTimeout(artT);
      artT = window.setTimeout(function () {
        var h = document.documentElement.scrollHeight - window.innerHeight;
        if (!artDone && h > 0 && window.scrollY / h >= .5) { artDone = true; direct("article50"); }
      }, 3000);
    }, { passive: true });
  }
  setQuiet(!!saved.quiet);
  if (saved.hidden) { root.hidden = true; restore.hidden = false; }
  else {
    applySaved(); armTimers();
    window.setTimeout(function () { var hello = welcome(); window.setTimeout(pageReaction, hello ? 5600 : 600); }, 2400);
    if (document.querySelector(".flash-success")) window.setTimeout(function () { fire("subscribe"); }, 3000);
  }
})();
