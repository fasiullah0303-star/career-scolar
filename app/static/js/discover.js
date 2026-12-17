/* Discover 2.0: the student-first scholarship experience. Plain JavaScript, no dependencies.
   Rules: every value from the server or storage is inserted with textContent (never as markup); eligibility and match percentages are
   calculated on the server only (this file only displays them); the profile never goes into a URL. Browser storage keys:
   cs_profile (profile), cs_saved (saved ids), cs_recent (recently viewed ids), cs_compare (ids chosen to compare), cs_reminders (on-device reminders). */
(function () {
  "use strict";
  var root = document.querySelector("[data-dc-page]");
  if (!root) return;
  var PAGE = root.getAttribute("data-dc-page"), CSRF = root.getAttribute("data-csrf") || "";
  var K = { profile: "cs_profile", saved: "cs_saved", recent: "cs_recent", compare: "cs_compare", reminders: "cs_reminders" };
  var SVGNS = "http://www.w3.org/2000/svg";

  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); }
  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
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
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) { var e = new Error(j.error || "Something went wrong. Please try again."); e.fields = j.fields; throw e; } return j; }); });
  }
  function discover(body) { return api("discover", body); }
  function list(k) { var v = get(k, []); return Array.isArray(v) ? v.filter(function (x) { return typeof x === "number"; }) : []; }
  function profile() { var p = get(K.profile, {}); return p && typeof p === "object" ? p : {}; }
  function setRing(svg, pct) { var fg = svg.querySelector(".dc-ring-fg"); if (fg) fg.setAttribute("stroke-dasharray", (Math.max(0, Math.min(100, pct)) * 2.827).toFixed(1) + " 282.7"); }

  /* ---------- saved / recent / compare / reminders ---------- */
  function isSaved(id) { return list(K.saved).indexOf(id) >= 0; }
  function toggleSaved(id) {
    var l = list(K.saved), i = l.indexOf(id);
    if (i >= 0) l.splice(i, 1); else l.push(id);
    put(K.saved, l); paintSavedCount(); return i < 0;
  }
  function paintSavedCount() {
    var n = list(K.saved).length;
    $$("[data-dc-saved-count]").forEach(function (b) { b.textContent = String(n); b.hidden = n === 0; });
  }
  function viewed(id) { var l = list(K.recent).filter(function (x) { return x !== id; }); l.unshift(id); put(K.recent, l.slice(0, 12)); }
  function localReminders() { var r = get(K.reminders, {}); return r && typeof r === "object" && !Array.isArray(r) ? r : {}; }
  function setLocalReminder(id, days) { var r = localReminders(); if (days) r[id] = days; else delete r[id]; put(K.reminders, r); }

  /* ---------- profile completion (a plain count of the answers given; nothing estimated) ---------- */
  var ITEMS = [
    ["Degree level", function (p) { return !!p.desired_degree; }], ["Subject and field", function (p) { return !!(p.subjects && p.subjects.length); }],
    ["Nationality", function (p) { return !!p.nationality; }], ["Education details", function (p) { return !!p.completed; }],
    ["CGPA / marks", function (p) { return !!(p.grading_scale && p.grade !== null && p.grade !== undefined && p.grade !== ""); }],
    ["Study countries", function (p) { return !!(p.countries && p.countries.length); }],
    ["Language test", function (p) { return p.ielts_status === "have" || p.toefl_status === "have" || p.ielts_status === "planned" || p.toefl_status === "planned" || !!p.english_medium; }],
    ["Funding preferences", function (p) { return !!(p.funding && p.funding.length); }],
    ["Achievements", function (p) { return !!(p.achievements || p.research_experience || p.work_experience); }]
  ];
  function completion(p) {
    var done = ITEMS.filter(function (it) { return it[1](p); }).length;
    return { pct: Math.round(100 * done / ITEMS.length), items: ITEMS.map(function (it) { return [it[0], it[1](p)]; }) };
  }
  function paintCompletion() {
    var c = completion(profile());
    $$("[data-dc-pct]").forEach(function (b) { var svg = b.parentNode.querySelector(".dc-ring"); if (svg) setRing(svg, c.pct); b.textContent = c.pct + "%"; });
    var ul = $("[data-dc-pc-list]");
    if (ul) {
      clear(ul);
      [0, 2, 3, 6].forEach(function (i) { var it = c.items[i]; ul.appendChild(h("li", { class: it[1] ? "dc-done" : "dc-todo", text: it[0] })); });
      var link = $("[data-dc-pc-link]"); if (link) link.textContent = c.pct === 100 ? "Edit profile" : "Complete profile";
    }
    return c;
  }

  /* ---------- cards ---------- */
  function ringSvg(pct) {
    var svg = document.createElementNS(SVGNS, "svg");
    svg.setAttribute("viewBox", "0 0 100 100"); svg.setAttribute("class", "dc-ring"); svg.setAttribute("aria-hidden", "true");
    [["dc-ring-bg", null], ["dc-ring-fg", "0 282.7"]].forEach(function (x) {
      var c = document.createElementNS(SVGNS, "circle");
      c.setAttribute("class", x[0]); c.setAttribute("cx", "50"); c.setAttribute("cy", "50"); c.setAttribute("r", "45");
      if (x[1]) { c.setAttribute("stroke-dasharray", x[1]); c.setAttribute("transform", "rotate(-90 50 50)"); }
      svg.appendChild(c);
    });
    setRing(svg, pct); return svg;
  }
  function countdown(c) {
    if (c.closed) return "Closed";
    if (c.days_left === null || c.days_left === undefined) return "";
    return c.days_left === 0 ? "Closes today" : c.days_left + " day" + (c.days_left === 1 ? "" : "s") + " left";
  }
  function matchBadge(m) {
    if (m.percent === null || m.percent === undefined) return h("div", { class: "dc-match dc-match-none" }, h("span", { class: "dc-match-lbl", text: "Add your profile for a match %" }));
    return h("div", { class: "dc-match", title: "Preference match from " + m.factors + " factor" + (m.factors === 1 ? "" : "s") },
      h("div", { class: "dc-ring-wrap dc-ring-xs" }, ringSvg(m.percent), h("b", { text: m.percent + "%" })),
      h("span", { class: "dc-match-lbl", text: "Match" }));
  }
  function mark(fit) { return fit >= 0.99 ? "\u2713" : fit <= 0.01 ? "\u2717" : "~"; }
  function whyBox(c) {
    var m = c.match, d = h("details", { class: "dc-details" }, h("summary", { text: "Why this match" }));
    if (m.breakdown.length) {
      var ul = h("ul", { class: "dc-brk" });
      m.breakdown.forEach(function (b) { ul.appendChild(h("li", {}, h("b", { class: "dc-fit", text: mark(b.fit) }), h("span", {}, h("strong", { text: b.label + ": " }), b.text))); });
      d.appendChild(ul);
    } else d.appendChild(h("p", { class: "dc-muted", text: "Nothing you answered can be compared with what this listing states yet." }));
    if (m.not_counted.length) d.appendChild(h("p", { class: "dc-muted", text: "Not counted (missing on your side or the listing's): " + m.not_counted.join(", ") + "." }));
    if (c.confirmed.length) { var a = h("ul", { class: "dc-ticklist" }); c.confirmed.forEach(function (x) { a.appendChild(h("li", { text: x.label + ": " + x.text })); }); d.appendChild(h("h4", { text: "Confirmed" })); d.appendChild(a); }
    if (c.missing.length) { var b2 = h("ul", { class: "dc-ticklist dc-q" }); c.missing.forEach(function (x) { b2.appendChild(h("li", { text: x.label + ": " + x.text })); }); d.appendChild(h("h4", { text: "Not confirmed yet" })); d.appendChild(b2); }
    d.appendChild(h("p", { class: "dc-muted", text: m.note }));
    return d;
  }
  function flag3d(src, cls) {
    return src ? h("span", { class: "dc-flag " + (cls || "") }, h("img", { src: src, alt: "", width: "56", height: "40", loading: "lazy" })) : null;
  }
  function card(c, opts) {
    opts = opts || {};
    var meta = h("p", { class: "dc-meta", text: c.country || "" });
    var tags = h("ul", { class: "dc-tags" });
    if (c.funding) tags.appendChild(h("li", { class: "dc-tag dc-tag-funding", text: c.funding }));
    (c.levels || []).forEach(function (l) { tags.appendChild(h("li", { class: "dc-tag", text: l })); });
    var cd = countdown(c);
    var save = h("button", { type: "button", class: "btn btn-ghost", "aria-pressed": isSaved(c.id) ? "true" : "false", text: isSaved(c.id) ? "Saved" : "Save" });
    save.addEventListener("click", function () {
      var on = toggleSaved(c.id); save.textContent = on ? "Saved" : "Save"; save.setAttribute("aria-pressed", on ? "true" : "false");
      if (opts.onSaveChange) opts.onSaveChange(c, on);
    });
    var actions = h("div", { class: "dc-actions" }, h("a", { class: "btn btn-primary", href: c.url, text: "View details" }), save);
    var el = h("article", { class: "dc-card" + (c.closed ? " dc-closed" : "") },
      h("div", { class: "dc-card-top" }, h("div", { class: "dc-card-flag" }, flag3d(c.flag), meta), matchBadge(c.match)),
      h("p", { class: "dc-org", text: c.organization || "" }),
      h("h3", {}, h("a", { href: c.url, text: c.title })), tags,
      c.coverage ? h("p", { class: "dc-cov", text: c.coverage }) : null,
      h("p", { class: "dc-deadline" + (c.soon ? " dc-soon" : ""), text: "Deadline: " + c.deadline }),
      cd ? h("p", { class: "dc-countdown" + (c.soon ? " dc-soon" : ""), text: cd }) : null,
      c.why ? h("p", { class: "dc-why", text: c.why }) : null,
      c.note ? h("p", { class: "dc-note", text: c.note }) : null,
      c.blocker ? h("p", { class: "dc-note", text: "Based on your answers: " + c.blocker + " Check the official website before you apply." }) : null,
      c.match && c.match.percent !== null ? whyBox(c) : null);
    if (opts.selectable) {
      var cmp = list(K.compare), box = h("input", { type: "checkbox", id: "cmp-" + c.id });
      box.checked = cmp.indexOf(c.id) >= 0;
      box.addEventListener("change", function () {
        var l = list(K.compare).filter(function (x) { return x !== c.id; });
        if (box.checked) { if (l.length >= 3) { box.checked = false; return; } l.push(c.id); }
        put(K.compare, l); if (opts.onSelect) opts.onSelect();
      });
      actions.insertBefore(h("label", { class: "dc-cmp", for: "cmp-" + c.id }, box, h("span", { text: "Compare" })), save);
    }
    el.appendChild(actions);
    return el;
  }
  function fill(grid, cards, opts) { clear(grid); cards.forEach(function (c) { grid.appendChild(card(c, opts)); }); }
  function savedCards() { var ids = list(K.saved); return ids.length ? discover({ profile: profile(), ids: ids }).then(function (j) { return j.results; }) : Promise.resolve([]); }

  /* ---------- reminder controls (detail page and alerts page) ---------- */
  function reminderForm(id, form, msg) {
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var days = parseInt($("[data-dc-days]", form.closest("[data-dc-remind-scope]") || document).value, 10);
      msg.textContent = "";
      api("discover/reminder", { id: id, email: form.elements.email.value, days_before: days, consent: form.elements.consent.checked })
        .then(function (j) { msg.textContent = j.message; form.reset(); }).catch(function (e) { msg.textContent = e.message; });
    });
  }

  /* ================= pages ================= */
  var PAGES = {};

  PAGES.discover = function () {
    var form = $("[data-dc-form]"), err = $("[data-dc-error]"), box = $("[data-dc-results]"), grid = $("[data-dc-grid]"), count = $("[data-dc-count]"),
        more = $("[data-dc-more]"), empty = $("[data-dc-empty]"), sort = $("[data-dc-sort]"), summary = $("[data-dc-summary]");
    var state = { page: 1 }, p = profile();
    paintCompletion();
    if (p.desired_degree) form.elements.desired_degree.value = p.desired_degree;
    if (p.nationality) form.elements.nationality.value = p.nationality;
    if (p.countries && p.countries[0]) form.elements.country.value = p.countries[0];
    if (p.subjects && p.subjects[0]) form.elements.subject.value = p.subjects[0];
    if (p.funding_filter) form.elements.funding.value = p.funding_filter;
    function showError(m) { err.textContent = m || ""; err.hidden = !m; }
    function filters() {
      var f = {}; if (form.elements.funding.value) f.funding = form.elements.funding.value;
      if (form.elements.country.value) f.country = form.elements.country.value; return f;
    }
    function run(append) {
      more.disabled = true;
      return discover({ profile: profile(), filters: filters(), page: state.page, sort: sort.value }).then(function (j) {
        box.hidden = false; summary.hidden = false;
        if (!append) clear(grid);
        j.results.forEach(function (c) { grid.appendChild(card(c)); });
        count.textContent = j.total === 0 ? "No matches yet" : (j.total + " scholarship" + (j.total === 1 ? "" : "s") + " for you");
        $("[data-dc-sum-total]").textContent = j.summary.visible; $("[data-dc-sum-funded]").textContent = j.summary.fully_funded; $("[data-dc-sum-soon]").textContent = j.summary.closing_soon;
        empty.hidden = j.total !== 0; more.hidden = !j.has_more; more.disabled = false;
        if (!append) count.focus({ preventScroll: true });
      }).catch(function (e) { showError(e.message); more.disabled = false; });
    }
    form.addEventListener("submit", function (ev) {
      ev.preventDefault(); showError("");
      var f = form.elements;
      if (!f.desired_degree.value || !f.nationality.value) { showError("Please choose the degree you want and your nationality."); return; }
      var prof = profile();   // quick answers are laid over the saved profile; saved grades and qualifications are never overwritten
      prof.desired_degree = f.desired_degree.value; prof.nationality = f.nationality.value;
      prof.countries = f.country.value ? [f.country.value] : []; prof.subjects = f.subject.value.trim() ? [f.subject.value.trim().slice(0, 60)] : [];
      put(K.profile, prof); paintCompletion(); state.page = 1; run(false);
    });
    more.addEventListener("click", function () { state.page += 1; run(true); });
    sort.addEventListener("change", function () { state.page = 1; if (!box.hidden) run(false); });
    // country flag selector: a tile sets the study country and searches again
    var tiles = $$("[data-dc-country-tile]");
    function paintTiles(code) { tiles.forEach(function (t) { t.setAttribute("aria-pressed", t.getAttribute("data-dc-country-tile") === code ? "true" : "false"); }); }
    paintTiles(form.elements.country.value || "");
    form.elements.country.addEventListener("change", function () { paintTiles(form.elements.country.value); });
    tiles.forEach(function (t) {
      t.addEventListener("click", function () {
        var code = t.getAttribute("data-dc-country-tile"); form.elements.country.value = code; paintTiles(code);
        var q = profile(); q.countries = code ? [code] : []; put(K.profile, q); paintCompletion();
        if (q.desired_degree && q.nationality) { state.page = 1; run(false); } else showError("Choose the degree you want and your nationality, then press Find matches.");
      });
    });
    // a link from the command palette: ?country=GB&funding=fully_funded (never the profile)
    var qs = new URLSearchParams(window.location.search), uc = qs.get("country"), uf = qs.get("funding");
    if (uc && form.elements.country.querySelector('option[value="' + uc.replace(/[^A-Za-z]/g, "") + '"]')) form.elements.country.value = uc.replace(/[^A-Za-z]/g, "").toUpperCase();
    if (uf && form.elements.funding.querySelector('option[value="' + uf.replace(/[^a-z_]/g, "") + '"]')) form.elements.funding.value = uf.replace(/[^a-z_]/g, "");
    paintTiles(form.elements.country.value || "");
    if (p.desired_degree && p.nationality) run(false);
    else if (uc || uf) showError("Choose the degree you want and your nationality, then press Find matches to see these scholarships.");
    welcome(p); nextStep(p, null);

    // saved: upcoming deadlines and the notice for on-device reminders
    savedCards().then(function (cards) {
      var dated = cards.filter(function (c) { return !c.closed && c.days_left !== null; }).sort(function (a, b) { return a.days_left - b.days_left; });
      if (dated.length) {
        var ul = $("[data-dc-deadlist]"); clear(ul);
        dated.slice(0, 5).forEach(function (c) { ul.appendChild(h("li", {}, h("a", { href: c.url, text: c.title }), h("span", { class: c.soon ? "dc-soon" : "", text: c.deadline + " \u00b7 " + countdown(c) }))); });
        $("[data-dc-deadlines]").hidden = false;
      }
      nextStep(profile(), dated);
      var rem = localReminders(), due = dated.filter(function (c) { return rem[c.id] && c.days_left <= rem[c.id]; });
      if (due.length) {
        var strip = $("[data-dc-due]"); strip.hidden = false;
        strip.textContent = due.length === 1 ? "Reminder: " + due[0].title + " closes in " + due[0].days_left + " day" + (due[0].days_left === 1 ? "" : "s") + "." : "Reminder: " + due.length + " saved scholarships close soon. See Alerts.";
      }
    }).catch(function () {});
    // recently viewed, then similar to the latest one
    var recent = list(K.recent);
    if (recent.length) {
      discover({ profile: profile(), ids: recent.slice(0, 6) }).then(function (j) {
        if (!j.results.length) return;
        fill($("[data-dc-recent-grid]"), j.results); $("[data-dc-recent]").hidden = false;
        return discover({ profile: profile(), similar_to: j.results[0].id }).then(function (s) {
          if (!s.results.length) return;
          $("[data-dc-similar-title]").textContent = "Similar to " + j.results[0].title;
          fill($("[data-dc-similar-grid]"), s.results); $("[data-dc-similar]").hidden = false;
        });
      }).catch(function () {});
    }
  };

  PAGES.profile = function () {
    var form = $("[data-dc-profile]"), err = $("[data-dc-error]"), ok = $("[data-dc-ok]"), f = form.elements;
    var TEXT = ["nationality", "residence", "completed", "current_status", "institution", "graduation_year", "grading_scale", "grade", "achievements",
                "desired_degree", "ielts_status", "ielts_score", "toefl_status", "toefl_score"];
    function load() {
      var p = profile();
      TEXT.forEach(function (n) { if (f[n]) f[n].value = p[n] === null || p[n] === undefined ? "" : p[n]; });
      f.subjects.value = (p.subjects || []).join(", ");
      ["english_medium", "research_experience", "work_experience"].forEach(function (n) { f[n].checked = !!p[n]; });
      $$("input[name=countries]", form).forEach(function (b) { b.checked = (p.countries || []).indexOf(b.value) >= 0; });
      $$("input[name=funding]", form).forEach(function (b) { b.checked = (p.funding || []).indexOf(b.value) >= 0; });
    }
    function gather() {
      var p = {};
      TEXT.forEach(function (n) { if (f[n]) p[n] = f[n].value.trim(); });
      p.subjects = f.subjects.value.split(",").map(function (s) { return s.trim(); }).filter(Boolean).slice(0, 8);
      ["english_medium", "research_experience", "work_experience"].forEach(function (n) { p[n] = f[n].checked; });
      p.countries = $$("input[name=countries]:checked", form).map(function (b) { return b.value; });
      p.funding = $$("input[name=funding]:checked", form).map(function (b) { return b.value; });
      return p;
    }
    load(); paintCompletion();
    form.addEventListener("input", function () { var c = completion(gather()); $$("[data-dc-pct]").forEach(function (b) { var s = b.parentNode.querySelector(".dc-ring"); if (s) setRing(s, c.pct); b.textContent = c.pct + "%"; }); ok.hidden = true; });
    form.addEventListener("submit", function (ev) {
      ev.preventDefault(); err.hidden = true; ok.hidden = true;
      api("discover/profile", { profile: gather() }).then(function (j) { put(K.profile, j.profile); load(); paintCompletion(); ok.hidden = false; })
        .catch(function (e) { err.textContent = e.message + (e.fields ? " " + Object.keys(e.fields).map(function (k) { return e.fields[k]; }).join(" ") : ""); err.hidden = false; });
    });
    $("[data-dc-clear]").addEventListener("click", function () {
      if (!window.confirm("Remove your profile from this browser?")) return;
      try { localStorage.removeItem(K.profile); } catch (e) {}
      load(); paintCompletion(); ok.hidden = true;
    });
  };

  PAGES.saved = function () {
    var grid = $("[data-dc-grid]"), empty = $("[data-dc-empty]"), bar = $("[data-dc-cmpbar]"), txt = $("[data-dc-cmp-text]");
    function bar_() { var n = list(K.compare).length; bar.hidden = n === 0; txt.textContent = n + " selected" + (n < 2 ? " (choose at least 2, up to 3)" : ""); $("[data-dc-cmp-go]").setAttribute("aria-disabled", n < 2 ? "true" : "false"); }
    function render(cards) { fill(grid, cards, { selectable: true, onSelect: bar_, onSaveChange: function (c, on) { if (!on) { var el = grid.children; savedCards().then(render); } } }); empty.hidden = cards.length > 0; bar_(); }
    savedCards().then(function (cards) {
      var ids = cards.map(function (c) { return c.id; });
      put(K.compare, list(K.compare).filter(function (i) { return ids.indexOf(i) >= 0; })); render(cards);
    }).catch(function () { empty.hidden = false; });
    $("[data-dc-cmp-go]").addEventListener("click", function (ev) { if (list(K.compare).length < 2) ev.preventDefault(); });
  };

  PAGES.compare = function () {
    var table = $("[data-dc-table]"), empty = $("[data-dc-empty]"), pick = $("[data-dc-pick]"), pl = $("[data-dc-picklist]");
    var ROWS = [["Match", function (c) { return c.match.percent === null ? "Add your profile" : c.match.percent + "% (" + c.match.factors + " factor" + (c.match.factors === 1 ? "" : "s") + ")"; }],
      ["Country", function (c) { return c.country; }], ["Organization", function (c) { return c.facts.organization; }], ["Funding", function (c) { return c.funding; }],
      ["What is covered", function (c) { return c.facts.coverage; }], ["Degree level", function (c) { return (c.levels || []).join(", "); }],
      ["Deadline", function (c) { return c.deadline + (countdown(c) ? " \u00b7 " + countdown(c) : ""); }], ["Minimum qualification", function (c) { return c.facts.qualification; }],
      ["Minimum marks", function (c) { return c.facts.marks; }], ["Language", function (c) { return c.facts.language + (c.facts.language_details ? ": " + c.facts.language_details : ""); }],
      ["International applicants", function (c) { return c.facts.international; }]];
    function show() {
      var ids = list(K.compare);
      if (ids.length < 2) { table.hidden = true; return; }
      discover({ profile: profile(), compare: ids }).then(function (j) {
        clear(table);
        var head = h("tr", {}, h("th", { scope: "col", text: "" }));
        j.items.forEach(function (c) { head.appendChild(h("th", { scope: "col" }, h("a", { href: c.url, text: c.title }))); });
        var tb = h("tbody", {});
        ROWS.forEach(function (r) { var tr = h("tr", {}, h("th", { scope: "row", text: r[0] })); j.items.forEach(function (c) { tr.appendChild(h("td", { text: r[1](c) || "Not published" })); }); tb.appendChild(tr); });
        var last = h("tr", {}, h("th", { scope: "row", text: "Apply" }));
        j.items.forEach(function (c) { last.appendChild(h("td", {}, c.official_url && /^https?:\/\//i.test(c.official_url) ? h("a", { class: "btn btn-primary btn-sm", href: c.official_url, target: "_blank", rel: "noopener", text: "Official website" }) : "Not published")); });
        tb.appendChild(last);
        table.appendChild(h("table", { class: "dc-table" }, h("thead", {}, head), tb)); table.hidden = false;
      }).catch(function () { table.hidden = true; });
    }
    savedCards().then(function (cards) {
      if (cards.length < 2) { empty.hidden = false; return; }
      pick.hidden = false; clear(pl);
      var chosen = list(K.compare).filter(function (i) { return cards.some(function (c) { return c.id === i; }); }).slice(0, 3);
      if (chosen.length < 2) chosen = cards.slice(0, 2).map(function (c) { return c.id; });
      put(K.compare, chosen);
      cards.forEach(function (c) {
        var b = h("input", { type: "checkbox", id: "pk-" + c.id }); b.checked = chosen.indexOf(c.id) >= 0;
        b.addEventListener("change", function () {
          var l = list(K.compare).filter(function (x) { return x !== c.id; });
          if (b.checked) { if (l.length >= 3) { b.checked = false; return; } l.push(c.id); }
          put(K.compare, l); show();
        });
        pl.appendChild(h("label", { class: "dc-pick", for: "pk-" + c.id }, b, h("span", { text: c.title })));
      });
      show();
    }).catch(function () { empty.hidden = false; });
  };

  PAGES.alerts = function () {
    var ul = $("[data-dc-alerts]"), empty = $("[data-dc-empty]");
    savedCards().then(function (cards) {
      empty.hidden = cards.length > 0; clear(ul);
      cards.sort(function (a, b) { return (a.days_left === null ? 9999 : a.days_left) - (b.days_left === null ? 9999 : b.days_left); }).forEach(function (c) {
        var local = localReminders()[c.id], cd = countdown(c);
        var li = h("li", { class: "dc-alert", "data-dc-remind-scope": "1" },
          h("div", { class: "dc-alert-head" }, h("a", { href: c.url, text: c.title }), h("span", { class: "dc-countdown" + (c.soon ? " dc-soon" : ""), text: cd || c.deadline })),
          h("p", { class: "dc-muted", text: "Deadline: " + c.deadline }));
        if (!c.closed && c.deadline_date) {
          var days = h("select", { class: "input", "data-dc-days": "1", "aria-label": "Days before the deadline" });
          [1, 3, 7, 14, 30].forEach(function (d) { days.appendChild(h("option", { value: d, text: d + " day" + (d === 1 ? "" : "s") + " before" })); });
          days.value = String(local || 7);
          var lb = h("button", { type: "button", class: "btn btn-ghost btn-sm", "aria-pressed": local ? "true" : "false", text: local ? "On this device \u2713" : "Remind me on this device" });
          lb.addEventListener("click", function () { var on = lb.getAttribute("aria-pressed") !== "true"; setLocalReminder(c.id, on ? parseInt(days.value, 10) : 0); lb.setAttribute("aria-pressed", on ? "true" : "false"); lb.textContent = on ? "On this device \u2713" : "Remind me on this device"; });
          var form = h("form", { class: "dc-remind-form", novalidate: "novalidate" },
            h("input", { class: "input", type: "email", name: "email", autocomplete: "email", maxlength: "254", placeholder: "you@example.com", "aria-label": "Email for the reminder" }),
            h("label", { class: "dc-check-row" }, h("input", { type: "checkbox", name: "consent" }), h("span", { text: "I agree to receive this one reminder email." })),
            h("button", { class: "btn btn-ghost btn-sm", type: "submit", text: "Email me" }));
          var msg = h("p", { class: "dc-muted", role: "status" });
          reminderForm(c.id, form, msg);
          li.appendChild(h("div", { class: "dc-alert-controls" }, days, lb, h("a", { class: "btn btn-ghost btn-sm", href: "/calendar/" + c.id + ".ics", text: "Add to calendar" })));
          li.appendChild(form); li.appendChild(msg);
        }
        ul.appendChild(li);
      });
    }).catch(function () { empty.hidden = false; });
  };

  PAGES.detail = function () {
    var id = parseInt(root.getAttribute("data-id"), 10), btn = $("[data-dc-save]"), label = $("[data-dc-save-text]");
    viewed(id);
    function paint() { var on = isSaved(id); label.textContent = on ? "Saved" : "Save for later"; btn.setAttribute("aria-pressed", on ? "true" : "false"); }
    btn.addEventListener("click", function () { toggleSaved(id); paint(); }); paint();
    var p = profile();
    if (p.nationality && p.desired_degree) {
      discover({ profile: p, id: id }).then(function (j) {
        var text = j.blocker ? "Based on your answers: " + j.blocker + " Check the official website before you apply." : j.note;
        if (text) { $("[data-dc-check-text]").textContent = text; $("[data-dc-check]").hidden = false; }
        var m = j.match;
        if (m && m.percent !== null) {
          $("[data-dc-matchbox]").hidden = false;
          var wrap = $(".dc-matchhead .dc-ring-wrap"); setRing(wrap.querySelector(".dc-ring"), m.percent); $("[data-dc-match-pct]").textContent = m.percent + "%";
          $("[data-dc-match-text]").textContent = "Preference match: " + m.percent + "% (" + m.label + "), from " + m.factors + " factor" + (m.factors === 1 ? "" : "s") + " you answered that this listing also states.";
          var brk = $("[data-dc-brk]"); clear(brk);
          m.breakdown.forEach(function (b) { brk.appendChild(h("li", {}, h("b", { class: "dc-fit", text: mark(b.fit) }), h("span", {}, h("strong", { text: b.label + ": " }), b.text))); });
          if (m.not_counted.length) brk.appendChild(h("li", { class: "dc-muted" }, h("span", { text: "Not counted: " + m.not_counted.join(", ") + "." })));
          var ca = $("[data-dc-confirmed]"), cb = $("[data-dc-missing]"); clear(ca); clear(cb);
          j.confirmed.forEach(function (x) { ca.appendChild(h("li", { text: x.label + ": " + x.text })); }); if (!j.confirmed.length) ca.appendChild(h("li", { text: "Nothing confirmed yet." }));
          j.missing.forEach(function (x) { cb.appendChild(h("li", { text: x.label + ": " + x.text })); }); if (!j.missing.length) cb.appendChild(h("li", { text: "Nothing missing." }));
          $("[data-dc-match-note]").textContent = m.note;
        }
      }).catch(function () {});
    }
    discover({ profile: p, similar_to: id }).then(function (j) { if (j.results.length) { fill($("[data-dc-similar-grid]"), j.results); $("[data-dc-similar]").hidden = false; } }).catch(function () {});
    // reminders
    var scope = $("[data-dc-remind-form]");
    if (scope) {
      var loc = $("[data-dc-remind-local]"), days = $("[data-dc-days]"), msg = $("[data-dc-remind-msg]"), on = !!localReminders()[id];
      function lp() { loc.setAttribute("aria-pressed", on ? "true" : "false"); loc.textContent = on ? "On this device \u2713 (tap to turn off)" : "Remind me on this device"; }
      lp();
      loc.addEventListener("click", function () { on = !on; setLocalReminder(id, on ? parseInt(days.value, 10) : 0); lp(); msg.textContent = on ? "Saved. Discover will show a notice when the deadline is close." : ""; });
      reminderForm(id, scope, msg);
    }
  };

  /* ================= welcome and "your next step" (only real, existing actions) ================= */
  var DEG = { school: "School level", intermediate: "Intermediate", undergrad: "Bachelor's", masters: "Master's", phd: "PhD", postdoc: "Postdoctoral" };
  function welcome(p) {
    var el = $("[data-dc-welcome]"); if (!el) return;
    var bits = [DEG[p.desired_degree], p.subjects && p.subjects[0]].filter(Boolean);
    el.textContent = p.nationality || bits.length ? "Welcome back" + (bits.length ? " \u00b7 " + bits.join(" \u00b7 ") : "") : "Welcome to Scholar Career Discover";
  }
  function nextStep(p, dated) {
    var card = $("[data-dc-next]"); if (!card) return;
    var t = $("[data-dc-next-text]"), a = $("[data-dc-next-link]"), c = completion(p), saved = list(K.saved), rem = localReminders();
    function set(text, label, href) { t.textContent = text; a.firstChild.nodeValue = label; a.setAttribute("href", href); }
    var P = "/scholarship-matcher/discover/profile", AL = "/scholarship-matcher/discover/alerts";
    if (!p.nationality || !p.desired_degree) return set("Tell us the degree you want and your nationality so we can match scholarships to you.", "Build your profile", P);
    var missing = c.items.filter(function (i) { return !i[1]; })[0];
    if (c.pct < 100 && missing && c.pct < 80) return set("Your profile is " + c.pct + "% complete. Adding \u201c" + missing[0] + "\u201d makes your matches more precise.", "Complete profile", P);
    if (dated) {
      var soon = dated.filter(function (x) { return x.days_left <= 14 && !rem[x.id]; })[0];
      if (soon) return set(soon.title + " closes in " + soon.days_left + " day" + (soon.days_left === 1 ? "" : "s") + ". Set a reminder so you do not miss it.", "Set a reminder", AL);
    }
    if (!saved.length) return set("Save a scholarship you like. Saved scholarships get deadline tracking and can be compared.", "See matches", "#dc-rh");
    if (saved.length >= 2) return set("You saved " + saved.length + " scholarships. Compare them side by side.", "Compare", "/scholarship-matcher/discover/compare");
    if (c.pct < 100 && missing) return set("Your profile is " + c.pct + "% complete. Adding \u201c" + missing[0] + "\u201d improves your matches.", "Complete profile", P);
    set("Ask Scholar AI about documents, deadlines or how to apply.", "Ask Scholar AI", "/scholarship-matcher/assistant");
  }

  /* ================= command palette and live status (every Discover page) ================= */
  function initPalette() {
    var dlg = $("[data-dc-palette]"), input = $("[data-dc-pal-input]"), listEl = $("[data-dc-pal-list]"), emptyEl = $("[data-dc-pal-empty]");
    var openers = $$("[data-dc-open-palette]"), kbd = $("[data-dc-kbd]");
    if (!dlg || typeof dlg.showModal !== "function") { openers.forEach(function (b) { b.hidden = true; }); return; }
    var mac = /Mac|iPhone|iPad/i.test(navigator.platform || navigator.userAgent || "");
    if (kbd) kbd.textContent = mac ? "\u2318 K" : "Ctrl K";
    var active = -1, opener = null, timer = 0, seq = 0;
    function options() { return $$("[role=option]", listEl).filter(function (o) { return !o.hidden; }); }
    function setActive(i) {
      var opts = options(); opts.forEach(function (o) { o.setAttribute("aria-selected", "false"); o.classList.remove("is-active"); });
      active = opts.length ? (i + opts.length) % opts.length : -1;
      if (active >= 0) { var o = opts[active]; o.setAttribute("aria-selected", "true"); o.classList.add("is-active"); input.setAttribute("aria-activedescendant", o.id); o.scrollIntoView({ block: "nearest" }); }
      else input.removeAttribute("aria-activedescendant");
    }
    function clearDynamic() { $$("[data-dc-dyn]", listEl).forEach(function (n) { n.parentNode.removeChild(n); }); $("[data-dc-dyn-head]").hidden = true; $("[data-dc-dyn-head2]").hidden = true; }
    function filterStatic(q) {
      var tokens = q.toLowerCase().split(/\s+/).filter(Boolean);
      $$("[data-dc-static]", listEl).forEach(function (li) {
        var hay = (li.textContent + " " + (li.getAttribute("data-words") || "")).toLowerCase();
        li.hidden = !tokens.every(function (t) { return hay.indexOf(t) >= 0; });
      });
      var heads = $$("[data-dc-head]", listEl);
      heads.forEach(function (hd) { var n = hd.nextElementSibling, any = false; while (n && !n.hasAttribute("data-dc-head") && !n.hasAttribute("data-dc-dyn-head")) { if (n.hasAttribute("data-dc-static") && !n.hidden) any = true; n = n.nextElementSibling; } hd.hidden = !any; });
    }
    function addDyn(head, items, build) {
      if (!items.length) return; head.hidden = false;
      var ref = head.nextElementSibling;
      items.forEach(function (it, i) { var li = build(it, i); li.setAttribute("data-dc-dyn", "1"); listEl.insertBefore(li, ref); });
    }
    function option(id, href, icon, label, sub) {
      var li = h("li", { role: "option", id: id }, h("a", { tabindex: "-1", href: href }, h("span", { class: "dc-pal-ico", text: icon }), h("span", { class: "dc-pal-txt" }, h("span", { text: label }), sub ? h("small", { text: sub }) : null)));
      return li;
    }
    function refresh() { var o = options(); emptyEl.hidden = o.length > 0; setActive(o.length ? 0 : -1); }
    function query(q) {
      clearDynamic(); filterStatic(q); refresh();
      window.clearTimeout(timer);
      if (q.trim().length < 2) return;
      var mine = ++seq;
      timer = window.setTimeout(function () {
        api("discover/search", { q: q.trim() }).then(function (j) {
          if (mine !== seq || input.value.trim() !== q.trim()) return;       // a newer search replaced this one
          clearDynamic();
          addDyn($("[data-dc-dyn-head]"), j.filters, function (f, i) { return option("pal-f" + i, f.url, "\u2192", f.label); });
          addDyn($("[data-dc-dyn-head2]"), j.scholarships, function (x, i) { return option("pal-s" + i, x.url, "\u2605", x.title, [x.organization, x.country].filter(Boolean).join(" \u00b7 ")); });
          refresh();
        }).catch(function () {});
      }, 180);
    }
    function open(from) {
      opener = from || document.activeElement; input.value = ""; clearDynamic(); filterStatic(""); refresh();
      if (!dlg.open) dlg.showModal(); input.focus();
    }
    openers.forEach(function (b) { b.addEventListener("click", function () { open(b); }); });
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
      else if (e.key === "End") { e.preventDefault(); setActive(-1 + options().length); }
      else if (e.key === "Enter") { var o = options()[active]; if (o) { e.preventDefault(); o.querySelector("a").click(); } }
    });
    listEl.addEventListener("mousemove", function (e) { var o = e.target.closest && e.target.closest("[role=option]"); if (o) { var i = options().indexOf(o); if (i >= 0 && i !== active) setActive(i); } });
  }

  function initIsland() {
    var btn = $("[data-dc-island]"), panel = $("[data-dc-island-panel]"), text = $("[data-dc-island-text]");
    if (!btn) return;
    function n(c, one, many) { return c + " " + (c === 1 ? one : many); }
    function link(it, extra) { return h("li", {}, h("a", { href: it.url, text: it.title }), extra ? h("span", { text: extra }) : null); }
    function section(title) { var s = h("section", { class: "dc-isl-sec" }, h("h3", { text: title })); panel.appendChild(s); return s; }
    function render(d) {
      var parts = [];
      if (d.new_matches && d.new_matches.count) parts.push(n(d.new_matches.count, "new match", "new matches"));
      if (d.deadlines.count) parts.push(n(d.deadlines.count, "upcoming deadline", "upcoming deadlines"));
      if (d.saved.closed_count) parts.push(n(d.saved.closed_count, "saved closed", "saved closed"));
      text.textContent = parts.length ? parts.join(" \u00b7 ") : (d.has_profile ? "All caught up" : "Add your profile for live matches");
      clear(panel);
      var s1 = section("New matches");
      if (!d.has_profile) { s1.appendChild(h("p", { class: "dc-muted", text: "Add your profile to see scholarships listed in the last " + d.days + " days that fit you." })); s1.appendChild(h("a", { class: "dc-link", href: "/scholarship-matcher/discover/profile", text: "Build my profile" })); }
      else if (!d.new_matches.count) s1.appendChild(h("p", { class: "dc-muted", text: "No new scholarships that fit you were listed in the last " + d.days + " days." }));
      else {
        s1.appendChild(h("p", { class: "dc-muted", text: n(d.new_matches.count, "scholarship", "scholarships") + " listed in the last " + d.days + " days fit your answers. Top matches:" }));
        var u1 = h("ul", {}); d.new_matches.items.forEach(function (it) { u1.appendChild(link(it, it.percent === null ? "" : it.percent + "%")); }); s1.appendChild(u1);
      }
      var s2 = section("Upcoming deadlines"), rem = localReminders();
      if (!d.saved.total) s2.appendChild(h("p", { class: "dc-muted", text: "Save a scholarship to track its deadline here." }));
      else if (!d.deadlines.count) s2.appendChild(h("p", { class: "dc-muted", text: "None of your saved scholarships closes in the next " + d.deadlines.window + " days." }));
      else { var u2 = h("ul", {}); d.deadlines.items.forEach(function (it) { u2.appendChild(link(it, n(it.days_left, "day", "days") + (rem[it.id] ? " \u00b7 reminder on" : ""))); }); s2.appendChild(u2); }
      var s3 = section("Saved scholarships");
      if (!d.saved.total) s3.appendChild(h("p", { class: "dc-muted", text: "Nothing saved yet." }));
      else if (!d.saved.closed_count) s3.appendChild(h("p", { class: "dc-muted", text: n(d.saved.total, "saved scholarship", "saved scholarships") + ", none closed." }));
      else { s3.appendChild(h("p", { class: "dc-muted", text: n(d.saved.closed_count, "saved scholarship has", "saved scholarships have") + " closed:" })); var u3 = h("ul", {}); d.saved.closed.forEach(function (it) { u3.appendChild(link(it, "closed")); }); s3.appendChild(u3); }
    }
    var loaded = false;
    function load() {
      return api("discover/status", { profile: profile(), saved: list(K.saved) }).then(function (d) { loaded = true; render(d); }).catch(function () { text.textContent = "Status unavailable"; });
    }
    function setOpen(on) { btn.setAttribute("aria-expanded", on ? "true" : "false"); panel.hidden = !on; if (on) load(); }
    btn.addEventListener("click", function () { setOpen(panel.hidden); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden && !($("[data-dc-palette]") || {}).open) { setOpen(false); btn.focus(); } });
    document.addEventListener("click", function (e) { if (!panel.hidden && !e.target.closest(".dc-island-wrap")) setOpen(false); });
    load();
  }

  paintSavedCount();
  initPalette(); initIsland();
  if (PAGES[PAGE]) PAGES[PAGE]();
})();
