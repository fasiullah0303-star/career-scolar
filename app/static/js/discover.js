/* Discover 2.0: the student-first scholarship experience. Plain JavaScript, no dependencies.
   Rules: every value from the server or storage is inserted with textContent (never as markup); eligibility and match percentages are
   calculated on the server only (this file only displays them); the profile never goes into a URL. Browser storage keys:
   cs_profile (profile), cs_saved (saved ids), cs_recent (recently viewed ids), cs_compare (ids chosen to compare), cs_reminders (on-device reminders). */
(function () {
  "use strict";
  var root = document.querySelector("[data-dc-page]");
  if (!root) return;
  var PAGE = root.getAttribute("data-dc-page"), CSRF = root.getAttribute("data-csrf") || "";
  var K = { profile: "cs_profile", saved: "cs_saved", recent: "cs_recent", compare: "cs_compare", reminders: "cs_reminders", apps: "cs_apps" };
  var STATUS = ["Not started", "Preparing", "Submitted", "Under review", "Accepted", "Rejected"];   // the application tracker (kept on this device only)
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
  /* tells the Scholar Buddy that something meaningful happened; it decides by itself whether and how to react (small facts only, nothing personal) */
  function buddy(d) { try { document.dispatchEvent(new CustomEvent("cs-buddy", { detail: d })); } catch (e) { /* no Buddy on this page */ } }
  function toggleSaved(id) {
    var l = list(K.saved), i = l.indexOf(id);
    if (i >= 0) l.splice(i, 1); else l.push(id);
    put(K.saved, l); paintSavedCount(); if (i < 0) buddy({ ev: "save", n: l.length }); return i < 0;
  }
  function paintSavedCount() {
    var n = list(K.saved).length;
    $$("[data-dc-saved-count]").forEach(function (b) { b.textContent = String(n); b.hidden = n === 0; });
  }
  function apps() { var a = get(K.apps, {}); return a && typeof a === "object" && !Array.isArray(a) ? a : {}; }
  function setApp(id, st) { var a = apps(); if (STATUS.indexOf(st) >= 0) a[id] = st; else delete a[id]; put(K.apps, a); if (STATUS.indexOf(st) > 0) buddy({ ev: "appstatus", st: st }); }
  function viewed(id) { var l = list(K.recent).filter(function (x) { return x !== id; }); l.unshift(id); put(K.recent, l.slice(0, 12)); }
  function localReminders() { var r = get(K.reminders, {}); return r && typeof r === "object" && !Array.isArray(r) ? r : {}; }
  function setLocalReminder(id, days) { var r = localReminders(); if (days) r[id] = days; else delete r[id]; put(K.reminders, r); }

  /* ---------- profile completion (a plain count of the answers given; nothing estimated) ---------- */
  function anyOf(p, k) { return !!(p.any && p.any.indexOf(k) >= 0); }          // the student answered "Any"
  var ITEMS = [
    ["Degree level", function (p) { return !!p.desired_degree; }], ["Subject and field", function (p) { return !!(p.subjects && p.subjects.length) || anyOf(p, "subjects"); }],
    ["Nationality", function (p) { return !!p.nationality; }], ["Education details", function (p) { return !!p.completed; }],
    ["CGPA / marks", function (p) { return !!(p.grading_scale && p.grade !== null && p.grade !== undefined && p.grade !== ""); }],
    ["Study countries", function (p) { return !!(p.countries && p.countries.length) || anyOf(p, "countries"); }],
    ["Language test", function (p) { return p.ielts_status === "have" || p.toefl_status === "have" || p.ielts_status === "planned" || p.toefl_status === "planned" || !!p.english_medium; }],
    ["Funding preferences", function (p) { return !!(p.funding && p.funding.length) || anyOf(p, "funding"); }],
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
        put(K.compare, l); if (box.checked) buddy({ ev: "compare", n: l.length }); if (opts.onSelect) opts.onSelect();
      });
      actions.insertBefore(h("label", { class: "dc-cmp", for: "cmp-" + c.id }, box, h("span", { text: "Compare" })), save);
    }
    var addBtn = window.SMAdd ? window.SMAdd.button(c.id) : null;      // "Add to Scholar Manager" (manager-add.js; hidden unless Scholar Manager is available)
    if (addBtn) actions.appendChild(addBtn);
    el.appendChild(actions);
    if (opts.tracker) {
      var sel = h("select", { class: "input dc-track-select", "aria-label": "Application status for " + c.title }, h("option", { value: "", text: "Not tracked" })), cur = apps()[c.id];
      STATUS.forEach(function (st) { var o = h("option", { value: st, text: st }); if (cur === st) o.selected = true; sel.appendChild(o); });
      sel.addEventListener("change", function () { setApp(c.id, sel.value); if (opts.onTrack) opts.onTrack(); });
      el.appendChild(h("label", { class: "dc-track" }, h("span", { text: "Application status" }), sel));
    }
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
        .then(function (j) { msg.textContent = j.message; form.reset(); buddy({ ev: "remind" }); }).catch(function (e) { msg.textContent = e.message; });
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
        if (!append) buddy(j.total > 0 ? { ev: "matches", n: j.total } : { ev: "search", count: 0 });
      }).catch(function (e) { showError(e.message); more.disabled = false; buddy({ ev: "error" }); });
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
                "desired_degree", "ielts_status", "ielts_score", "toefl_status", "toefl_score", "age_range", "current_level", "other_language"];
    var LISTS = ["subjects", "research_interests", "universities"], FLAGS = ["english_medium", "research_experience", "work_experience", "results_awaited"];
    function studying() {
      var now = f.current_status.value === "studying";
      $$("[data-dc-when-studying]", form).forEach(function (el) { el.hidden = !now; });
      /* "Graduation year" means nothing to a student in class 12, so the label names what they will finish. */
      var what = { matric: "Matric", intermediate: "class 12", undergrad: "your degree", masters: "your degree", phd: "your degree" }[f.current_level.value] || "your current studies";
      $("label[for=p-year]", form).textContent = now ? "Year you will finish " + what + " (optional)" : "Graduation year";
      var scale = f.grading_scale.value;
      $("[data-dc-marks]", form).hidden = scale !== "marks";
      $("label[for=p-grade]", form).textContent = scale === "marks" ? "Marks obtained (optional)" : scale === "percentage" ? "Percentage (optional)" : "CGPA / marks (optional)";
      f.grade.placeholder = scale === "marks" ? "950" : scale === "percentage" ? "82" : "3.4";
    }
    function load() {
      var p = profile();
      TEXT.forEach(function (n) { if (f[n]) f[n].value = p[n] === null || p[n] === undefined ? "" : p[n]; });
      LISTS.forEach(function (n) { f[n].value = (p[n] || []).join(", "); });
      FLAGS.forEach(function (n) { f[n].checked = !!p[n]; });
      f.marks_total.value = p.marks_total || "";
      if (p.marks_total && p.grade !== null && p.grade !== undefined) { f.grading_scale.value = "marks"; f.grade.value = Math.round(p.grade * p.marks_total / 100); }
      studying();
      $$("input[name=countries]", form).forEach(function (b) { b.checked = (p.countries || []).indexOf(b.value) >= 0; });
      $$("input[name=funding]", form).forEach(function (b) { b.checked = (p.funding || []).indexOf(b.value) >= 0; });
      $$("[data-any]", form).forEach(function (b) { b.checked = anyOf(p, b.getAttribute("data-any")); });
      showAny();
      dropdowns.forEach(function (paint) { paint(); });
    }
    /* "Any" and a particular choice exclude each other. */
    function showAny() {
      $$("[data-any]", form).forEach(function (b) {
        var k = b.getAttribute("data-any");
        if (LISTS.indexOf(k) < 0) return;
        var label = f[k].getAttribute("data-any-label");
        if (b.checked) f[k].value = label;                     // the box itself says "Any university"
        else if (f[k].value === label) f[k].value = "";
      });
    }
    /* ---- lists that open under a box: a flag for countries and universities, a symbol for everything else ---- */
    var SUGGEST = JSON.parse(form.getAttribute("data-suggestions") || "{}"), dropdowns = [];
    var SUBJECT_ICONS = [[/comput|software|data|cyber|information|artificial|machine|robot/i, "laptop"], [/engineer|energy|architect/i, "building"],
      [/medic|health|nurs|pharma/i, "heart"], [/biolog|chemi|physic|life|agri/i, "flask"], [/business|manage|financ|account|market|econom/i, "briefcase"],
      [/internation|climate|environment|sustain|development|media|social|politic|policy/i, "globe"]];
    var STILL = "Still studying (not graduated yet)";
    var ICONS = { universities: "building", institution: "building", graduation_year: "calendar", other_language: "globe" };
    function symbol(name) {
      var ns = "http://www.w3.org/2000/svg", svg = document.createElementNS(ns, "svg"), use = document.createElementNS(ns, "use");
      svg.setAttribute("class", "icon"); svg.setAttribute("aria-hidden", "true"); use.setAttribute("href", "#i-" + name); svg.appendChild(use);
      return svg;
    }
    function mark(flag, icon) {
      var box = h("span", { class: "dc-mark", "aria-hidden": "true" });
      if (flag) {
        var img = h("img", { src: "/static/flags/" + flag + ".svg", alt: "", width: "24", height: "17", loading: "lazy" });
        img.addEventListener("error", function () { clear(box); box.appendChild(symbol(icon)); });
        box.appendChild(img);
      } else box.appendChild(symbol(icon));
      return box;
    }
    function row(id, label, flag, icon, pick) {
      var li = h("li", { role: "option", id: id, "aria-selected": "false" }, mark(flag, icon), h("span", { class: "dc-opt-text", text: label }));
      li.addEventListener("mousedown", function (e) { e.preventDefault(); });             // the box keeps the focus
      li.addEventListener("click", function (e) { e.preventDefault(); pick(); });
      return li;
    }
    /* Arrow keys, Enter and Escape, shared by every list. */
    function keys(ul, holder, isOpen, open, close) {
      var active = -1;
      function move(i) {
        var items = $$("li", ul);
        if (!items.length) return;
        active = (i + items.length) % items.length;
        items.forEach(function (li, n) { li.classList.toggle("active", n === active); li.setAttribute("aria-selected", String(n === active)); });
        holder.setAttribute("aria-activedescendant", items[active].id);
        items[active].scrollIntoView({ block: "nearest" });
      }
      holder.addEventListener("keydown", function (e) {
        if (e.key === "ArrowDown" || e.key === "ArrowUp") {
          e.preventDefault();
          if (!isOpen()) { open(); return; }
          move(active + (e.key === "ArrowDown" ? 1 : -1));
        } else if (e.key === "Enter" && isOpen() && active >= 0) { e.preventDefault(); $$("li", ul)[active].click(); }
        else if (e.key === "Escape" && isOpen()) { e.preventDefault(); close(); }
      });
      return { reset: function () { active = -1; holder.removeAttribute("aria-activedescendant"); }, move: move };
    }

    /* A box you type in: "Any ..." first where it applies, then matches. */
    function combo(input) {
      var any = input.getAttribute("data-any-label"), box = any && $("[data-any=" + input.name + "]", form), multi = LISTS.indexOf(input.name) >= 0;
      var ul = h("ul", { class: "suggest dc-list", role: "listbox", id: input.id + "-list" }), wrap = h("span", { class: "dc-combo-wrap" });
      input.parentNode.insertBefore(wrap, input); wrap.appendChild(input); wrap.appendChild(ul); ul.hidden = true;
      ul.addEventListener("mousedown", function (e) { e.preventDefault(); });               // dragging the scrollbar must not close the list
      input.setAttribute("role", "combobox"); input.setAttribute("aria-autocomplete", "list"); input.setAttribute("aria-controls", ul.id); input.setAttribute("aria-expanded", "false");
      var nav;
      function close() { ul.hidden = true; nav.reset(); input.setAttribute("aria-expanded", "false"); }
      function done() { return multi ? input.value.split(",").slice(0, -1).map(function (s) { return s.trim(); }).filter(Boolean) : []; }
      function choose(value) {
        if (value === STILL) {                                  // no year yet: say so under "Current situation" and ask the class
          close(); input.value = ""; f.current_status.value = "studying";
          f.current_status.dispatchEvent(new Event("input", { bubbles: true })); f.current_status.dispatchEvent(new Event("change", { bubbles: true }));
          f.current_level.focus();
          return;
        }
        if (value === any) { box.checked = true; showAny(); }
        else { if (box) box.checked = false; input.value = multi ? done().concat([value]).join(", ") + ", " : value; }
        close();
        input.dispatchEvent(new Event("input", { bubbles: true }));
      }
      function open() {
        var typed = input.value === any ? "" : (multi ? input.value.split(",").pop() : input.value).trim().toLowerCase();
        var taken = done().map(function (s) { return s.toLowerCase(); });
        var found = (SUGGEST[input.name] || []).map(function (s) { return typeof s === "string" ? { t: s, flag: "" } : s; }).filter(function (s) {
          return s.t.toLowerCase().indexOf(typed) >= 0 && taken.indexOf(s.t.toLowerCase()) < 0 && s.t.toLowerCase() !== typed;
        });
        found.sort(function (a, b) { return (a.t.toLowerCase().indexOf(typed) === 0 ? 0 : 1) - (b.t.toLowerCase().indexOf(typed) === 0 ? 0 : 1); });
        found = found.slice(0, input.name === "graduation_year" || input.name === "other_language" ? 30 : 8);
        if (any) found.unshift({ t: any, flag: "", icon: "check" });
        if (input.name === "graduation_year" && !typed && f.current_status.value !== "studying") found.unshift({ t: STILL, flag: "", icon: "book" });
        clear(ul); nav.reset();
        found.forEach(function (s, i) {
          var icon = s.icon || ICONS[input.name] || (SUBJECT_ICONS.filter(function (r) { return r[0].test(s.t); })[0] || [0, "book"])[1];
          ul.appendChild(row(input.id + "-o" + i, s.t, s.flag, icon, function () { choose(s.t); }));
        });
        ul.hidden = !found.length; input.setAttribute("aria-expanded", String(!!found.length));
      }
      nav = keys(ul, input, function () { return !ul.hidden; }, open, close);
      input.addEventListener("focus", function () { if (any && input.value === any) input.select(); open(); });
      input.addEventListener("click", function () { if (ul.hidden) open(); });
      input.addEventListener("input", function (e) { if (!e.isTrusted) return; if (box) box.checked = false; open(); });
      input.addEventListener("blur", close);
    }

    /* A choose-one box: the real <select> stays in the form (value, label, validation); the list is drawn by us. */
    function dropdown(select) {
      var icon = select.getAttribute("data-icon") || "list", isCountry = select.name === "nationality" || select.name === "residence";
      var wrap = h("span", { class: "dc-dd" }), btn = h("button", { type: "button", class: "input dc-dd-btn", id: select.id + "-btn", "aria-haspopup": "listbox", "aria-expanded": "false" });
      var pop = h("div", { class: "suggest dc-pop" }), ul = h("ul", { class: "dc-list", role: "listbox", id: select.id + "-list" }), find = null;
      if (select.options.length > 12) { find = h("input", { type: "text", class: "input dc-find", placeholder: "Type to search", "aria-label": "Search the list", autocomplete: "off" }); pop.appendChild(find); }
      pop.appendChild(ul); pop.hidden = true;
      pop.addEventListener("mousedown", function (e) { if (e.target !== find) e.preventDefault(); });   // nor here
      select.parentNode.insertBefore(wrap, select); wrap.appendChild(select); wrap.appendChild(btn); wrap.appendChild(pop);
      select.classList.add("dc-native"); select.tabIndex = -1;
      var label = $("label[for=" + select.id + "]", form), nav;
      function flagOf(value) { return isCountry && value ? value.toLowerCase() : ""; }
      function paint() {
        var o = select.options[select.selectedIndex] || select.options[0];
        clear(btn); btn.appendChild(mark(flagOf(o.value), icon)); btn.appendChild(h("span", { class: "dc-dd-value", text: o.text })); btn.appendChild(symbol("chev-down"));
        btn.setAttribute("aria-label", (label ? label.textContent.replace("*", "").trim() + ": " : "") + o.text);
      }
      function isOpen() { return !pop.hidden; }
      function close() { pop.hidden = true; nav.reset(); btn.setAttribute("aria-expanded", "false"); }
      function choose(value) {
        select.value = value; close(); btn.focus();
        select.dispatchEvent(new Event("input", { bubbles: true })); select.dispatchEvent(new Event("change", { bubbles: true }));
      }
      function render() {
        var typed = find ? find.value.trim().toLowerCase() : "", chosen = -1, shown = 0;
        clear(ul); nav.reset();
        Array.prototype.forEach.call(select.options, function (o, i) {
          if (typed && o.text.toLowerCase().indexOf(typed) < 0) return;
          var li = row(select.id + "-o" + i, o.text, flagOf(o.value), icon, function () { choose(o.value); });
          if (o.value === select.value) { li.classList.add("chosen"); chosen = shown; }
          ul.appendChild(li); shown++;
        });
        if (chosen >= 0 || typed) nav.move(Math.max(chosen, 0));
      }
      function open() { if (find) find.value = ""; pop.hidden = false; btn.setAttribute("aria-expanded", "true"); render(); if (find) find.focus(); }
      nav = keys(ul, btn, isOpen, open, close);
      if (find) {
        var inner = keys(ul, find, isOpen, open, function () { close(); btn.focus(); });
        nav = { reset: function () { inner.reset(); }, move: inner.move };
        find.addEventListener("input", function (e) { e.stopPropagation(); render(); });
        find.addEventListener("change", function (e) { e.stopPropagation(); });
      }
      btn.addEventListener("click", function () { if (isOpen()) close(); else open(); });
      wrap.addEventListener("focusout", function (e) { if (!wrap.contains(e.relatedTarget)) close(); });
      document.addEventListener("click", function (e) { if (!wrap.contains(e.target) && !(label && label.contains(e.target))) close(); });
      select.addEventListener("focus", function () { btn.focus(); });
      select.addEventListener("change", paint);
      dropdowns.push(paint); paint();
    }
    $$("[data-combo]", form).forEach(combo);
    $$("select", form).forEach(dropdown);
    form.addEventListener("change", function (ev) {
      var t = ev.target, k = t.getAttribute && t.getAttribute("data-any");
      // Matric and Intermediate results are marks, so that is picked for them unless they already chose something.
      if (t.name === "current_level" && (t.value === "matric" || t.value === "intermediate") && !f.grading_scale.value) {
        f.grading_scale.value = "marks"; dropdowns.forEach(function (paint) { paint(); }); studying();
      }
      if (k) {
        if (t.checked && LISTS.indexOf(k) < 0) $$("input[name=" + k + "]", form).forEach(function (b) { b.checked = false; });
        showAny();
      } else if (t.type === "checkbox" && (t.name === "countries" || t.name === "funding") && t.checked) {
        $("[data-any=" + t.name + "]", form).checked = false;
      }
    });
    function gather() {
      var p = Object.assign({}, profile());           // fields stored earlier that this form does not show (such as language) are kept
      TEXT.forEach(function (n) { if (f[n]) p[n] = f[n].value.trim(); });
      LISTS.forEach(function (n) { p[n] = f[n].value.split(",").map(function (s) { return s.trim(); }).filter(Boolean).slice(0, 8); });
      FLAGS.forEach(function (n) { p[n] = f[n].checked; });
      p.marks_total = "";
      if (p.grading_scale === "marks") {                        // stored as the exact percentage of the two numbers
        var got = Number(p.grade), total = Number(f.marks_total.value), ok = p.grade !== "" && got >= 0 && total > 0 && got <= total;
        p.grading_scale = "percentage";
        p.grade = ok ? String(Math.round(got / total * 10000) / 100) : "";
        if (ok) p.marks_total = String(total);
      }
      p.countries = $$("input[name=countries]:checked", form).map(function (b) { return b.value; });
      p.funding = $$("input[name=funding]:checked", form).map(function (b) { return b.value; });
      p.any = $$("[data-any]:checked", form).map(function (b) { return b.getAttribute("data-any"); });
      p.any.forEach(function (k) { if (LISTS.indexOf(k) >= 0) p[k] = []; });
      return p;
    }
    load(); paintCompletion();
    form.addEventListener("dc-profile-load", function () { load(); paintCompletion(); });   // Scholar Manager brought an older profile across
    form.addEventListener("input", function () { studying(); var c = completion(gather()); $$("[data-dc-pct]").forEach(function (b) { var s = b.parentNode.querySelector(".dc-ring"); if (s) setRing(s, c.pct); b.textContent = c.pct + "%"; }); ok.hidden = true; });
    form.addEventListener("submit", function (ev) {
      ev.preventDefault(); err.hidden = true; ok.hidden = true;
      var want = gather();
      if (f.grading_scale.value === "marks" && f.grade.value.trim() && !want.marks_total) {
        err.textContent = "Enter your marks and the total marks, for example 950 out of 1100."; err.hidden = false; f.marks_total.focus(); return;
      }
      if (want.current_status === "studying" && !want.current_level) { err.textContent = "Choose what you are studying now."; err.hidden = false; f.current_level.focus(); return; }
      api("discover/profile", { profile: want }).then(function (j) { put(K.profile, j.profile); load(); paintCompletion(); buddy({ ev: "profile", pct: completion(want).pct }); ok.hidden = false;
        if (form.hasAttribute("data-dc-stay")) { form.dispatchEvent(new CustomEvent("dc-profile-saved", { bubbles: true })); return; }
        window.setTimeout(function () { var a = document.createElement("a"); a.href = "/scholarship-matcher/discover"; document.body.appendChild(a); a.click(); }, 600); })
        .catch(function (e) { err.textContent = e.message + (e.fields ? " " + Object.keys(e.fields).map(function (k) { return e.fields[k]; }).join(" ") : ""); err.hidden = false; });
    });
    if ($("[data-dc-delete-all]")) $("[data-dc-delete-all]").addEventListener("click", function () {
      if (!window.confirm("Delete your profile, saved scholarships, compare choices, reminders, application tracker and Scholar AI chats from this device?")) return;
      ["cs_profile", "cs_saved", "cs_recent", "cs_compare", "cs_reminders", "cs_apps", "cs_ai_chats", "cs_ai_active", "cs_buddy"].forEach(function (k) { try { localStorage.removeItem(k); } catch (e) {} });
      try { sessionStorage.removeItem("cs_compare"); sessionStorage.removeItem("cs_island"); } catch (e) {}
      window.location.reload();
    });
    if ($("[data-dc-clear]")) $("[data-dc-clear]").addEventListener("click", function () {
      if (!window.confirm("Remove your profile from this browser?")) return;
      try { localStorage.removeItem(K.profile); } catch (e) {}
      load(); paintCompletion(); ok.hidden = true;
    });
  };

  PAGES.saved = function () {
    var grid = $("[data-dc-grid]"), empty = $("[data-dc-empty]"), bar = $("[data-dc-cmpbar]"), txt = $("[data-dc-cmp-text]");
    function bar_() { var n = list(K.compare).length; bar.hidden = n === 0; txt.textContent = n + " selected" + (n < 2 ? " (choose at least 2, up to 3)" : ""); $("[data-dc-cmp-go]").setAttribute("aria-disabled", n < 2 ? "true" : "false"); }
    var board = $("[data-dc-board]"), lastCards = [];
    function paintBoard() {
      clear(board); var a = apps(), any = false;
      STATUS.forEach(function (st) {
        var col = h("div", { class: "dc-col" }, h("h3", { text: st })), n = 0;
        lastCards.forEach(function (c) { if (a[c.id] === st) { n++; col.appendChild(h("a", { class: "dc-col-item", href: c.url, text: c.title })); } });
        if (n) any = true; else col.appendChild(h("p", { class: "dc-muted", text: "None" }));
        board.appendChild(col);
      });
      $("[data-dc-board-wrap]").hidden = lastCards.length === 0;
      $("[data-dc-board-note]").hidden = any || lastCards.length === 0;
    }
    function render(cards) { lastCards = cards; fill(grid, cards, { selectable: true, tracker: true, onTrack: paintBoard, onSelect: bar_, onSaveChange: function (c, on) { if (!on) { var el = grid.children; savedCards().then(render); } } }); empty.hidden = cards.length > 0; bar_(); paintBoard(); }
    savedCards().then(function (cards) {
      var ids = cards.map(function (c) { return c.id; });
      put(K.compare, list(K.compare).filter(function (i) { return ids.indexOf(i) >= 0; })); render(cards);
    }).catch(function () { empty.hidden = false; });
    $("[data-dc-cmp-go]").addEventListener("click", function (ev) { if (list(K.compare).length < 2) ev.preventDefault(); });
  };

  PAGES.compare = function () {
    var table = $("[data-dc-table]"), empty = $("[data-dc-empty]"), panel = $("[data-dc-panel]");
    var result = $("[data-dc-result]"), diff = $("[data-dc-diff]"), swipe = $("[data-dc-swipe]"), jump = false;
    var save = $("[data-dc-save]"), share = $("[data-dc-share]"), profileLine = $("[data-dc-profile]");
    // A shared link's choice is applied once per visit, so removing one and reloading does not bring it back.
    var shared = result.getAttribute("data-shared");
    try {
      if (shared && sessionStorage.getItem("cs_shared") !== shared) { sessionStorage.setItem("cs_shared", shared); put(K.compare, shared.split(",").map(Number)); }
    } catch (e) { /* storage unavailable: the page still works without the shared choice */ }
    save.addEventListener("click", function () {
      list(K.compare).forEach(function (id) { if (!isSaved(id)) toggleSaved(id); });
      save.textContent = "Saved \u2713";
    });
    // A column heading a student can scan. The full name stays in the tooltip and on the scholarship's own page.
    function shortName(c) {
      var t = c.title.replace(/\s*\([^)]*\)/g, "").replace(/Erasmus Mundus( Joint)? Master(\u2019s|'s)?( Degree)?( in)?/i, "Erasmus Mundus:")
        .replace(/,?\s*\b20\d\d([-\u2013]\d{2,4})?( Intake| Call| Entry)?\b/gi, "").replace(/\s*\bScholarships?\b/gi, "")
        .replace(/\s+,/g, ",").replace(/[\s,:\u2013-]+$/, "").trim();
      if (t.length > 48) t = t.slice(0, 48).replace(/\s+\S*$/, "") + "\u2026";
      return t + (c.country_code ? " (" + c.country_code + ")" : "");
    }
    // Long record text is folded: the first words, with the rest one tap away. Nothing is rewritten or summarised.
    function fold(text) {
      if (text.length <= 110) return document.createTextNode(text);
      return h("details", { class: "dc-fold" }, h("summary", {}, h("span", { class: "dc-fold-short", text: text.slice(0, 100).replace(/\s+\S*$/, "") + "\u2026 more" }),
        h("span", { class: "dc-fold-less", text: "Less" })), h("p", { text: text }));
    }
    var ICONS = { cap: "M2 9l10-5 10 5-10 5-10-5zm4 2.5V16c0 1.5 2.700 3 6 3s6-1.500 6-3v-4.500", cal: "M5 5h14v15H5zM5 10h14M9 3v4M15 3v4",
      pin: "M12 21s-6-5.500-6-11a6 6 0 0 1 12 0c0 5.500-6 11-6 11zM12 12a2 2 0 1 0 0-4 2 2 0 0 0 0 4z",
      trophy: "M8 4h8v5a4 4 0 0 1-8 0zM8 6H5v1a3 3 0 0 0 3 3M16 6h3v1a3 3 0 0 1-3 3M12 13v4M8 20h8M10 17h4v3h-4z",
      globe: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18",
      bank: "M3 9l9-5 9 5zM5 10v8M10 10v8M14 10v8M19 10v8M3 20h18", money: "M9 4h6l-2 4h-2zM11 8c-4 2-6 5-6 8 0 3 3 4 7 4s7-1 7-4c0-3-2-6-6-8zM12 11v7M14 12.500h-3a1.500 1.500 0 0 0 0 3h2a1.500 1.500 0 0 1 0 3h-3",
      doc: "M6 3h9l4 4v14H6zM15 3v4h4M9 12h7M9 16h7", bars: "M5 20v-6M11 20V9M17 20V4M3 20h18", shield: "M12 3l8 3v5c0 5-3.500 8.500-8 10-4.500-1.500-8-5-8-10V6zM8.500 12l2.500 2.500 4.500-5",
      star: "M12 3l2.700 5.600 6.100.900-4.400 4.300 1 6.100L12 17l-5.400 2.900 1-6.100L3.200 9.500l6.100-.900z", chat: "M4 5h16v11H10l-5 4v-4H4z",
      send: "M20 4L3 11l7 3 3 7zM10 14l10-10", clock: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l3 2", check: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM8 12l3 3 5-6",
      alert: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v6M12 16.500v.200", crown: "M4 18h16M4 18L3 7l5 4 4-6 4 6 5-4-1 11", scale: "M12 4v16M7 20h10M5 7h14M5 7l-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z" };
    // What sits beside each row name, and the small mark beside a value.
    var ROW_ICON = { "Match": "trophy", "Country": "globe", "Organization": "bank", "Funding": "money", "What is covered": "doc", "Degree level": "bars", "Deadline": "cal",
      "Deadline notes": "doc", "Minimum qualification": "shield", "Minimum marks": "star", "Language": "chat", "International applicants": "globe", "Apply": "send" };
    function rowHead(name) { return h("th", { scope: "row" }, h("span", { class: "dc-rowico" }, svg(ROW_ICON[name])), h("span", { text: name })); }
    function valueMark(row, c, v) {
      if (row === "Country" && c.flag) return h("img", { class: "dc-miniflag", src: c.flag, alt: "" });
      var full = (c.funding_codes || []).indexOf("fully_funded") >= 0;
      var kind = row === "Funding" ? (full ? "check" : "alert") : row === "Deadline" ? "clock" : row === "International applicants" && /^yes/i.test(v) ? "check"
        : row === "Organization" || row === "Degree level" ? "bank" : row === "Match" ? "" : "doc";
      if (!kind) return null;
      var mark = svg(kind);
      mark.classList.add("dc-mark", "dc-mark-" + kind);
      return mark;
    }
    var ROWS = [["Match", function (c) { return c.match.percent === null ? "" : c.match.percent + "% (" + c.match.factors + " factor" + (c.match.factors === 1 ? "" : "s") + ")"; }],
      ["Country", function (c) { return c.country; }], ["Organization", function (c) { return c.facts.organization; }], ["Funding", function (c) { return c.funding; }],
      ["What is covered", function (c) { return c.facts.coverage; }], ["Degree level", function (c) { return (c.levels || []).join(", "); }],
      ["Deadline", function (c) { var cd = countdown(c); return c.deadline + (cd && c.deadline.indexOf(" left") < 0 ? " \u00b7 " + cd : ""); }],
      ["Deadline notes", function (c) { return c.facts.deadline_note; }], ["Minimum qualification", function (c) { return c.facts.qualification; }],
      ["Minimum marks", function (c) { return c.facts.marks; }],
      ["Language", function (c) {
        var known = !/unknown/i.test(c.facts.language), d = c.facts.language_details;
        // "Other English-language tests: Accepted: TOEFL ..." reads better as "Accepted tests: TOEFL ..."
        if (/^Accepted:/.test(d) && /^Other/i.test(c.facts.language)) return d.replace(/^Accepted:/, "Accepted tests:");
        return d ? (known ? c.facts.language + ": " : "") + d : known ? c.facts.language : "See the official website";
      }],
      ["International applicants", function (c) { return c.facts.international; }]];
    function filterRows() { $$("tr[data-same]", table).forEach(function (tr) { tr.hidden = diff.checked; }); }
    diff.addEventListener("change", filterRows);
    function measure() { swipe.hidden = result.hidden || table.scrollWidth <= table.clientWidth + 1; }
    window.addEventListener("resize", measure);
    // The floating helper steps aside while the table is on screen, so it never covers a column.
    if (window.IntersectionObserver) new IntersectionObserver(function (seen) { document.body.classList.toggle("dc-table-in-view", seen[0].isIntersecting); }).observe(table);
    function show() {
      var ids = list(K.compare);
      if (ids.length < 2) { result.hidden = true; return; }
      discover({ profile: profile(), compare: ids }).then(function (j) {
        clear(table);
        var head = h("tr", {}, h("th", { scope: "col", class: "dc-corner" }, svg("scale"), h("span", { text: "Scholarship comparison" })));
        j.items.forEach(function (c, i) {
          head.appendChild(h("th", { scope: "col", class: "dc-vshead" },
            i ? h("span", { class: "dc-vs", "aria-hidden": "true", text: "VS" }) : null,
            c.flag ? h("img", { class: "dc-bigflag", src: c.flag, alt: "" }) : null,
            h("a", { href: c.url, title: c.title, text: shortName(c) }),
            c.organization ? h("span", { class: "dc-orgtag" }, svg("cap"), h("span", { text: c.organization })) : null));
        });
        var percents = j.items.map(function (c) { return c.match.percent === null ? -1 : c.match.percent; });
        var best = Math.max.apply(null, percents);
        if (best < 0 || percents.filter(function (p) { return p === best; }).length !== 1) best = null;       // a tie has no winner
        var tb = h("tbody", {});
        var noProfile = j.items.every(function (c) { return c.match.percent === null; });
        profileLine.hidden = !noProfile;
        ROWS.forEach(function (r) {
          if (r[0] === "Match" && noProfile) return;
          var values = j.items.map(function (c) { return r[1](c) || ""; });
          if (r[0] === "Deadline notes" && !values.join("")) return;
          var tr = h("tr", { "data-row": r[0] }, rowHead(r[0]));
          if (values.every(function (v) { return v === values[0]; })) tr.setAttribute("data-same", ""); else tr.className = "dc-differs";
          values.forEach(function (v, i) {
            var c = j.items[i], td = h("td", {});
            if (r[0] === "Match" && best !== null && c.match.percent === best) {
              var crown = svg("crown"); crown.classList.add("dc-mark", "dc-mark-crown"); td.appendChild(crown); td.className = "dc-best";
            }
            var sign = v ? valueMark(r[0], c, v) : null;
            if (sign) td.appendChild(sign);
            if (v) td.appendChild(fold(v));
            else {
              var where = c.official_url && /^https?:\/\//i.test(c.official_url) ? c.official_url : c.url;
              td.appendChild(h("span", { text: "Not published. " }));
              td.appendChild(h("a", { href: where, target: "_blank", rel: "noopener", text: "Check with the programme" }));
            }
            if (r[0] === "Deadline" && !c.closed && typeof c.days_left === "number" && c.days_left <= 14) {
              td.appendChild(h("span", { class: "dc-urgent", text: "Closing soon" }));
              td.appendChild(h("a", { class: "dc-block-link", href: c.url + "#documents", text: "What documents do I need?" }));
            }
            tr.appendChild(td);
          });
          tb.appendChild(tr);
        });
        var last = h("tr", {}, rowHead("Apply"));
        j.items.forEach(function (c) { last.appendChild(h("td", {}, c.official_url && /^https?:\/\//i.test(c.official_url) ? h("a", { class: "btn btn-primary btn-sm", href: c.official_url, target: "_blank", rel: "noopener", text: "Official website" }) : "Not published", c.deadline_date && !c.closed ? h("a", { class: "btn btn-ghost btn-sm", href: "/calendar/" + c.id + ".ics", text: "Remind me (calendar)" }) : null)); });
        tb.appendChild(last);
        table.appendChild(h("table", { class: "dc-table" }, h("thead", {}, head), tb)); result.hidden = false; filterRows(); measure();
        save.textContent = ids.every(isSaved) ? "Saved \u2713" : "Save these scholarships";
        share.href = "https://wa.me/?text=" + encodeURIComponent("Compare these scholarships: " + window.location.origin + window.location.pathname + "?ids=" + ids.join(","));
        if (jump) { jump = false; result.scrollIntoView({ block: "start" }); }
      }).catch(function () { result.hidden = true; });
    }
    var titleEl = $("[data-dc-title]"), moreBtn = $("[data-dc-morelist]"), goBtn = $("[data-dc-go]"), current = [], shown = 0;
    var found = $("[data-dc-found]"), chosenBox = $("[data-dc-chosen]"), findForm = $("[data-dc-find]");
    function mark(button) {
      var on = list(K.compare).indexOf(Number(button.getAttribute("data-add"))) >= 0;
      button.textContent = on ? "Added \u2713" : "Add to compare";
      button.setAttribute("aria-pressed", on ? "true" : "false");
      var card = button.closest(".dc-pcard");
      if (card) card.classList.toggle("is-on", on);
    }
    function paintFoot() {
      var n = list(K.compare).length;
      goBtn.textContent = "Compare (" + n + ")";
      goBtn.disabled = n < 2;
    }
    function paintChosen() {
      var ids = list(K.compare); clear(chosenBox); $$("[data-add]", found).forEach(mark);
      paintFoot();
      empty.hidden = ids.length >= 2;
      if (!ids.length) return;
      discover({ profile: profile(), ids: ids }).then(function (j) {
        clear(chosenBox);
        chosenBox.appendChild(h("p", { class: "dc-muted", text: j.results.length + " of 3 chosen" + (j.results.length < 2 ? ": choose at least 2." : ".") }));
        j.results.forEach(function (c) {
          var x = h("button", { type: "button", class: "btn btn-ghost btn-sm", "aria-label": "Remove " + c.title, title: c.title, text: "\u00d7 " + shortName(c) });
          x.addEventListener("click", function () { put(K.compare, list(K.compare).filter(function (i) { return i !== c.id; })); paintChosen(); show(); });
          chosenBox.appendChild(x);
        });
      }).catch(function () {});
    }
    // Small line icons for the cards (fixed shapes written here, never taken from data).
    function svg(name) {
      var ns = "http://www.w3.org/2000/svg", el = document.createElementNS(ns, "svg"), path = document.createElementNS(ns, "path");
      el.setAttribute("viewBox", "0 0 24 24"); el.setAttribute("class", "dc-svg"); el.setAttribute("aria-hidden", "true");
      path.setAttribute("d", ICONS[name]); el.appendChild(path);
      return el;
    }
    // One scholarship as a card: flag, name (a link to its page), deadline, match and Add to compare.
    function item(c) {
      var add = h("button", { type: "button", class: "btn btn-primary btn-sm", "data-add": String(c.id) });
      add.addEventListener("click", function () {
        var l = list(K.compare);
        if (l.indexOf(c.id) >= 0) { put(K.compare, l.filter(function (i) { return i !== c.id; })); }
        else if (l.length >= 3) { add.textContent = "Maximum 3, remove one first"; return; }
        else { l.push(c.id); put(K.compare, l); }
        paintChosen(); show();
      });
      var banner = h("div", { class: "dc-pflag" }, c.flag ? h("img", { src: c.flag, alt: "", loading: "lazy" }) : null);
      var percent = c.match && c.match.percent !== null ? c.match.percent : null;
      var ring = h("div", { class: "dc-pring" }, h("span", { text: percent === null ? "\u2013" : percent + "%" }));
      ring.style.setProperty("--p", String(percent || 0));
      var match = h("div", { class: "dc-pmatch" }, ring, percent === null ? h("a", { href: "/scholarship-matcher/discover/profile", text: "Add profile" }) : h("small", { text: "Match" }));
      var card = h("li", { class: "dc-pcard" }, banner,
        h("div", { class: "dc-pmain" }, h("h3", {}, h("a", { href: c.url, text: c.title })), c.country ? h("span", { class: "dc-pill" }, svg("pin"), h("span", { text: c.country })) : null),
        h("div", { class: "dc-pdate" }, svg("cal"), h("div", {}, h("small", { text: "Apply by" }), h("b", { text: c.deadline || "See the official site" }))),
        match,
        h("div", { class: "dc-pactions" }, add));
      mark(add);
      card.classList.toggle("is-on", list(K.compare).indexOf(c.id) >= 0);
      return card;
    }
    /* "Add from...": the same list, filled from what the student already has elsewhere on the site. */
    var fromBtn = $("[data-dc-from]"), sources = $("[data-dc-sources]"), asked = 0;
    function menu(open) { sources.hidden = !open; fromBtn.setAttribute("aria-expanded", open ? "true" : "false"); }
    fromBtn.addEventListener("click", function () { menu(sources.hidden); });
    document.addEventListener("click", function (e) { if (!sources.hidden && !sources.contains(e.target) && e.target !== fromBtn) menu(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !sources.hidden) { menu(false); fromBtn.focus(); } });
    function say(text, label, href) {
      clear(found); current = []; shown = 0; moreBtn.hidden = true; panel.hidden = false;
      found.appendChild(h("li", { class: "dc-muted" }, h("span", { text: text + " " }), href ? h("a", { href: href, text: label }) : null));
    }
    // Eight cards at a time. Search results carry only a name, so their card details are fetched for the eight about to be shown.
    function more() {
      var chunk = current.slice(shown, shown + 8), turn = asked;
      var need = chunk.filter(function (c) { return c.deadline === undefined; }).map(function (c) { return c.id; });
      moreBtn.disabled = true;
      return cardsOf(need).then(function (full) {
        if (turn !== asked) return;
        if (!shown) clear(found);
        chunk.forEach(function (c) { found.appendChild(item(full.filter(function (f) { return f.id === c.id; })[0] || c)); });
        shown += chunk.length; moreBtn.disabled = false; moreBtn.hidden = shown >= current.length;
      }).catch(function () { if (turn === asked) say("That list did not load. Try again."); });
    }
    function present(title, cards) {
      titleEl.textContent = title; current = cards; shown = 0; panel.hidden = false; clear(found);
      paintFoot();
      return more();
    }
    moreBtn.addEventListener("click", more);
    // The list opens in its own window, so the page itself stays short.
    var dialog = $("[data-dc-dialog]");
    function openList() {
      if (panel.hidden) { titleEl.textContent = "Choose scholarships to compare (2 or 3)"; say("Loading\u2026"); }
      paintFoot();
      if (!dialog.open) dialog.showModal();
    }
    $("[data-dc-open]").addEventListener("click", openList);
    $("[data-dc-close]").addEventListener("click", function () { dialog.close(); });
    dialog.addEventListener("click", function (e) { if (e.target === dialog) dialog.close(); });        // a click outside the window
    goBtn.addEventListener("click", function () {
      dialog.close();
      if (result.hidden) jump = true; else result.scrollIntoView({ block: "start" });
    });
    $("[data-dc-clear]").addEventListener("click", function () { put(K.compare, []); paintChosen(); show(); });
    function cardsOf(ids) { return ids.length ? discover({ profile: profile(), ids: ids.slice(0, 50) }).then(function (j) { return j.results; }) : Promise.resolve([]); }
    var SOURCES = {
      saved: { load: function () { return cardsOf(list(K.saved)); }, none: ["You have not saved any scholarship yet.", "Browse scholarships", "/scholarships"] },
      manager: { load: function () {
        if (!window.SMStore) return Promise.reject(new Error("no store"));
        return window.SMStore.workspace().then(function (ws) {
          return cardsOf((ws.mgr_opportunities || []).map(function (o) { return Number(o.source_opportunity_id); }).filter(function (n, i, a) { return n > 0 && a.indexOf(n) === i; }));
        });
      }, none: ["Scholar Manager has no scholarship from this site yet.", "Open Scholar Manager", "/scholar-manager"] },
      all: { load: function () { return api("discover/search", { q: "all open" }).then(function (j) { return j.scholarships || []; }); }, none: ["No open scholarship right now.", "Browse scholarships", "/scholarships"] },
      matcher: { load: function () {
        return discover({ profile: profile(), sort: "match" }).then(function (j) { return j.results; }, function (e) { if (e.fields) return null; throw e; });
      }, none: ["No matches for your profile right now.", "Check your profile", "/scholarship-matcher/discover/profile"] }
    };
    $$("[data-source]", sources).forEach(function (b) {
      b.addEventListener("click", function () {
        var name = b.getAttribute("data-source"), source = SOURCES[name], turn = ++asked;
        menu(false);
        titleEl.textContent = b.textContent.trim();
        say("Loading\u2026");
        openList();
        source.load().then(function (cards) {
          if (turn !== asked) return;                       // a later choice wins
          if (cards === null) return say("The Matcher needs your profile first.", "Add your profile", "/scholarship-matcher/discover/profile");
          if (!cards.length) return say.apply(null, source.none);
          present(b.textContent.trim() + " (" + cards.length + ")", cards);
        }).catch(function () { if (turn === asked) say("That list did not load. Try again."); });
      });
    });
    findForm.addEventListener("submit", function (ev) {
      ev.preventDefault(); asked++;
      var q = findForm.elements.q.value.trim(), turn = asked;
      if (q.length < 2) return;
      titleEl.textContent = "Search results";
      say("Loading\u2026");
      openList();
      api("discover/search", { q: q }).then(function (j) {
        if (turn !== asked) return;
        var rows = j.scholarships || [];
        if (!rows.length) return say("We don\u2019t have this one yet.", "Browse all scholarships", "/scholarships");
        present("Search results (" + rows.length + ")", rows);
      }).catch(function () { if (turn === asked) say("The search did not load. Try again."); });
    });
    paintChosen(); show();
    function others() {                                   // the profile's matches when there is one, else every open listing
      return SOURCES.matcher.load().catch(function () { return null; }).then(function (cards) { return cards && cards.length ? cards : SOURCES.all.load(); });
    }
    savedCards().then(function (saved) {
      if (list(K.compare).length < 2 && saved.length >= 2) put(K.compare, saved.slice(0, 2).map(function (c) { return c.id; }));
      paintChosen(); show();
      return others().catch(function () { return []; }).then(function (rest) {
        var ids = saved.map(function (c) { return c.id; });
        var cards = saved.concat(rest.filter(function (c) { return ids.indexOf(c.id) < 0; }));
        if (asked) return;                                                    // a search already made wins
        if (cards.length) present("Choose scholarships to compare (2 or 3)", cards);
        else say("No open scholarship right now.", "Browse scholarships", "/scholarships");
      });
    }).catch(function () { /* the search above still works */ });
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
          lb.addEventListener("click", function () { var on = lb.getAttribute("aria-pressed") !== "true"; setLocalReminder(c.id, on ? parseInt(days.value, 10) : 0); if (on) buddy({ ev: "remind" }); lb.setAttribute("aria-pressed", on ? "true" : "false"); lb.textContent = on ? "On this device \u2713" : "Remind me on this device"; });
          var form = h("form", { class: "dc-remind-form", novalidate: "novalidate" },
            h("input", { class: "input", type: "email", name: "email", autocomplete: "email", maxlength: "254", placeholder: "you@example.com", "aria-label": "Email for the reminder" }),
            h("label", { class: "dc-check-row" }, h("input", { type: "checkbox", name: "consent" }), h("span", { text: "I agree to receive this one reminder email." })),
            h("button", { class: "btn btn-ghost btn-sm", type: "submit", text: "Email me" }));
          var msg = h("p", { class: "dc-muted", role: "status" });
          reminderForm(c.id, form, msg);
          li.appendChild(h("div", { class: "dc-alert-controls" }, days, lb, h("a", { class: "btn btn-ghost btn-sm", href: "/calendar/" + c.id + ".ics", text: "Add to calendar" })));
          if (root.getAttribute("data-email-reminders") === "1") { li.appendChild(form); li.appendChild(msg); }   /* one reminder system: the e-mail box shows only when the site sends reminder e-mails */
        }
        ul.appendChild(li);
      });
    }).catch(function () { empty.hidden = false; });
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
  (function migrateOldCompare() {            // the old matcher kept the compare choice in sessionStorage; carry it over once
    try {
      var old = JSON.parse(sessionStorage.getItem("cs_compare") || "[]");
      if (Array.isArray(old) && old.length && !list(K.compare).length) put(K.compare, old.filter(function (x) { return typeof x === "number"; }).slice(0, 3));
    } catch (e) {}
  })();
  paintSavedCount();
  if (PAGES[PAGE]) PAGES[PAGE]();
})();
