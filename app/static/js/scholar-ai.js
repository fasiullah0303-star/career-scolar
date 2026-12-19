/* Scholar AI chat. Conversations live only in this browser (localStorage "cs_ai_chats"); each request sends only the
   active conversation's recent messages. AI text is rendered with DOM nodes and textContent, never innerHTML. */
(function () {
  "use strict";
  var app = document.querySelector("[data-ai]");
  if (!app) return;
  var CSRF = app.getAttribute("data-csrf") || "", READY = app.getAttribute("data-ready") === "yes";
  var KEY = "cs_ai_chats", ACTIVE = "cs_ai_active", MAX_LEN = 2000;
  var $ = function (s, c) { return (c || app).querySelector(s); }, $$ = function (s, c) { return Array.prototype.slice.call((c || app).querySelectorAll(s)); };
  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; /* storage full or blocked */ } }
  function h(tag, attrs) {
    var el = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) { if (k === "class") el.className = attrs[k]; else if (k === "text") el.textContent = attrs[k]; else if (k.slice(0, 2) === "on") el.addEventListener(k.slice(2), attrs[k]); else if (attrs[k] !== false && attrs[k] != null) el.setAttribute(k, attrs[k]); });
    for (var i = 2; i < arguments.length; i++) { var c = arguments[i]; if (c == null || c === false) continue; el.appendChild(typeof c === "string" ? document.createTextNode(c) : c); }
    return el;
  }
  function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); return el; }
  function uid() { return (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : "c" + Date.now().toString(36) + Math.random().toString(36).slice(2, 10); }

  var chats = get(KEY, []), activeId = get(ACTIVE, null), busy = null, scholarship = null;
  /* One profile for the whole site: when a profile is saved on this device the chat uses it by default (the student can switch it off, and the choice is remembered). */
  (function () {
    var box = $("[data-use-profile]"), p = get("cs_profile", null), pref = get("cs_ai_use_profile", null);
    if (!box) return;
    var has = !!(p && typeof p === "object" && (p.nationality || p.desired_degree));
    box.checked = has && pref !== false;
    box.addEventListener("change", function () { put("cs_ai_use_profile", box.checked); });
  })();
  /* Housekeeping that cannot surprise anyone: the open conversation and anything used in the last 30 days are never removed.
     Older conversations go only when the site's retention period (data-retention-days, 0 = never) has passed, or when there are
     more than HARD_MAX of them (oldest first). If the list is still too long because everything is recent, nothing is deleted. */
  var DAY = 86400000, RECENT = 30 * DAY, HARD_MAX = 200, RETAIN = parseInt(app.getAttribute("data-retention-days") || "0", 10) || 0;
  function tidy() {
    var now = Date.now(), before = chats.length;
    chats = chats.filter(function (c) { return c.id === activeId || now - c.updatedAt < RECENT || !RETAIN || now - c.updatedAt < RETAIN * DAY; });
    chats.sort(function (a, b) { return b.updatedAt - a.updatedAt; });
    for (var i = chats.length - 1; chats.length > HARD_MAX && i >= 0; i--) { var c = chats[i]; if (c.id !== activeId && now - c.updatedAt >= RECENT) chats.splice(i, 1); }
    return before - chats.length;
  }
  function notice(msg) { var n = $("[data-notice]"); if (!n) return; n.textContent = msg || ""; n.hidden = !msg; }
  function save() {
    var removed = tidy(), ok = put(KEY, chats);
    if (!ok) notice("Your browser could not save this conversation (storage is full or blocked). Delete old conversations, or allow site storage, or it will be lost when you leave this page.");
    else if (chats.length >= HARD_MAX) notice("You have " + chats.length + " conversations saved in this browser. Delete the ones you no longer need.");
    else if (removed) notice(removed + " old conversation" + (removed === 1 ? " was" : "s were") + " removed from this browser after " + (RETAIN || "many") + " days without use (the site's retention period).");
    else notice("");
  }
  function active() { return chats.filter(function (c) { return c.id === activeId; })[0] || null; }

  /* ---------- safe, minimal Markdown: headings, bold, links (https only), bullet and numbered lists, simple tables */
  function inline(parent, text) {
    /* bold **x**, italic *x* (not a lone or spaced asterisk, not inside a word), links [text](https://...). Everything else stays plain text. */
    var re = /(\*\*[^*]+\*\*|\*[^*\s][^*\n]*\*|\[[^\]]+\]\(https?:\/\/[^\s)]+\))/g, last = 0, m;
    while ((m = re.exec(text))) {
      var prev = m.index ? text.charAt(m.index - 1) : "", next = text.charAt(m.index + m[0].length);
      if (m[0].charAt(0) === "*" && m[0].charAt(1) !== "*" && (/\w/.test(prev) || /\w/.test(next) || /\s$/.test(m[0].slice(0, -1)))) { re.lastIndex = m.index + 1; continue; }   /* 2*3*4, "a * b *": not emphasis */
      if (m.index > last) parent.appendChild(document.createTextNode(text.slice(last, m.index)));
      if (m[0].slice(0, 2) === "**") parent.appendChild(h("strong", { text: m[0].slice(2, -2) }));
      else if (m[0].charAt(0) === "*") parent.appendChild(h("em", { text: m[0].slice(1, -1) }));
      else { var mm = /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/.exec(m[0]); parent.appendChild(h("a", { href: mm[2], target: "_blank", rel: "noopener noreferrer", text: mm[1] })); }
      last = m.index + m[0].length;
    }
    if (last < text.length) parent.appendChild(document.createTextNode(text.slice(last)));
  }
  function render(text) {
    var box = h("div"), lines = String(text).split("\n"), i = 0;
    while (i < lines.length) {
      var l = lines[i];
      if (!l.trim()) { i++; continue; }
      var hd = /^#{1,4}\s+(.*)/.exec(l);
      if (hd) { var e = h("h4"); inline(e, hd[1]); box.appendChild(e); i++; continue; }
      if (/^\s*[-*]\s+/.test(l) || /^\s*\d+[.)]\s+/.test(l)) {
        var ord = /^\s*\d+[.)]/.test(l), list = h(ord ? "ol" : "ul");
        while (i < lines.length && (ord ? /^\s*\d+[.)]\s+/ : /^\s*[-*]\s+/).test(lines[i])) { var li = h("li"); inline(li, lines[i].replace(/^\s*(?:[-*]|\d+[.)])\s+/, "")); list.appendChild(li); i++; }
        box.appendChild(list); continue;
      }
      if (/^\|.*\|\s*$/.test(l)) {
        var rows = []; while (i < lines.length && /^\|.*\|\s*$/.test(lines[i])) { if (!/^\|\s*:?-+/.test(lines[i])) rows.push(lines[i].trim().slice(1, -1).split("|")); i++; }
        var t = h("table"); rows.forEach(function (r, ri) { var tr = h("tr"); r.forEach(function (c) { var cell = h(ri === 0 ? "th" : "td"); inline(cell, c.trim()); tr.appendChild(cell); }); t.appendChild(tr); }); box.appendChild(h("div", { "class": "ai-tablewrap" }, t)); continue;
      }
      var para = [l]; i++; while (i < lines.length && lines[i].trim() && !/^(#{1,4}\s|\s*[-*]\s|\s*\d+[.)]\s|\|)/.test(lines[i])) { para.push(lines[i]); i++; }
      var p = h("p"); inline(p, para.join(" ")); box.appendChild(p);
    }
    return box;
  }

  /* ---------- sidebar */
  function renderList() {
    var q = ($("[data-search]").value || "").toLowerCase().trim(), list = clear($("[data-list]")), today = new Date().toDateString(), groups = { Today: [], Previous: [] };
    chats.forEach(function (c) {
      if (q && c.title.toLowerCase().indexOf(q) === -1 && !c.messages.some(function (m) { return m.content.toLowerCase().indexOf(q) !== -1; })) return;
      groups[new Date(c.updatedAt).toDateString() === today ? "Today" : "Previous"].push(c);
    });
    var any = false;
    Object.keys(groups).forEach(function (g) {
      if (!groups[g].length) return; any = true; list.appendChild(h("div", { "class": "ai-group", text: g }));
      groups[g].forEach(function (c) {
        var menu = h("div", { "class": "ai-menu" }), btn = h("button", { "class": "icon-btn", type: "button", "aria-label": "Options for " + c.title, "aria-haspopup": "true", "aria-expanded": "false", text: "⋯" });
        btn.addEventListener("click", function (e) {
          e.stopPropagation(); var open = $(".ai-menu-list", menu); closeMenus(); if (open) return;
          btn.setAttribute("aria-expanded", "true");
          menu.appendChild(h("div", { "class": "ai-menu-list", role: "menu" },
            h("button", { type: "button", role: "menuitem", onclick: function () { closeMenus(); rename(c); } }, "Rename"),
            h("button", { type: "button", role: "menuitem", onclick: function () { closeMenus(); remove(c); } }, "Delete")));
        });
        list.appendChild(h("div", { "class": "ai-item" + (c.id === activeId ? " active" : "") },
          h("button", { "class": "ai-open-chat", type: "button", "aria-current": c.id === activeId ? "true" : false, onclick: function () { open(c.id); } }, h("b", { text: c.title }), h("small", { text: new Date(c.updatedAt).toLocaleDateString() })), menu.appendChild(btn) && menu));
      });
    });
    if (!any) list.appendChild(h("p", { "class": "mx-muted ai-empty", text: q ? "No conversations match your search." : "No conversations yet. Start a new chat with Scholar AI." }));
  }
  function closeMenus() { $$(".ai-menu-list").forEach(function (m) { m.remove(); }); $$(".ai-menu button[aria-expanded]").forEach(function (b) { b.setAttribute("aria-expanded", "false"); }); }
  document.addEventListener("click", closeMenus);
  function rename(c) { var t = prompt("Rename conversation", c.title); if (t && t.trim()) { c.title = t.trim().slice(0, 60); save(); renderList(); if (c.id === activeId) $("[data-title]").textContent = c.title; } }
  function remove(c) { if (!confirm("Delete this conversation? This cannot be undone.")) return; chats = chats.filter(function (x) { return x.id !== c.id; }); if (c.id === activeId) { activeId = null; put(ACTIVE, null); showChat(); } save(); renderList(); }

  /* ---------- chat view */
  function newChat() {
    if (busy) stop();
    chats = chats.filter(function (c) { return c.messages.length || c.id === activeId && false; }); // drop empty drafts
    var c = { id: uid(), title: "New chat", createdAt: Date.now(), updatedAt: Date.now(), scholarshipId: scholarship ? scholarship.id : null, messages: [] };
    chats.unshift(c); activeId = c.id; put(ACTIVE, activeId); save(); showChat(); renderList(); closeDrawer(); $("[data-input]").focus();
  }
  function open(id) { if (busy) stop(); activeId = id; put(ACTIVE, id); showChat(); renderList(); closeDrawer(); }
  function showChat() {
    var c = active(), msgs = clear($("[data-msgs]"));
    $("[data-welcome]").hidden = !!(c && c.messages.length); $("[data-title]").textContent = c ? c.title : "New chat";
    if (c) c.messages.forEach(function (m, i) { msgs.appendChild(bubble(m, i === c.messages.length - 1)); });
    if (c && c.messages.length) scrollDown(); else $("[data-scroll]").scrollTop = 0;
  }
  function scrollDown() { var s = $("[data-scroll]"); s.scrollTop = s.scrollHeight; }
  function bubble(m, isLast) {
    var li = h("li", { "class": "ai-msg " + (m.error ? "error " : "") + m.role, dir: "auto" });
    if (m.role === "assistant" && !m.error) li.appendChild(render(m.content)); else li.appendChild(h("p", { text: m.content }));
    var acts = h("div", { "class": "ai-actions" });
    if (m.role === "assistant" && !m.error) {
      acts.appendChild(h("button", { type: "button", onclick: function (e) { var b = e.currentTarget; (navigator.clipboard ? navigator.clipboard.writeText(m.content) : Promise.reject()).then(function () { b.textContent = "Copied"; }).catch(function () { b.textContent = "Copy failed"; }); } }, "Copy"));
      if (isLast) acts.appendChild(h("button", { type: "button", onclick: regenerate }, "Regenerate"));
      [["Helpful", "up"], ["Not helpful", "down"]].forEach(function (f) { acts.appendChild(h("button", { type: "button", "aria-pressed": String(m.feedback === f[1]), onclick: function () { m.feedback = m.feedback === f[1] ? null : f[1]; save(); showChat(); } }, f[0])); });
    }
    if (m.error && isLast) acts.appendChild(h("button", { type: "button", onclick: retry }, "Retry"));
    if (acts.firstChild) li.appendChild(acts);
    return li;
  }

  /* ---------- sending */
  function setBusy(on) { $("[data-send]").hidden = on; $("[data-stop]").hidden = !on; $("[data-input]").disabled = on; }
  function stop() { if (busy) busy.abort(); }
  function problem(msg) { var e = $("[data-error]"); if (!e) return; e.textContent = msg || ""; e.hidden = !msg; }
  function send(text) {
    text = (text || "").trim(); if (!text || busy) return false;
    if (text.length > MAX_LEN) { problem("Your message is " + text.length + " characters. Please shorten it to " + MAX_LEN + " or fewer. Your text is still in the box."); return false; }
    problem("");
    var c = active(); if (!c) { newChat(); c = active(); }
    c.messages.push({ role: "user", content: text, ts: Date.now() });
    if (c.title === "New chat") c.title = text.replace(/\s+/g, " ").slice(0, 40) + (text.length > 40 ? "…" : "");
    c.updatedAt = Date.now(); save(); showChat(); renderList(); ask(c);
    return true;
  }
  function ask(c) {
    var msgs = $("[data-msgs]"), wait = h("li", { "class": "ai-msg assistant", role: "status" }, h("span", { "class": "ai-typing" }, h("i"), h("i"), h("i")), h("span", { "class": "sr-only", text: "Scholar AI is writing" }));
    msgs.appendChild(wait); $("[data-welcome]").hidden = true; scrollDown(); setBusy(true);
    var ctl = new AbortController(); busy = ctl;
    var body = { messages: c.messages.filter(function (m) { return !m.error; }).slice(-12).map(function (m) { return { role: m.role, content: m.content }; }) };
    var prev = null; c.messages.forEach(function (m) { if (m.role === "assistant" && !m.error && m.state) prev = m.state; });   /* listings shown earlier, so "the first one" can be resolved by the server */
    if (prev) { body.shown = prev.shown || []; body.focus = prev.focus || null; }
    if (c.scholarshipId) body.scholarship_id = c.scholarshipId;
    if ($("[data-use-profile]").checked) { var p = get("cs_profile", null); if (p) body.profile = p; }
    post(body, ctl, 0, wait)
      .then(function (j) { c.messages.push({ role: "assistant", content: j.reply, ts: Date.now(), state: j.state || null }); })
      .catch(function (e) {
        if (e.name === "AbortError") c.messages.push({ role: "assistant", content: "Stopped. You can send your message again or regenerate.", ts: Date.now(), error: true });
        else if (e.fallback) {   /* the AI cannot answer: our own listings or pages (no AI needed), then the honest reason and Retry */
          c.messages.push({ role: "assistant", content: e.fallback, ts: Date.now(), state: e.state || null });
          c.messages.push({ role: "assistant", content: e.message, ts: Date.now(), error: true });
        } else c.messages.push({ role: "assistant", content: navigator.onLine === false ? "You appear to be offline. Check your connection and retry." : e.message, ts: Date.now(), error: true });
      })
      .then(function () { busy = null; setBusy(false); c.updatedAt = Date.now(); save(); if (c.id === activeId) showChat(); renderList(); $("[data-input]").focus(); });
  }
  /* One request. If the provider is only busy for a few seconds, show a countdown and try ONCE more by itself; otherwise fail
     with the server's message (Retry stays available). Never more than two requests per Send, and Stop cancels the countdown. */
  var AUTO_RETRY_MAX_WAIT = 20;
  function post(body, ctl, attempt, wait, quick) {
    quick = quick || 0;   /* the 1.5-second pause between sends is separate from the provider-busy retry: it never uses up that one retry */
    return fetch("/scholarship-matcher/api/ai/chat", { method: "POST", signal: ctl.signal, credentials: "same-origin", headers: { "Content-Type": "application/json", "X-CSRF-Token": CSRF }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) {
        if (!r.ok || !j.reply) { var err = new Error(j.error || "Something went wrong. Please try again."); err.code = j.code; err.retryAfter = j.retry_after; err.fallback = j.fallback; err.state = j.state; throw err; }
        return j; }); })
      .catch(function (e) {
        var wait_s = e.retryAfter;
        if (e.name !== "AbortError" && wait_s && wait_s <= AUTO_RETRY_MAX_WAIT) {
          if (e.code === "too_fast" && quick < 2) return pause(wait_s, ctl, wait).then(function () { return post(body, ctl, attempt, wait, quick + 1); });
          if (attempt < 1 && (e.code === "provider_rate_limit" || e.code === "busy")) return pause(wait_s, ctl, wait).then(function () { return post(body, ctl, attempt + 1, wait, quick); });
        }
        throw e;
      });
  }
  function pause(sec, ctl, wait) {
    return new Promise(function (resolve, reject) {
      var left = Math.ceil(sec), note = $(".ai-wait-note", wait);
      if (!note) { note = h("span", { "class": "ai-wait-note" }); wait.appendChild(note); }
      function aborted() { var a = new Error("aborted"); a.name = "AbortError"; return a; }
      function tick() { note.textContent = "Busy right now. Trying again in " + left + " second" + (left === 1 ? "" : "s") + "…"; }
      tick();
      var iv = setInterval(function () { left -= 1; if (left <= 0) { clearInterval(iv); note.textContent = ""; resolve(); } else tick(); }, 1000);
      ctl.signal.addEventListener("abort", function () { clearInterval(iv); reject(aborted()); });
    });
  }
  function dropTrailing() { var c = active(); while (c && c.messages.length && c.messages[c.messages.length - 1].role === "assistant") c.messages.pop(); return c; }
  function retry() { var c = dropTrailing(); if (c && c.messages.length) { save(); showChat(); ask(c); } }
  function regenerate() { retry(); }

  /* ---------- wiring */
  $$("[data-new]").forEach(function (b) { b.addEventListener("click", newChat); });
  $("[data-form]").addEventListener("submit", function (e) {
    e.preventDefault(); var i = $("[data-input]"), t = i.value;
    if (busy || !t.trim()) return;                       /* a second click while an answer is being written does nothing */
    if (send(t)) { i.value = ""; autosize(); count(); }   /* the text is cleared only once it was really sent; a refused message stays in the box */
  });
  $("[data-stop]").addEventListener("click", stop);
  var input = $("[data-input]");
  function autosize() { input.style.height = "auto"; input.style.height = Math.min(input.scrollHeight, 180) + "px"; }
  function count() { var n = input.value.length, c = $("[data-count]"); if (!c) return; c.hidden = n < MAX_LEN - 300; c.textContent = n + " / " + MAX_LEN; c.classList.toggle("over", n > MAX_LEN); if (n <= MAX_LEN) problem(""); }
  input.addEventListener("input", function () { autosize(); count(); });
  input.addEventListener("keydown", function (e) { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); $("[data-form]").requestSubmit(); } });
  $$("[data-prompt]").forEach(function (b) { b.addEventListener("click", function () { send(b.getAttribute("data-prompt")); }); });
  var st; $("[data-search]").addEventListener("input", function () { clearTimeout(st); st = setTimeout(renderList, 200); });
  $("[data-clear-all]").addEventListener("click", function () { if (confirm("Delete all your Scholar AI conversations on this device?")) { stop(); chats = []; activeId = null; put(KEY, []); put(ACTIVE, null); showChat(); renderList(); } });
  var collapse = $("[data-collapse]"); collapse.addEventListener("click", function () { var c = app.classList.toggle("collapsed"); collapse.setAttribute("aria-expanded", String(!c)); });
  function closeDrawer() { app.classList.remove("side-open"); $("[data-scrim]").hidden = true; }
  $("[data-open-side]").addEventListener("click", function () {
    var small = window.matchMedia("(max-width: 767px), (max-height: 520px) and (max-width: 1023px)").matches;
    if (!small && app.classList.contains("collapsed")) { app.classList.remove("collapsed"); collapse.setAttribute("aria-expanded", "true"); return; }   /* desktop: bring the conversation list back */
    app.classList.add("side-open"); $("[data-scrim]").hidden = false;
  });
  $("[data-scrim]").addEventListener("click", closeDrawer);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") { closeDrawer(); closeMenus(); } });

  /* ---------- full screen. The browser Fullscreen API is used where it exists; the same layout is applied with CSS everywhere
     else (iPhone Safari has no element fullscreen), and the conversation is never touched: only a class changes. */
  var expandBtn = $("[data-expand]"), wasCollapsed = false;
  function setExpanded(on) {
    if (app.classList.contains("expanded") === on) return;
    var sc = $("[data-scroll]"), ratio = sc.scrollHeight > sc.clientHeight ? sc.scrollTop / (sc.scrollHeight - sc.clientHeight) : 1;
    app.classList.toggle("expanded", on); document.documentElement.classList.toggle("ai-fs", on);
    if (on) { wasCollapsed = app.classList.contains("collapsed"); app.classList.add("collapsed"); }
    else if (!wasCollapsed) app.classList.remove("collapsed");
    if (expandBtn) { expandBtn.setAttribute("aria-pressed", String(on)); expandBtn.setAttribute("aria-label", on ? "Exit full screen" : "Open full screen"); $("[data-expand-label]").textContent = on ? "Exit full screen" : "Full screen"; }
    collapse.setAttribute("aria-expanded", String(!app.classList.contains("collapsed")));
    window.scrollTo(0, 0);
    requestAnimationFrame(function () { sc.scrollTop = ratio * Math.max(0, sc.scrollHeight - sc.clientHeight); });   /* keep the reading position */
  }
  function fsElement() { return document.fullscreenElement || document.webkitFullscreenElement || null; }
  function enterFull() {
    setExpanded(true);
    try {
      var p = app.requestFullscreen ? app.requestFullscreen() : (app.webkitRequestFullscreen ? app.webkitRequestFullscreen() : null);
      if (p && p.catch) p.catch(function () { /* refused or unsupported: the expanded layout already works */ });
    } catch (e) { /* same */ }
    var i = $("[data-input]"); if (i && !i.disabled) i.focus();
  }
  function exitFull() {
    try { if (fsElement()) { var p = document.exitFullscreen ? document.exitFullscreen() : document.webkitExitFullscreen(); if (p && p.catch) p.catch(function () {}); } } catch (e) { /* same */ }
    setExpanded(false);
  }
  if (expandBtn) expandBtn.addEventListener("click", function () { if (app.classList.contains("expanded")) exitFull(); else enterFull(); });
  ["fullscreenchange", "webkitfullscreenchange"].forEach(function (ev) { document.addEventListener(ev, function () { if (!fsElement() && app.classList.contains("expanded")) setExpanded(false); }); });   /* Esc or the browser's own exit */
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && app.classList.contains("expanded") && !$(".ai-menu-list")) exitFull(); });

  /* ---------- scholarship context (from a detail page: /assistant?s=ID). Only public listing facts; no profile is sent unless the box is ticked. */
  var sid = parseInt(app.getAttribute("data-scholarship"), 10);
  function start() {
    if (sid) {
      fetch("/scholarship-matcher/api/scholarship/" + sid).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (s) {
        scholarship = s; var box = $("[data-context]"); box.hidden = false; clear(box);
        box.appendChild(h("strong", { text: s.title })); box.appendChild(document.createTextNode(" · " + s.organization + (s.country_name ? " · " + s.country_name : "") + " · Deadline: " + (s.deadline_human || "Not announced") + " "));
        box.appendChild(h("a", { href: s.application_url || s.official_source_url || s.path, target: "_blank", rel: "noopener", text: "Official link" }));
        var q = h("div", { "class": "ai-actions" }); ["Explain this scholarship.", "Check my profile against this scholarship.", "What documents are required?"].forEach(function (t) { q.appendChild(h("button", { type: "button", onclick: function () { if (/profile/.test(t)) $("[data-use-profile]").checked = true; send(t); } }, t)); }); box.appendChild(q);
        var c = chats.filter(function (x) { return x.scholarshipId === s.id && !x.messages.length; })[0];
        if (c) { activeId = c.id; put(ACTIVE, c.id); showChat(); renderList(); } else newChat();
      }).catch(function () { sid = null; });
    }
  }
  if (!active() || sid) { if (!sid) { activeId = null; } }
  showChat(); renderList(); start(); autosize();
})();

(function () {
  /* On phones the on-screen keyboard shrinks the visible area: size the chat to what is really visible, so the composer
     stays above the keyboard, and keep the newest message in view. */
  var app = document.querySelector("[data-ai]"), vv = window.visualViewport;
  if (!app || !vv) return;
  function fit() {
    var small = window.matchMedia("(max-width: 767px), (max-height: 520px) and (max-width: 1023px)").matches;
    if (small) app.style.setProperty("--ai-vh", Math.round(vv.height) + "px"); else app.style.removeProperty("--ai-vh");
  }
  vv.addEventListener("resize", function () { fit(); var s = document.querySelector("[data-scroll]"); if (s && document.activeElement && document.activeElement.matches("[data-input]")) s.scrollTop = s.scrollHeight; window.scrollTo(0, 0); });
  window.addEventListener("orientationchange", function () { setTimeout(fit, 200); });
  fit();
})();
