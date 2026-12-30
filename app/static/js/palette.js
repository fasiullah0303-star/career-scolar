/* Command palette (Ctrl/Cmd+K) and live status island, on every page for every visitor. Plain JavaScript, no dependencies.
   Rules: every value from the server or storage is inserted with textContent (never as markup); matches are calculated on the server only;
   the profile never goes into a URL. Reads only these browser storage keys: cs_profile, cs_saved, cs_reminders. */
(function () {
  "use strict";
  var dlg = document.querySelector("[data-gx-palette]");
  if (!dlg) return;
  var CSRF = dlg.getAttribute("data-csrf") || "";
  var K = { profile: "cs_profile", saved: "cs_saved", reminders: "cs_reminders" };
  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); }
  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }
  function h(tag, attrs) {
    var el = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "class") el.className = attrs[k]; else if (k === "text") el.textContent = attrs[k];
      else if (attrs[k] !== false && attrs[k] != null) el.setAttribute(k, attrs[k]);
    });
    for (var i = 2; i < arguments.length; i++) { var c = arguments[i]; if (c != null && c !== false) el.appendChild(typeof c === "string" ? document.createTextNode(c) : c); }
    return el;
  }
  function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); return el; }
  function api(path, body) {
    return fetch("/scholarship-matcher/api/" + path, { method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": CSRF }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) throw new Error(j.error || "Something went wrong."); return j; }); });
  }
  function list(k) { var v = get(k, []); return Array.isArray(v) ? v.filter(function (x) { return typeof x === "number"; }) : []; }
  function profile() { var p = get(K.profile, {}); return p && typeof p === "object" ? p : {}; }
  function localReminders() { var r = get(K.reminders, {}); return r && typeof r === "object" && !Array.isArray(r) ? r : {}; }

  /* ---------- command palette ---------- */
  function initPalette() {
    var input = $("[data-gx-pal-input]"), listEl = $("[data-gx-pal-list]"), emptyEl = $("[data-gx-pal-empty]");
    var openers = $$("[data-gx-open]"), kbd = $("[data-gx-kbd]");
    if (typeof dlg.showModal !== "function") return;           // without <dialog> the pill stays a normal link to the site search
    var mac = /Mac|iPhone|iPad/i.test(navigator.platform || navigator.userAgent || "");
    if (kbd) kbd.textContent = mac ? "\u2318 K" : "Ctrl K";
    var active = -1, opener = null, timer = 0, seq = 0;
    var headS = $("[data-gx-dyn-head]"), headP = $("[data-gx-dyn-head2]"), headA = $("[data-gx-dyn-head3]");
    function options() { return $$("[role=option]", listEl).filter(function (o) { return !o.hidden; }); }
    function setActive(i) {
      var opts = options(); opts.forEach(function (o) { o.setAttribute("aria-selected", "false"); o.classList.remove("is-active"); });
      active = opts.length ? (i + opts.length) % opts.length : -1;
      if (active >= 0) { var o = opts[active]; o.setAttribute("aria-selected", "true"); o.classList.add("is-active"); input.setAttribute("aria-activedescendant", o.id); o.scrollIntoView({ block: "nearest" }); }
      else input.removeAttribute("aria-activedescendant");
    }
    function clearDynamic() { $$("[data-gx-dyn]", listEl).forEach(function (n) { n.parentNode.removeChild(n); }); headS.hidden = true; headP.hidden = true; headA.hidden = true; }
    function filterStatic(q) {
      var tokens = q.toLowerCase().split(/\s+/).filter(Boolean);
      $$("[data-gx-static]", listEl).forEach(function (li) {
        var hay = (li.textContent + " " + (li.getAttribute("data-words") || "")).toLowerCase();
        li.hidden = !tokens.every(function (t) { return hay.indexOf(t) >= 0; });
      });
      $$("[data-gx-head]", listEl).forEach(function (hd) {
        var n = hd.nextElementSibling, any = false;
        while (n && !n.hasAttribute("data-gx-head") && !n.hasAttribute("data-gx-dyn-head") && !n.hasAttribute("data-gx-dyn-head2") && !n.hasAttribute("data-gx-dyn-head3")) { if (n.hasAttribute("data-gx-static") && !n.hidden) any = true; n = n.nextElementSibling; }
        hd.hidden = !any;
      });
    }
    function addDyn(head, items, build) {
      if (!items.length) return; head.hidden = false;
      var ref = head.nextElementSibling;
      items.forEach(function (it, i) { var li = build(it, i); li.setAttribute("data-gx-dyn", "1"); listEl.insertBefore(li, ref); });
    }
    function option(id, href, icon, label, sub) {
      return h("li", { role: "option", id: id }, h("a", { tabindex: "-1", href: href }, h("span", { class: "gx-pal-ico", text: icon }), h("span", { class: "gx-pal-txt" }, h("span", { text: label }), sub ? h("small", { text: sub }) : null)));
    }
    function siteRow(q) { addDyn(headA, [q], function (t) { return option("pal-all", "/search?q=" + encodeURIComponent(t), "\u2315", "Search the whole site for \u201c" + t + "\u201d", "Scholarships, jobs and internships"); }); }
    function refresh() { var o = options(); emptyEl.hidden = o.length > 0; setActive(o.length ? 0 : -1); }
    function query(q) {
      clearDynamic(); filterStatic(q); window.clearTimeout(timer);
      if (q.trim().length < 2) { refresh(); return; }
      siteRow(q.trim()); refresh();
      var mine = ++seq;
      timer = window.setTimeout(function () {
        api("discover/search", { q: q.trim() }).then(function (j) {
          if (mine !== seq || input.value.trim() !== q.trim()) return;       // a newer search replaced this one
          clearDynamic(); siteRow(q.trim());
          addDyn(headS, j.filters || [], function (f, i) { return option("pal-f" + i, f.url, "\u2192", f.label); });
          addDyn(headP, j.scholarships || [], function (x, i) { return option("pal-s" + i, x.url, "\u2605", x.title, [x.organization, x.country].filter(Boolean).join(" \u00b7 ")); });
          refresh();
        }).catch(function () {});
      }, 180);
    }
    function open(from) {
      opener = from || document.activeElement; input.value = ""; clearDynamic(); filterStatic(""); refresh();
      if (!dlg.open) dlg.showModal(); input.focus();
    }
    openers.forEach(function (b) { b.addEventListener("click", function (e) { e.preventDefault(); open(b); }); });
    var themeLink = $("[data-gx-theme]", dlg);
    if (themeLink) themeLink.addEventListener("click", function (e) { e.preventDefault(); var all = document.querySelectorAll("[data-mode]"), on = -1; for (var i = 0; i < all.length; i++) if (all[i].getAttribute("aria-pressed") === "true") on = i; dlg.close(); if (all.length) all[(on + 1) % all.length].click(); });
    document.addEventListener("keydown", function (e) {
      if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && (e.key === "k" || e.key === "K")) { e.preventDefault(); if (dlg.open) dlg.close(); else open(); }
    });
    dlg.addEventListener("close", function () { seq++; window.clearTimeout(timer); if (opener && opener.focus) opener.focus(); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    input.addEventListener("input", function () { query(input.value); });
    input.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { e.preventDefault(); setActive(active + 1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); setActive(active - 1); }
      else if (e.key === "Home") { e.preventDefault(); setActive(0); }
      else if (e.key === "End") { e.preventDefault(); setActive(options().length - 1); }
      else if (e.key === "Enter") { var o = options()[active]; if (o) { e.preventDefault(); o.querySelector("a").click(); } }
    });
    listEl.addEventListener("mousemove", function (e) { var o = e.target.closest && e.target.closest("[role=option]"); if (o) { var i = options().indexOf(o); if (i >= 0 && i !== active) setActive(i); } });
  }

  /* ---------- status island: numbers come from the server, worked out from the stored data; nothing is invented ---------- */
  function initIsland() {
    var wrap = $("[data-gx-island-wrap]"), slot = $("[data-gx-slot]"), strip = $("[data-gx-strip]");
    var btn = $("[data-gx-island]"), panel = $("[data-gx-island-panel]"), text = $("[data-gx-island-text]");
    if (!btn || !wrap) return;
    var mq = window.matchMedia ? window.matchMedia("(max-width: 1023px)") : null;
    function place() { var target = mq && mq.matches && strip ? strip : slot; if (target && wrap.parentNode !== target) target.appendChild(wrap); }
    place(); if (mq && mq.addEventListener) mq.addEventListener("change", place);
    function n(c, one, many) { return c + " " + (c === 1 ? one : many); }
    function link(it, extra) { return h("li", {}, h("a", { href: it.url, text: it.title }), extra ? h("span", { text: extra }) : null); }
    function section(title) { var s = h("section", { class: "gx-isl-sec" }, h("h3", { text: title })); panel.appendChild(s); return s; }
    function render(d) {
      var parts = [];
      if (d.new_matches && d.new_matches.count) parts.push(n(d.new_matches.count, "new match", "new matches"));
      if (d.deadlines.count) parts.push(n(d.deadlines.count, "upcoming deadline", "upcoming deadlines"));
      if (d.saved.closed_count) parts.push(n(d.saved.closed_count, "saved closed", "saved closed"));
      text.textContent = parts.length ? parts.join(" \u00b7 ") : (d.has_profile ? "All caught up" : "Add your profile for live matches");
      clear(panel);
      var s1 = section("New matches");
      if (!d.has_profile) { s1.appendChild(h("p", { class: "gx-muted", text: "Add your profile to see scholarships listed in the last " + d.days + " days that fit you." })); s1.appendChild(h("a", { class: "gx-link", href: "/scholarship-matcher/discover/profile", text: "Build my profile" })); }
      else if (!d.new_matches.count) s1.appendChild(h("p", { class: "gx-muted", text: "No new scholarships that fit you were listed in the last " + d.days + " days." }));
      else {
        s1.appendChild(h("p", { class: "gx-muted", text: n(d.new_matches.count, "scholarship", "scholarships") + " listed in the last " + d.days + " days fit your answers. Top matches:" }));
        var u1 = h("ul", {}); d.new_matches.items.forEach(function (it) { u1.appendChild(link(it, it.percent === null ? "" : it.percent + "%")); }); s1.appendChild(u1);
      }
      var s2 = section("Upcoming deadlines"), rem = localReminders();
      if (!d.saved.total) s2.appendChild(h("p", { class: "gx-muted", text: "Save a scholarship to track its deadline here." }));
      else if (!d.deadlines.count) s2.appendChild(h("p", { class: "gx-muted", text: "None of your saved scholarships closes in the next " + d.deadlines.window + " days." }));
      else { var u2 = h("ul", {}); d.deadlines.items.forEach(function (it) { u2.appendChild(link(it, n(it.days_left, "day", "days") + (rem[it.id] ? " \u00b7 reminder on" : ""))); }); s2.appendChild(u2); }
      var s3 = section("Saved scholarships");
      if (!d.saved.total) s3.appendChild(h("p", { class: "gx-muted", text: "Nothing saved yet." }));
      else if (!d.saved.closed_count) s3.appendChild(h("p", { class: "gx-muted", text: n(d.saved.total, "saved scholarship", "saved scholarships") + ", none closed." }));
      else { s3.appendChild(h("p", { class: "gx-muted", text: n(d.saved.closed_count, "saved scholarship has", "saved scholarships have") + " closed:" })); var u3 = h("ul", {}); d.saved.closed.forEach(function (it) { u3.appendChild(link(it, "closed")); }); s3.appendChild(u3); }
    }
    /* The numbers are cached on this device for five minutes (sessionStorage, keyed by the profile and saved list), so browsing does not
       ask the server again on every page. Opening the panel after the cache expires refreshes it. */
    function cached(key) { try { var c = JSON.parse(sessionStorage.getItem("cs_island")); if (c && c.key === key && Date.now() - c.t < 300000) return c.data; } catch (e) {} return null; }
    function load() {
      var body = { profile: profile(), saved: list(K.saved) }, key = JSON.stringify(body), hit = cached(key);
      if (hit) { render(hit); btn.hidden = false; return Promise.resolve(); }
      return api("discover/status", body).then(function (d) {
        try { sessionStorage.setItem("cs_island", JSON.stringify({ key: key, t: Date.now(), data: d })); } catch (e) {}
        render(d); btn.hidden = false;
      }).catch(function () { btn.hidden = true; });
    }
    function setOpen(on) { btn.setAttribute("aria-expanded", on ? "true" : "false"); panel.hidden = !on; if (on) load(); }
    btn.addEventListener("click", function () { setOpen(panel.hidden); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden && !dlg.open) { setOpen(false); btn.focus(); } });
    document.addEventListener("click", function (e) { if (!panel.hidden && !e.target.closest(".gx-island-wrap")) setOpen(false); });
    load();
  }

  initPalette(); initIsland();
})();
