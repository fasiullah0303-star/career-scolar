/* Scholar Career front-end. No framework; every feature degrades to plain HTML. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* storage unavailable */ } },
    del: function (k) { try { localStorage.removeItem(k); } catch (e) {} }
  };
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function ready(fn) { if (document.readyState !== "loading") fn(); else document.addEventListener("DOMContentLoaded", fn); }

  ready(function () {
    sidebar(); suggest(); liveResults(); viewToggle(); popovers();
    navToggle(); dropdowns(); themeToggle(); flashes(); heroTabs(); combos(); drawer(); autosubmit(); loadingForms(); saved(); localTimes(); reveal(); articleToc(); toc(); shareButtons(); consent(); focusErrors(); sortableTables();
  });

  /* ---------- navigation */
  function navToggle() {
    var btn = $(".nav-toggle"), nav = $("#site-nav");
    if (!btn || !nav) return;
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", String(open));
      btn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); btn.focus(); }
    });
  }

  /* ---------- dropdown menus in the main navigation (disclosure pattern) */
  function dropdowns() {
    var drops = $$(".nav-drop");
    function closeAll(except) {
      drops.forEach(function (d) {
        if (d === except) return;
        var b = $("button", d), m = $(".drop-menu", d);
        b.setAttribute("aria-expanded", "false"); m.classList.remove("open");
      });
    }
    drops.forEach(function (d) {
      var b = $("button", d), m = $(".drop-menu", d);
      b.addEventListener("click", function (e) {
        e.stopPropagation();
        var open = b.getAttribute("aria-expanded") !== "true";
        closeAll(d);
        b.setAttribute("aria-expanded", String(open));
        m.classList.toggle("open", open);
      });
      d.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && b.getAttribute("aria-expanded") === "true") { closeAll(); b.focus(); }
      });
      d.addEventListener("focusout", function (e) { if (!d.contains(e.relatedTarget)) { b.setAttribute("aria-expanded", "false"); m.classList.remove("open"); } });
    });
    document.addEventListener("click", function () { closeAll(); });
  }

  /* ---------- light / dark theme (choice kept on this device) */
  function themeToggle() {
    function mark() {
      var dark = document.documentElement.getAttribute("data-theme") === "dark";
      $$("[data-theme-toggle][role=switch]").forEach(function (b) { b.setAttribute("aria-checked", String(dark)); });
    }
    $$("[data-theme-toggle]").forEach(function (b) {
      b.addEventListener("click", function () {
        var dark = document.documentElement.getAttribute("data-theme") !== "dark";
        document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
        try { localStorage.setItem("cs_theme", dark ? "dark" : "light"); } catch (e) {}
        mark();
      });
    });
    mark();
  }

  /* ---------- left sidebar: always visible on wide screens, a drawer on smaller ones */
  function sidebar() {
    var side = $("#sidebar"), scrim = $(".sb-scrim"), opener = $("[data-sidebar-open]");
    if (!side || !opener) return;
    function setOpen(open) {
      document.body.classList.toggle("sb-open", open);
      opener.setAttribute("aria-expanded", String(open));
      if (scrim) scrim.hidden = !open;
      if (open) { var first = $(".sb-nav a", side); if (first) first.focus(); } else if (document.activeElement && side.contains(document.activeElement)) { opener.focus(); }
    }
    opener.addEventListener("click", function () { setOpen(!document.body.classList.contains("sb-open")); });
    $$("[data-sidebar-close]").forEach(function (el) { el.addEventListener("click", function () { setOpen(false); }); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && document.body.classList.contains("sb-open")) setOpen(false); });
    var wide = window.matchMedia("(min-width: 1024px)");
    var onWide = function () { if (wide.matches) setOpen(false); };
    if (wide.addEventListener) wide.addEventListener("change", onWide);
  }

  /* ---------- search suggestions while typing (from /api/suggest, real listings and guides only) */
  function suggest() {
    var form = $("[data-suggest]");
    if (!form || !window.fetch) return;
    var input = $("input[type=search]", form), list = $(".suggest", form), timer = null, active = -1, last = "";
    function close() { list.hidden = true; list.innerHTML = ""; input.setAttribute("aria-expanded", "false"); input.removeAttribute("aria-activedescendant"); active = -1; }
    function setActive(i) {
      var items = $$("[role=option]", list);
      if (!items.length) return;
      active = (i + items.length) % items.length;
      items.forEach(function (li, n) { li.classList.toggle("active", n === active); li.setAttribute("aria-selected", String(n === active)); });
      input.setAttribute("aria-activedescendant", items[active].id);
    }
    function render(rows, q) {
      list.innerHTML = "";
      rows.concat([{ title: "Search everything for \u201c" + q + "\u201d", url: form.getAttribute("action") + "?q=" + encodeURIComponent(q), type: "", meta: "" }])
        .forEach(function (r, i) {
          var li = document.createElement("li"); li.id = "sg-" + i; li.setAttribute("role", "option"); li.setAttribute("aria-selected", "false");
          var a = document.createElement("a"); a.href = r.url; a.tabIndex = -1;
          if (r.type) { var t = document.createElement("span"); t.className = "sg-type"; t.textContent = r.type; a.appendChild(t); }
          var ti = document.createElement("span"); ti.className = "sg-title"; ti.textContent = r.title; a.appendChild(ti);
          if (r.meta) { var m = document.createElement("span"); m.className = "sg-meta"; m.textContent = r.meta; a.appendChild(m); }
          li.appendChild(a); list.appendChild(li);
        });
      list.hidden = false; input.setAttribute("aria-expanded", "true"); active = -1;
    }
    input.addEventListener("input", function () {
      var q = input.value.trim();
      clearTimeout(timer);
      if (q.length < 2) { close(); return; }
      timer = setTimeout(function () {
        last = q;
        fetch("/api/suggest?q=" + encodeURIComponent(q), { credentials: "same-origin" })
          .then(function (r) { return r.ok ? r.json() : []; })
          .then(function (rows) { if (q === last && input.value.trim() === q) render(rows, q); })
          .catch(close);
      }, 180);
    });
    input.addEventListener("keydown", function (e) {
      if (list.hidden) return;
      if (e.key === "ArrowDown") { e.preventDefault(); setActive(active + 1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); setActive(active - 1); }
      else if (e.key === "Enter" && active >= 0) { e.preventDefault(); window.location.href = $$("[role=option] a", list)[active].href; }
      else if (e.key === "Escape") { close(); }
    });
    document.addEventListener("click", function (e) { if (!form.contains(e.target)) close(); });
  }

  /* ---------- skeleton cards shown while results load */
  function skeletons(n) {
    var one = '<div class="opp sk-card" aria-hidden="true"><div class="skeleton sk-logo"></div><div class="sk-lines">' +
      '<div class="skeleton sk-l1"></div><div class="skeleton sk-l2"></div><div class="skeleton sk-l3"></div><div class="skeleton sk-l4"></div></div></div>';
    return new Array(n + 1).join(one);
  }

  /* ---------- home opportunities: tabs, filters, sort and pages load in place (plain links without JavaScript) */
  function liveResults() {
    var box = $("[data-live]");
    if (!box || !window.fetch || !window.DOMParser || !window.history || !history.pushState) return;
    function load(url, push) {
      var grid = $(".cards", box);
      box.setAttribute("aria-busy", "true");
      if (grid) grid.innerHTML = skeletons(6);
      var err = $(".live-error", box); if (err) err.remove();
      fetch(url, { credentials: "same-origin", headers: { "X-Requested-With": "fetch" } })
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
        .then(function (html) {
          var fresh = new DOMParser().parseFromString(html, "text/html").getElementById(box.id);
          if (!fresh) throw new Error("missing");
          box.innerHTML = fresh.innerHTML;
          box.removeAttribute("aria-busy");
          if (push) history.pushState({ live: true }, "", url);
          document.dispatchEvent(new CustomEvent("cs:refresh"));
          applyView(); popovers(); bindForms();
          var top = box.getBoundingClientRect().top;
          if (top < 0) box.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
          var status = $("[data-live-status]", box); if (status) status.focus({ preventScroll: true });
        })
        .catch(function () {
          box.removeAttribute("aria-busy");
          var g = $(".cards", box);
          var msg = document.createElement("div"); msg.className = "live-error"; msg.setAttribute("role", "alert");
          msg.innerHTML = "<strong>Opportunities could not be loaded.</strong> Check your connection and ";
          var a = document.createElement("a"); a.href = url; a.textContent = "try again"; msg.appendChild(a);
          if (g) { g.innerHTML = ""; g.parentNode.insertBefore(msg, g); } else box.appendChild(msg);
        });
    }
    function bindForms() {
      $$("form[data-live-form]", box).forEach(function (f) {
        f.addEventListener("submit", function (e) {
          e.preventDefault();
          var params = new URLSearchParams(new FormData(f));
          Array.from(params.keys()).forEach(function (k) { if (!params.get(k)) params.delete(k); });
          var qs = params.toString();
          var det = f.closest("details"); if (det) det.open = false;
          load(location.pathname + (qs ? "?" + qs : "") + "#" + box.id, true);
        });
      });
    }
    box.addEventListener("click", function (e) {
      var a = e.target.closest ? e.target.closest("a[data-live-link]") : null;
      if (!a || e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
      e.preventDefault();
      load(a.getAttribute("href"), true);
    });
    window.addEventListener("popstate", function () { load(location.pathname + location.search, false); });
    bindForms();
  }

  /* ---------- grid or list view for opportunity cards (remembered on this device) */
  function applyView() {
    var mode = store.get("cs_view", "grid");
    $$("[data-cards]").forEach(function (c) { c.classList.toggle("list-view", mode === "list"); });
    $$("[data-view]").forEach(function (b) { b.hidden = false; b.setAttribute("aria-pressed", String(b.getAttribute("data-view") === mode)); });
  }
  function viewToggle() {
    document.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("[data-view]") : null;
      if (!b) return;
      store.set("cs_view", b.getAttribute("data-view"));
      applyView();
    });
    applyView();
  }

  /* ---------- small pop-over panels built on <details>: close on outside click or Escape */
  function popovers() {
    $$("details.pop").forEach(function (d) {
      if (d.dataset.bound) return;
      d.dataset.bound = "1";
      document.addEventListener("click", function (e) { if (d.open && !d.contains(e.target)) d.open = false; });
      d.addEventListener("keydown", function (e) { if (e.key === "Escape" && d.open) { d.open = false; $("summary", d).focus(); } });
    });
  }

  /* ---------- notifications: dismissable, success messages fade after a while */
  function flashes() {
    $$("[data-flash]").forEach(function (f) {
      var close = $("[data-flash-close]", f);
      if (close) close.addEventListener("click", function () { f.remove(); });
      if (f.classList.contains("flash-success")) setTimeout(function () { if (f.parentNode) f.remove(); }, 7000);
    });
  }

  /* ---------- loading feedback on search and filter forms */
  function loadingForms() {
    $$("[data-search-form], .toolbar, .drawer").forEach(function (form) {
      if (form.tagName !== "FORM") return;
      form.addEventListener("submit", function () {
        var b = $("button[type=submit]", form);
        if (b) { b.classList.add("is-loading"); b.setAttribute("aria-busy", "true"); }
        var results = $(".results");
        if (results) { results.classList.add("is-loading"); results.setAttribute("aria-busy", "true"); var c = $(".cards", results); if (c) c.innerHTML = skeletons(6); }
      });
    });
    window.addEventListener("pageshow", function () {
      $$(".is-loading").forEach(function (el) { el.classList.remove("is-loading"); el.removeAttribute("aria-busy"); });
    });
  }

  /* ---------- hero tabs */
  function heroTabs() {
    var root = $("[data-hero-search]");
    if (!root) return;
    var tabs = $$(".tab", root);
    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(t.getAttribute("aria-controls"));
        panel.hidden = !on;
        if (on) { panel.classList.remove("panel-fade"); void panel.offsetWidth; panel.classList.add("panel-fade"); }
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(t); });
      t.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
          e.preventDefault();
          select(tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length], true);
        }
      });
    });
  }

  /* ---------- searchable country selector (enhances a native <select>) */
  function combos() {
    $$("[data-combo]").forEach(function (wrap, n) {
      var select = $("select", wrap);
      if (!select) return;
      var label = $("label", wrap);
      var listId = select.id + "-list";
      var input = document.createElement("input");
      input.className = "input";
      input.id = select.id + "-text";
      input.setAttribute("role", "combobox");
      input.setAttribute("aria-autocomplete", "list");
      input.setAttribute("aria-expanded", "false");
      input.setAttribute("aria-controls", listId);
      input.setAttribute("autocomplete", "off");
      input.placeholder = wrap.classList.contains("sf") ? "Any country" : "Type a country";
      var list = document.createElement("ul");
      list.className = "combo-list";
      list.id = listId;
      list.setAttribute("role", "listbox");
      list.hidden = true;
      var options = $$("option", select).map(function (o) { return { value: o.value, text: o.textContent.trim() }; });
      var current = options.filter(function (o) { return o.value === select.value; })[0];
      input.value = current && current.value ? current.text : "";
      select.hidden = true;
      select.setAttribute("aria-hidden", "true");
      select.tabIndex = -1;
      if (label) label.setAttribute("for", input.id);
      wrap.appendChild(input);
      wrap.appendChild(list);
      var active = -1, shown = [];

      function render() {
        var q = input.value.trim().toLowerCase();
        shown = options.filter(function (o) { return !q || o.text.toLowerCase().indexOf(q) !== -1 || o.value.toLowerCase() === q; }).slice(0, 60);
        list.innerHTML = "";
        if (!shown.length) {
          var li = document.createElement("li"); li.className = "group"; li.textContent = "No country matches"; list.appendChild(li);
        }
        shown.forEach(function (o, i) {
          var li = document.createElement("li");
          li.id = listId + "-" + i;
          li.setAttribute("role", "option");
          li.setAttribute("aria-selected", String(i === active));
          li.textContent = o.text;
          li.addEventListener("mousedown", function (e) { e.preventDefault(); choose(o); });
          list.appendChild(li);
        });
        input.setAttribute("aria-activedescendant", active >= 0 ? listId + "-" + active : "");
      }
      function open() { list.hidden = false; input.setAttribute("aria-expanded", "true"); render(); }
      function close() { list.hidden = true; input.setAttribute("aria-expanded", "false"); active = -1; }
      function choose(o) { select.value = o.value; input.value = o.value ? o.text : ""; close(); }

      input.addEventListener("focus", function () { input.select(); open(); });
      input.addEventListener("input", function () { active = 0; open(); });
      input.addEventListener("blur", function () {
        var exact = options.filter(function (o) { return o.text.toLowerCase() === input.value.trim().toLowerCase(); })[0];
        if (!input.value.trim()) select.value = "";
        else if (exact) select.value = exact.value;
        else { var cur = options.filter(function (o) { return o.value === select.value; })[0]; input.value = cur && cur.value ? cur.text : ""; }
        close();
      });
      input.addEventListener("keydown", function (e) {
        if (e.key === "ArrowDown") { e.preventDefault(); if (list.hidden) open(); active = Math.min(active + 1, shown.length - 1); render(); scrollActive(); }
        else if (e.key === "ArrowUp") { e.preventDefault(); active = Math.max(active - 1, 0); render(); scrollActive(); }
        else if (e.key === "Enter" && !list.hidden && active >= 0 && shown[active]) { e.preventDefault(); choose(shown[active]); }
        else if (e.key === "Escape") { close(); }
      });
      function scrollActive() { var el = document.getElementById(listId + "-" + active); if (el) el.scrollIntoView({ block: "nearest" }); }
    });
  }

  /* ---------- filter drawer */
  function drawer() {
    var wrap = $("[data-drawer]");
    if (!wrap) return;
    var openers = $$("[data-open-filters]");
    var panel = $(".drawer", wrap);
    var lastFocus = null;
    var wide = window.matchMedia("(min-width: 1280px)");
    function open(e) {
      if (e) e.preventDefault();
      if (wide.matches) {  // wide screens show the filters as a sidebar, not a drawer
        var first = $("input:not([type=hidden]), select", panel);
        panel.scrollIntoView({ block: "start" });
        if (first) first.focus({ preventScroll: true });
        return;
      }
      lastFocus = document.activeElement;
      wrap.classList.add("open");
      panel.setAttribute("role", "dialog"); panel.setAttribute("aria-modal", "true");
      requestAnimationFrame(function () { wrap.classList.add("shown"); });
      openers.forEach(function (b) { b.setAttribute("aria-expanded", "true"); });
      document.body.style.overflow = "hidden";
      setTimeout(function () { var f = $("input, select, button", panel); if (f) f.focus(); }, reduceMotion ? 0 : 60);
    }
    function close() {
      wrap.classList.remove("shown");
      panel.removeAttribute("role"); panel.removeAttribute("aria-modal");
      openers.forEach(function (b) { b.setAttribute("aria-expanded", "false"); });
      document.body.style.overflow = "";
      setTimeout(function () { wrap.classList.remove("open"); }, reduceMotion ? 0 : 240);
      if (lastFocus) lastFocus.focus();
    }
    openers.forEach(function (b) { b.addEventListener("click", open); });
    $$("[data-close-filters]", wrap).forEach(function (b) { b.addEventListener("click", close); });
    document.addEventListener("keydown", function (e) {
      if (!wrap.classList.contains("open")) return;
      if (e.key === "Escape") close();
      if (e.key === "Tab") {
        var f = $$("a[href], button, input, select, textarea", panel).filter(function (el) { return !el.disabled && el.offsetParent !== null; });
        if (!f.length) return;
        if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
      }
    });
    if (location.hash === "#filters") open();
  }

  function autosubmit() {
    $$("[data-autosubmit]").forEach(function (el) {
      el.addEventListener("change", function () { if (el.form.requestSubmit) el.form.requestSubmit(); else el.form.submit(); });
    });
  }

  /* ---------- short status message at the bottom of the screen */
  /* One stack for every message: they line up with a gap, close after 4 seconds (paused while hovered or focused) and have a close button. */
  function toastStack() {
    var st = $("[data-cs-toasts]");
    if (!st) { st = document.createElement("div"); st.className = "cs-toasts"; st.setAttribute("data-cs-toasts", ""); document.body.appendChild(st); }
    return st;
  }
  function toast(msg) {
    var t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status"); t.setAttribute("aria-live", "polite");
    var m = document.createElement("span"); m.textContent = msg; t.appendChild(m);
    var x = document.createElement("button"); x.type = "button"; x.className = "toast-x"; x.setAttribute("aria-label", "Close message"); x.textContent = "\u00d7"; t.appendChild(x);
    var timer, done = function () { clearTimeout(timer); t.remove(); }, arm = function () { clearTimeout(timer); timer = setTimeout(done, 4000); };
    x.addEventListener("click", done);
    ["mouseenter", "focusin"].forEach(function (e) { t.addEventListener(e, function () { clearTimeout(timer); }); });
    ["mouseleave", "focusout"].forEach(function (e) { t.addEventListener(e, arm); });
    var st = toastStack(); st.appendChild(t); while (st.children.length > 4) st.firstChild.remove();
    arm();
  }

  /* ---------- saved opportunities (this device only) */
  function saved() {
    var KEY = "cs_saved";
    var ids = store.get(KEY, []);
    function sync() {
      $$("[data-save-id]").forEach(function (b) {
        var on = ids.indexOf(Number(b.getAttribute("data-save-id"))) !== -1;
        b.setAttribute("aria-pressed", String(on));
        var t = $("[data-save-text]", b);
        if (t) t.textContent = on ? "Saved" : (t.getAttribute("data-off") || "Save");
      });
      $$("[data-saved-count]").forEach(function (c) { c.textContent = ids.length ? String(ids.length) : ""; });
      $$("[data-saved-total]").forEach(function (c) { c.textContent = String(ids.length); });
    }
    document.addEventListener("cs:refresh", sync);
    window.addEventListener("storage", function (e) {            // another tab changed the saved list: update this tab's counter and buttons
      if (e.key !== KEY && e.key !== null) return;
      ids = store.get(KEY, []);
      sync();
      if ($("[data-saved-list]")) renderSaved();
    });
    document.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("[data-save-id]") : null;
      if (!b) return;
      e.preventDefault();
      var id = Number(b.getAttribute("data-save-id"));
      var i = ids.indexOf(id);
      if (i === -1) ids.push(id); else ids.splice(i, 1);
      store.set(KEY, ids);
      sync();
      toast(i === -1 ? "Saved on this device. Find it under Saved at the top." : "Removed from Saved.");
      if ($("[data-saved-list]")) renderSaved();
    });
    sync();
    if ($("[data-saved-list]")) renderSaved();

    function svgIcon(name) {
      return '<svg class="icon" aria-hidden="true"><use href="#i-' + name + '"/></svg>';
    }
    function renderSaved() {
      var box = $("[data-saved-list]");
      if (!ids.length) {
        box.innerHTML = "";
        var p = document.createElement("div"); p.className = "empty";
        var ic = document.createElement("div"); ic.className = "empty-ico"; ic.innerHTML = svgIcon("bookmark");
        var h = document.createElement("h2"); h.textContent = "Nothing saved yet";
        var t = document.createElement("p"); t.textContent = "Tap Save on any scholarship, job or internship to keep it here with its deadline. Saved items stay on this phone or computer only.";
        var a = document.createElement("a"); a.className = "btn btn-primary"; a.href = "/scholarships"; a.textContent = "Browse scholarships";
        var a2 = document.createElement("a"); a2.className = "btn btn-ghost"; a2.href = "/jobs"; a2.textContent = "Browse jobs and internships";
        var row = document.createElement("div"); row.className = "form-actions"; row.style.justifyContent = "center";
        row.appendChild(a); row.appendChild(a2);
        p.appendChild(ic); p.appendChild(h); p.appendChild(t); p.appendChild(row); box.appendChild(p);
        return;
      }
      if (!box.querySelector(".deadline-list")) {
        box.innerHTML = "";
        for (var k = 0; k < Math.min(ids.length, 4); k++) { var sk = document.createElement("div"); sk.className = "skeleton sk-row"; box.appendChild(sk); }
        box.setAttribute("aria-busy", "true");
      }
      fetch("/api/opportunities?ids=" + ids.join(","), { credentials: "same-origin" })
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (items) {
          items.sort(function (a, b) { return (a.deadline_utc || "9999").localeCompare(b.deadline_utc || "9999"); });
          box.innerHTML = "";
          box.removeAttribute("aria-busy");
          var open = items.filter(function (o) { return o.state !== "closed"; }).length;
          var soon = items.filter(function (o) { return o.state === "closing"; }).length;
          var sum = document.createElement("div"); sum.className = "saved-summary";
          [[items.length, "saved"], [open, "still open"], [soon, "closing within 14 days"]].forEach(function (pair) {
            var d = document.createElement("div"); var b = document.createElement("b"); b.textContent = String(pair[0]);
            d.appendChild(b); d.appendChild(document.createTextNode(pair[1])); sum.appendChild(d);
          });
          box.appendChild(sum);
          var ol = document.createElement("ol"); ol.className = "deadline-list";
          items.forEach(function (o) {
            var li = document.createElement("li");
            var d = document.createElement("div"); d.className = "dl-date";
            var b = document.createElement("b"); b.textContent = o.deadline_human ? o.deadline_human.split(" ")[0] : "—";
            var s = document.createElement("span"); s.textContent = o.deadline_human ? o.deadline_human.split(" ").slice(1).join(" ") : "no date";
            d.appendChild(b); d.appendChild(s);
            var body = document.createElement("div"); body.className = "dl-body";
            var a = document.createElement("a"); a.href = o.path; a.textContent = o.title;
            var m = document.createElement("span"); m.className = "muted"; m.textContent = (o.country_flag ? o.country_flag + " " : "") + o.organization;
            body.appendChild(a); body.appendChild(m);
            var badge = document.createElement("span"); badge.className = "badge b-" + o.state;
            badge.textContent = o.state_label + (o.days_left !== null && o.state !== "closed" ? " · " + o.days_left + " days left" : "");
            var rm = document.createElement("button"); rm.type = "button"; rm.className = "save-btn"; rm.setAttribute("data-save-id", o.id);
            rm.setAttribute("aria-pressed", "true"); rm.setAttribute("aria-label", "Remove " + o.title + " from saved");
            rm.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-bookmark"/></svg>';
            li.appendChild(d); li.appendChild(body); li.appendChild(badge); li.appendChild(rm);
            ol.appendChild(li);
          });
          if (items.length < ids.length) {
            var note = document.createElement("p"); note.className = "muted";
            note.textContent = "Some saved items are no longer listed and were hidden.";
            box.appendChild(note);
          }
          box.appendChild(ol);
        })
        .catch(function () {
          box.removeAttribute("aria-busy");
          box.innerHTML = "";
          var p = document.createElement("div"); p.className = "empty";
          var h = document.createElement("h2"); h.textContent = "We couldn't load your saved opportunities";
          var t = document.createElement("p"); t.textContent = "Check your internet connection and try again. Your saved list is still on this device.";
          var b = document.createElement("button"); b.type = "button"; b.className = "btn btn-ghost"; b.textContent = "Try again";
          b.addEventListener("click", renderSaved);
          p.appendChild(h); p.appendChild(t); p.appendChild(b); box.appendChild(p);
        });
    }
  }

  /* ---------- show deadlines in the visitor's own time zone */
  function localTimes() {
    var fmt;
    try { fmt = new Intl.DateTimeFormat(undefined, { weekday: "short", day: "numeric", month: "short", hour: "numeric", minute: "2-digit", timeZoneName: "short" }); }
    catch (e) { return; }
    $$("time[data-local]").forEach(function (t) {
      var d = new Date(t.getAttribute("datetime"));
      if (isNaN(d)) return;
      t.textContent = "Your time: " + fmt.format(d);
    });
  }

  /* ---------- reveal sections on scroll */
  function reveal() {
    var els = $$(".reveal");
    if (!("IntersectionObserver" in window) || reduceMotion) { els.forEach(function (e) { e.classList.add("in"); }); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    els.forEach(function (e) { io.observe(e); });
    setTimeout(function () { els.forEach(function (e) { e.classList.add("in"); }); }, 2500);
  }

  /* ---------- copy link, and the phone's own share sheet where available */
  function shareButtons() {
    $$("[data-copy]").forEach(function (b) {
      b.addEventListener("click", function () {
        var url = b.getAttribute("data-copy"), label = $("[data-copy-text]", b);
        function done() { b.classList.add("copied"); if (label) label.textContent = "Link copied"; setTimeout(function () { b.classList.remove("copied"); if (label) label.textContent = "Copy link"; }, 2500); }
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () { window.prompt("Copy this link:", url); });
        else window.prompt("Copy this link:", url);
      });
    });
    if (navigator.share) {
      $$(".share-bar").forEach(function (bar) {
        var copy = $("[data-copy]", bar);
        if (!copy) return;
        var b = document.createElement("button");
        b.type = "button"; b.className = "share-btn"; b.setAttribute("aria-label", "More sharing options");
        b.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-share"/></svg><span>More</span>';
        b.addEventListener("click", function () { navigator.share({ title: document.title, url: copy.getAttribute("data-copy") }).catch(function () {}); });
        bar.appendChild(b);
      });
    }
  }

  /* ---------- table of contents for guides, built from the article's headings */
  function articleToc() {
    var nav = $("[data-toc]"), art = $("[data-article]");
    if (!nav || !art) return;
    var heads = $$("h2", art);
    if (heads.length < 3) return;
    var ol = $("ol", nav), used = {};
    heads.forEach(function (h) {
      var id = h.textContent.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60) || "section";
      while (used[id]) id += "-2";
      used[id] = 1; h.id = id;
      var li = document.createElement("li"), a = document.createElement("a");
      a.href = "#" + id; a.textContent = h.textContent.replace(/^\d+\.\s*/, ""); a.dir = "auto";
      li.appendChild(a); ol.appendChild(li);
    });
    nav.hidden = false;
  }

  /* ---------- highlight the current section in the detail page contents */
  function toc() {
    var links = $$(".toc a, .quick-links a, .doc-tabs a, .toc-box a, .ap-toc a");
    if (!links.length || !("IntersectionObserver" in window)) return;
    var map = {};
    links.forEach(function (a) {
      var id = (a.getAttribute("href") || "").split("#")[1];
      if (id) (map[id] = map[id] || []).push(a);
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) { a.classList.remove("current"); a.removeAttribute("aria-current"); });
        (map[en.target.id] || []).forEach(function (a) {
          a.classList.add("current"); a.setAttribute("aria-current", "location");
          var bar = a.closest(".doc-tabs");
          if (bar && bar.scrollWidth > bar.clientWidth) bar.scrollLeft = a.offsetLeft - 24;
        });
      });
    }, { rootMargin: "-25% 0px -65% 0px" });
    Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
  }

  /* ---------- consent, analytics and ads (nothing from Google is requested until the visitor allows it) */
  function consent() {
    var body = document.body;
    var gtm = body.getAttribute("data-gtm"), ga = body.getAttribute("data-ga"), ads = body.getAttribute("data-adsense");
    var bar = $("[data-cookie-bar]");
    var KEY = "cs_consent_v2", VERSION = 2, MAX_AGE = 180 * 86400000;   // a choice is remembered on this device for 180 days, then we ask again
    var wantsAnalytics = !!(gtm || ga), wantsAds = !!ads || !!window.csMonetag;   // the Monetag ad network (monetag.js) is covered by the same "advertising" choice
    var loaded = { analytics: false, ads: false, adsense: false };
    var opener = null;
    store.del("cs_consent");                                            // the old yes/no key of the previous banner
    if (!wantsAnalytics && !wantsAds) return;

    function readChoice() {
      var c = store.get(KEY, null), now = Date.now();
      if (!c || c.v !== VERSION || typeof c.t !== "number" || c.t > now + 86400000 || now - c.t > MAX_AGE) return null;
      return { analytics: c.analytics === true, ads: c.ads === true };
    }
    function gtag() { window.dataLayer.push(arguments); }               // gtag() must push the arguments object, not an array
    function inject(src, crossOrigin) {
      var s = document.createElement("script"); s.async = true; s.src = src;
      if (crossOrigin) s.crossOrigin = crossOrigin;
      document.head.appendChild(s);
    }
    // Remove Google's measurement cookies (set by script, so script can remove them): when analytics was not allowed, or was switched off.
    function clearGoogleCookies() {
      var host = location.hostname, parts = host.split("."), domains = ["", host, "." + host];
      for (var i = 1; i < parts.length - 1; i++) domains.push("." + parts.slice(i).join("."));
      document.cookie.split(";").forEach(function (c) {
        var name = c.split("=")[0].replace(/^\s+|\s+$/g, "");
        if (!/^(_ga|_ga_.+|_gid|_gat.*|_gcl_.+|_gac_.+|_dc_gtm_.+)$/.test(name)) return;
        domains.forEach(function (d) {
          document.cookie = name + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/" + (d ? "; domain=" + d : "");
        });
      });
    }
    function loadAnalytics(choice) {
      if (loaded.analytics) return;
      loaded.analytics = true;
      window.dataLayer = window.dataLayer || [];
      // Consent Mode: storage is denied by default; analytics (and ads, only if allowed) is granted before any tag runs.
      gtag("consent", "default", { analytics_storage: "denied", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
      var ok = choice.ads ? "granted" : "denied";
      gtag("consent", "update", { analytics_storage: "granted", ad_storage: ok, ad_user_data: ok, ad_personalization: ok });
      if (gtm) {
        window.dataLayer.push({ "gtm.start": new Date().getTime(), event: "gtm.js" });
        inject("https://www.googletagmanager.com/gtm.js?id=" + encodeURIComponent(gtm));
      } else if (ga) {
        inject("https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(ga));
        gtag("js", new Date());
        gtag("config", ga, { anonymize_ip: true });
      }
      analyticsEvents();
    }
    function loadAds() {
      if (window.csMonetag) { loaded.ads = true; window.csMonetag.load(); }   // Monetag formats; monetag.js decides which ones this page gets
      if (loaded.adsense || !ads || !$$("ins.adsbygoogle").length) return;
      loaded.ads = loaded.adsense = true;
      inject("https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + encodeURIComponent(ads), "anonymous");
      $$("ins.adsbygoogle").forEach(function () { (window.adsbygoogle = window.adsbygoogle || []).push({}); });
    }

    function apply(choice) {
      var revoke = (loaded.analytics && !choice.analytics) || (loaded.ads && !choice.ads);
      store.set(KEY, { v: VERSION, analytics: !!choice.analytics, ads: !!choice.ads, t: Date.now() });
      if (bar) bar.hidden = true;
      if (revoke) { clearGoogleCookies(); location.reload(); return; }   // reload so the Google scripts are gone from this page too
      if (!choice.analytics) clearGoogleCookies();
      if (choice.analytics && wantsAnalytics) loadAnalytics(choice);
      if (choice.ads && wantsAds) loadAds();
      if (opener && opener.focus) { opener.focus(); opener = null; }
    }

    var current = readChoice();
    if (current) {
      if (current.analytics && wantsAnalytics) loadAnalytics(current); else clearGoogleCookies();
      if (current.ads && wantsAds) loadAds();
    } else {
      clearGoogleCookies();   // cookies left by an earlier version of the site that loaded analytics without asking
    }
    if (!bar) return;

    var panel = $("[data-cb-panel]", bar), actions = $("[data-cb-actions]", bar), settingsBtn = $("[data-consent-settings]", bar);
    function boxes() { return $$("[data-consent-category]", bar); }
    function showSettings(on) {
      panel.hidden = !on; actions.hidden = on;
      settingsBtn.setAttribute("aria-expanded", on ? "true" : "false");
    }
    function open(withSettings) {
      var c = readChoice() || { analytics: false, ads: false };
      boxes().forEach(function (b) { b.checked = c[b.getAttribute("data-consent-category")] === true; });
      showSettings(!!withSettings);
      bar.hidden = false;
      var t = $("#cb-title", bar); if (t) t.focus();
    }
    bar.addEventListener("click", function (e) {
      var t = e.target.closest ? e.target.closest("button") : null;
      if (!t) return;
      if (t.hasAttribute("data-consent-accept")) apply({ analytics: wantsAnalytics, ads: wantsAds });
      else if (t.hasAttribute("data-consent-reject")) apply({ analytics: false, ads: false });
      else if (t.hasAttribute("data-consent-settings")) open(true);
      else if (t.hasAttribute("data-consent-save")) {
        var c = { analytics: false, ads: false };
        boxes().forEach(function (b) { c[b.getAttribute("data-consent-category")] = b.checked; });
        apply(c);
      }
    });
    $$("[data-open-consent]").forEach(function (b) {
      b.addEventListener("click", function () { opener = b; open(true); });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !bar.hidden && readChoice()) { bar.hidden = true; if (opener && opener.focus) { opener.focus(); opener = null; } }
    });
    if (!current) { showSettings(false); bar.hidden = false; }          // first visit (or the 180 days are over): ask, without moving focus
  }

  function focusErrors() {
    var e = $("[data-focus]");
    if (e) e.focus();
  }

  /* ---------- measurement events pushed to the dataLayer (read by Google Tag Manager if a tag is set up for them).
     Only public facts are sent: the page path, the kind of listing, the destination domain and the referring AI
     assistant's name. No cookies, addresses, form data or user identifiers. */
  function analyticsEvents() {
    var dl = (window.dataLayer = window.dataLayer || []);
    var assistants = {
      "chatgpt.com": "chatgpt", "chat.openai.com": "chatgpt", "perplexity.ai": "perplexity", "www.perplexity.ai": "perplexity",
      "gemini.google.com": "gemini", "copilot.microsoft.com": "copilot", "claude.ai": "claude"
    };
    function kindOf(path) { return path.indexOf("/scholarships/") === 0 ? "scholarship" : (path.indexOf("/jobs/") === 0 || path.indexOf("/internships/") === 0) ? "job" : "other"; }

    // A visit that arrives from an AI assistant (its referrer, or the utm_source it adds to links): once per tab session.
    var source = "", host = "";
    try { host = document.referrer ? new URL(document.referrer).hostname.toLowerCase() : ""; } catch (e) { host = ""; }
    if (assistants[host]) source = assistants[host];
    try {
      var utm = (new URLSearchParams(location.search).get("utm_source") || "").toLowerCase();
      if (!source && assistants[utm]) source = assistants[utm];
    } catch (e) { /* old browser: referrer only */ }
    if (source) {
      var seen = false;
      try { seen = sessionStorage.getItem("cs_ai_ref") === "1"; sessionStorage.setItem("cs_ai_ref", "1"); } catch (e) { /* storage blocked */ }
      if (!seen) dl.push({ event: "ai_referral", ai_source: source, landing_path: location.pathname });
    }

    // A click on the official application link of a listing.
    document.addEventListener("click", function (e) {
      var a = e.target && e.target.closest ? e.target.closest(".apply-panel a[href^='http'], a.btn-primary[target='_blank'][href^='http']") : null;
      if (!a) return;
      var dest = "";
      try { dest = new URL(a.href).hostname; } catch (err) { return; }
      if (dest === location.hostname) return;
      dl.push({ event: "apply_click", listing_kind: kindOf(location.pathname), listing_path: location.pathname, destination_domain: dest });
    });
  }

  /* ---------- comparison tables: click a column heading to sort; the table is complete and readable without this script */
  function sortableTables() {
    $$("table.sortable").forEach(function (table) {
      var body = table.tBodies[0];
      if (!body) return;
      $$("thead th[data-sort]", table).forEach(function (th) {
        var col = th.cellIndex, btn = document.createElement("button");
        btn.type = "button"; btn.className = "sort-btn";
        btn.innerHTML = th.innerHTML + ' <span class="sort-ind" aria-hidden="true"></span>';
        th.textContent = ""; th.appendChild(btn); th.setAttribute("aria-sort", "none");
        btn.addEventListener("click", function () {
          var dir = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
          $$("thead th[aria-sort]", table).forEach(function (o) { o.setAttribute("aria-sort", "none"); });
          th.setAttribute("aria-sort", dir);
          var key = function (r) { var c = r.cells[col]; return (c.getAttribute("data-sort") || c.textContent).trim().toLowerCase(); };
          var rows = Array.prototype.slice.call(body.rows);
          rows.sort(function (a, b) { var x = key(a), y = key(b); return (x < y ? -1 : x > y ? 1 : 0) * (dir === "ascending" ? 1 : -1); });
          rows.forEach(function (r) { body.appendChild(r); });
        });
      });
    });
    // A table wider than its box scrolls sideways: let keyboard users reach and scroll it. (Narrow screens show cards, which do not scroll.)
    function scrollRegions() {
      $$(".cmp-wrap").forEach(function (w) {
        if (w.scrollWidth > w.clientWidth + 1) {
          w.setAttribute("tabindex", "0"); w.setAttribute("role", "region");
          w.setAttribute("aria-label", "Table: scroll sideways to see every column");
        } else {
          ["tabindex", "role", "aria-label"].forEach(function (a) { w.removeAttribute(a); });
        }
      });
    }
    scrollRegions();
    window.addEventListener("resize", scrollRegions);
  }
})();
