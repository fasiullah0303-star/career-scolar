/* Career Scholar front-end. No framework; every feature degrades to plain HTML. */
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
    navToggle(); heroTabs(); combos(); drawer(); autosubmit(); saved(); localTimes(); reveal(); toc(); consent(); cvBuilder(); focusErrors();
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
      input.placeholder = "Type a country";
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
    function open(e) {
      if (e) e.preventDefault();
      lastFocus = document.activeElement;
      wrap.classList.add("open");
      requestAnimationFrame(function () { wrap.classList.add("shown"); });
      openers.forEach(function (b) { b.setAttribute("aria-expanded", "true"); });
      document.body.style.overflow = "hidden";
      setTimeout(function () { var f = $("input, select, button", panel); if (f) f.focus(); }, reduceMotion ? 0 : 60);
    }
    function close() {
      wrap.classList.remove("shown");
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
    $$("[data-autosubmit]").forEach(function (el) { el.addEventListener("change", function () { el.form.submit(); }); });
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
        if (t) t.textContent = on ? "Saved" : "Save";
      });
      $$("[data-saved-count]").forEach(function (c) { c.textContent = ids.length ? String(ids.length) : ""; });
    }
    document.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("[data-save-id]") : null;
      if (!b) return;
      e.preventDefault();
      var id = Number(b.getAttribute("data-save-id"));
      var i = ids.indexOf(id);
      if (i === -1) ids.push(id); else ids.splice(i, 1);
      store.set(KEY, ids);
      sync();
      if ($("[data-saved-list]")) renderSaved();
    });
    sync();
    if ($("[data-saved-list]")) renderSaved();

    function renderSaved() {
      var box = $("[data-saved-list]");
      if (!ids.length) {
        box.innerHTML = "";
        var p = document.createElement("div"); p.className = "empty";
        var h = document.createElement("h2"); h.textContent = "Nothing saved yet";
        var t = document.createElement("p"); t.textContent = "Tap the bookmark on any scholarship or job to keep it here with its deadline.";
        var a = document.createElement("a"); a.className = "btn btn-primary"; a.href = "/scholarships"; a.textContent = "Browse scholarships";
        p.appendChild(h); p.appendChild(t); p.appendChild(a); box.appendChild(p);
        return;
      }
      fetch("/api/opportunities?ids=" + ids.join(","), { credentials: "same-origin" })
        .then(function (r) { return r.json(); })
        .then(function (items) {
          items.sort(function (a, b) { return (a.deadline_utc || "9999").localeCompare(b.deadline_utc || "9999"); });
          box.innerHTML = "";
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
        .catch(function () { box.textContent = "We couldn't load your saved items. Check your connection and refresh."; });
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

  /* ---------- highlight the current section in the detail page contents */
  function toc() {
    var links = $$(".toc a");
    if (!links.length || !("IntersectionObserver" in window)) return;
    var map = {};
    links.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { links.forEach(function (a) { a.classList.remove("current"); }); var a = map[en.target.id]; if (a) a.classList.add("current"); }
      });
    }, { rootMargin: "-20% 0px -70% 0px" });
    Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
  }

  /* ---------- consent, analytics and ads (loaded only after "Accept") */
  function consent() {
    var body = document.body;
    var ga = body.getAttribute("data-ga"), ads = body.getAttribute("data-adsense");
    var reset = $("[data-reset-consent]");
    if (reset) reset.addEventListener("click", function () { store.del("cs_consent"); location.reload(); });
    if (!ga && !ads) return;
    var choice = store.get("cs_consent", null);
    var bar = $("[data-cookie-bar]");
    if (choice === "yes") load();
    else if (choice === null && bar) {
      bar.hidden = false;
      $$("[data-consent]", bar).forEach(function (b) {
        b.addEventListener("click", function () {
          var v = b.getAttribute("data-consent");
          store.set("cs_consent", v);
          bar.hidden = true;
          if (v === "yes") load();
        });
      });
    }
    function load() {
      if (ga) {
        var s = document.createElement("script"); s.async = true; s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(ga);
        document.head.appendChild(s);
        window.dataLayer = window.dataLayer || [];
        window.gtag = function () { window.dataLayer.push(arguments); };
        window.gtag("js", new Date());
        window.gtag("config", ga, { anonymize_ip: true });
      }
      if (ads && $$("ins.adsbygoogle").length) {
        var a = document.createElement("script"); a.async = true; a.crossOrigin = "anonymous";
        a.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + encodeURIComponent(ads);
        document.head.appendChild(a);
        $$("ins.adsbygoogle").forEach(function () { (window.adsbygoogle = window.adsbygoogle || []).push({}); });
      }
    }
  }

  /* ---------- CV builder (data never leaves the browser) */
  function cvBuilder() {
    var root = $("[data-cv]");
    if (!root) return;
    var KEY = "cs_cv_draft";
    var form = $("[data-cv-form]", root), preview = $("[data-preview]", root), status = $("[data-cv-status]", root);
    form.addEventListener("submit", function (e) { e.preventDefault(); });
    var data = store.get(KEY, {});

    $$("[data-list]", root).forEach(function (fs) {
      var key = fs.getAttribute("data-list"), items = $("[data-items]", fs), tpl = $("template", fs);
      function add(values) {
        var node = tpl.content.firstElementChild.cloneNode(true);
        $$("[data-f]", node).forEach(function (el, i) {
          var id = key + "-" + Date.now() + "-" + Math.random().toString(36).slice(2, 6) + "-" + i;
          el.id = id;
          var lab = el.parentNode.querySelector("label"); if (lab) lab.setAttribute("for", id);
          el.value = (values && values[el.getAttribute("data-f")]) || "";
        });
        $("[data-remove]", node).addEventListener("click", function () { node.remove(); save(); });
        items.appendChild(node);
      }
      (data[key] && data[key].length ? data[key] : [null]).forEach(add);
      $("[data-add]", fs).addEventListener("click", function () { add(null); var last = items.lastElementChild; if (last) $("input", last).focus(); });
    });
    $$("[data-k]", form).forEach(function (el) { el.value = data[el.getAttribute("data-k")] || ""; });

    var timer;
    form.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(save, 300); });
    function collect() {
      var d = {};
      $$("[data-k]", form).forEach(function (el) { d[el.getAttribute("data-k")] = el.value.trim(); });
      $$("[data-list]", root).forEach(function (fs) {
        d[fs.getAttribute("data-list")] = $$(".cv-entry", fs).map(function (en) {
          var o = {}; $$("[data-f]", en).forEach(function (el) { o[el.getAttribute("data-f")] = el.value.trim(); }); return o;
        }).filter(function (o) { return o.a || o.b || o.c || o.d; });
      });
      return d;
    }
    function save() { var d = collect(); store.set(KEY, d); draw(d); if (status) status.textContent = "Saved on this device."; }
    function el(tag, text, cls) { var e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; }
    function lines(v) { return (v || "").split("\n").map(function (s) { return s.trim(); }).filter(Boolean); }
    function draw(d) {
      preview.innerHTML = "";
      if (!d.name && !d.email && !(d.education || []).length) { preview.appendChild(el("p", "Your CV preview will appear here as you type.", "muted")); return; }
      preview.appendChild(el("h2", d.name || "Your name"));
      preview.appendChild(el("div", [d.email, d.phone, d.city, d.link].filter(Boolean).join("  ·  "), "contact"));
      if (d.summary) { preview.appendChild(el("h3", "Profile")); preview.appendChild(el("p", d.summary)); }
      [["education", "Education"], ["experience", "Experience"]].forEach(function (pair) {
        var list = d[pair[0]] || [];
        if (!list.length) return;
        preview.appendChild(el("h3", pair[1]));
        list.forEach(function (o) {
          var row = el("div", null, "row"); row.appendChild(el("span", o.a)); row.appendChild(el("span", o.c));
          preview.appendChild(row);
          if (o.b) preview.appendChild(el("div", o.b, "sub"));
          if (o.d) preview.appendChild(el("p", o.d));
        });
      });
      [["pubs", "Publications and presentations"], ["awards", "Awards and scholarships"], ["skills", "Skills and languages"], ["refs", "Referees"]].forEach(function (pair) {
        var ls = lines(d[pair[0]]);
        if (!ls.length) return;
        preview.appendChild(el("h3", pair[1]));
        var ul = el("ul"); ls.forEach(function (l) { ul.appendChild(el("li", l)); }); preview.appendChild(ul);
      });
    }
    draw(collect());
    $("[data-print]", root).addEventListener("click", function () { window.print(); });
    $("[data-clear]", root).addEventListener("click", function () {
      if (!form.hasAttribute("data-confirm")) { form.setAttribute("data-confirm", "1"); status.textContent = "Press 'Clear everything' again to delete your draft from this device."; return; }
      store.del(KEY); location.reload();
    });
  }

  function focusErrors() {
    var e = $("[data-focus]");
    if (e) e.focus();
  }
})();
