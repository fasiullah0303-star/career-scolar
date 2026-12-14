/* Smart Scholarship Matcher front end. Plain JavaScript, no dependencies.
   Rules: every value shown from the server or from storage is inserted with textContent (never innerHTML);
   eligibility is never calculated here, only displayed (the server does it); the profile never goes into a URL. */
(function () {
  "use strict";
  var root = document.querySelector("[data-mx-page]");
  if (!root) return;
  var PAGE = root.getAttribute("data-mx-page"), CSRF = root.getAttribute("data-csrf") || "";
  var KEYS = { profile: "cs_profile", saved: "cs_saved", apps: "cs_apps", chats: "cs_ai_chats" };
  var STATUS = ["Not started", "Preparing", "Submitted", "Under review", "Accepted", "Rejected"];
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); }
  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }
  function set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function h(tag, attrs) {
    var el = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "class") el.className = attrs[k]; else if (k === "text") el.textContent = attrs[k];
      else if (k.slice(0, 2) === "on") el.addEventListener(k.slice(2), attrs[k]); else if (attrs[k] !== false && attrs[k] != null) el.setAttribute(k, attrs[k]);
    });
    for (var i = 2; i < arguments.length; i++) { var c = arguments[i]; if (c == null || c === false) continue; el.appendChild(typeof c === "string" ? document.createTextNode(c) : c); }
    return el;
  }
  function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); return el; }
  function post(url, body) {
    return fetch(url, { method: "POST", headers: { "Content-Type": "application/json", "X-CSRF-Token": CSRF }, body: JSON.stringify(body), credentials: "same-origin" })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) throw new Error(j.error || "Something went wrong. Please try again."); return j; }); });
  }
  function profile() { return get(KEYS.profile, null); }
  function refreshSaved() { document.dispatchEvent(new Event("cs:refresh")); }

  /* ---------- score ring */
  function ring(score) {
    var NS = "http://www.w3.org/2000/svg", mk = function (t, a) { var e = document.createElementNS(NS, t); Object.keys(a).forEach(function (k) { e.setAttribute(k, a[k]); }); return e; };
    var none = score == null;
    var s = mk("svg", { "class": "mx-ring" + (none ? " is-empty" : ""), viewBox: "0 0 64 64", role: "img", "aria-label": none ? "No preference score" : "Preference match " + score + " percent" });
    s.appendChild(mk("circle", { "class": "mx-ring-bg", cx: 32, cy: 32, r: 26 }));
    var fg = mk("circle", { "class": "mx-ring-fg", cx: 32, cy: 32, r: 26 }); s.appendChild(fg);
    var t = mk("text", { x: 32, y: 37, "text-anchor": "middle", "class": "mx-ring-num" }); t.textContent = none ? "\u2013" : score + "%"; s.appendChild(t);
    if (none) return s;
    var off = 163.4 * (1 - score / 100);
    if (reduce) fg.style.strokeDashoffset = off; else requestAnimationFrame(function () { requestAnimationFrame(function () { fg.style.strokeDashoffset = off; }); });
    return s;
  }

  /* ---------- result card */
  var CMP = "cs_compare";
  function cmpIds() { try { return JSON.parse(sessionStorage.getItem(CMP) || "[]"); } catch (e) { return []; } }
  function cmpSave(a) { try { sessionStorage.setItem(CMP, JSON.stringify(a)); } catch (e) {} }

  function card(r, opts) {
    opts = opts || {};
    var checks = h("ul", { "class": "mx-checks" });
    r.checks.filter(function (c) { return ["degree", "nationality", "marks", "language"].indexOf(c.id) !== -1; }).forEach(function (c) {
      var word = c.result === "pass" ? "Satisfied" : c.result === "fail" ? "Not met" : (c.id === "language" || c.id === "marks") && /not stated|No minimum/i.test(c.detail) ? "Not specified" : "Needs verification";
      checks.appendChild(h("li", { "class": c.result, title: c.detail }, c.label + ": " + word));
    });
    var inCmp = cmpIds().indexOf(r.id) !== -1;
    return h("article", { "class": "mx-result" },
      h("div", {},
        h("span", { "class": "mx-cat " + r.category }, r.category_label),
        h("h3", {}, h("a", { href: "/scholarship-matcher/scholarship/" + r.id, text: r.title })),
        h("p", { "class": "mx-muted", text: r.organization }),
        h("div", { "class": "mx-meta" }, r.country ? h("span", { text: r.country }) : null, r.levels.length ? h("span", { text: r.levels.join(", ") }) : null,
          h("span", { text: "Subject: " + (r.subject || "Not specified") }), h("span", { text: "Funding: " + (r.funding.join(", ") || "Not specified") }),
          h("span", { text: "Deadline: " + (r.deadline_human || "Not announced") + (r.days_left != null ? " (" + r.days_left + " days left)" : "") }),
          r.verified ? h("span", { text: "Checked: " + r.verified }) : null),
        checks,
        h("p", { "class": "mx-muted", text: r.status_label }),
        h("p", { "class": "mx-muted mx-confidence", text: r.confidence.confirmed + " of " + r.confidence.total + " checks confirmed" + (r.confidence.unknown ? ", " + r.confidence.unknown + " to verify" : "") + (r.confidence.failed ? ", " + r.confidence.failed + " not met" : "") }),
        h("div", { "class": "mx-btns" },
          h("a", { "class": "btn btn-primary btn-sm", href: "/scholarship-matcher/scholarship/" + r.id }, "View details"),
          h("button", { "class": "btn btn-ghost btn-sm mx-save", type: "button", "data-save-id": r.id, "aria-pressed": "false" }, h("span", { "data-save-text": "", "data-off": "Save" }, "Save")),
          h("label", { "class": "mx-check-inline" }, h("input", { type: "checkbox", checked: inCmp ? "" : false, onchange: function (e) { toggleCompare(r.id, e.target); } }), "Compare"),
          h("a", { "class": "btn btn-ghost btn-sm", href: "/scholarship-matcher/assistant?s=" + r.id }, "Ask Scholar AI"),
          r.official_url ? h("a", { "class": "btn btn-ghost btn-sm", href: r.official_url, target: "_blank", rel: "noopener" }, "Official page") : null)),
      h("div", { "class": "mx-scorecol", title: r.score_explanation }, ring(r.score), h("p", { "class": "mx-scorecap", text: r.score_label })));
  }
  function toggleCompare(id, box) {
    var a = cmpIds(), i = a.indexOf(id);
    if (i === -1) { if (a.length >= 3) { box.checked = false; alert("You can compare up to 3 scholarships."); return; } a.push(id); } else a.splice(i, 1);
    cmpSave(a); updateCompareBar();
  }
  function updateCompareBar() {
    var bar = $("[data-comparebar]"); if (!bar) return; var a = cmpIds();
    bar.hidden = a.length === 0; $("[data-compare-count]", bar).textContent = a.length + " selected" + (a.length < 2 ? " (choose at least 2)" : "");
    $("a", bar).classList.toggle("is-off", a.length < 2);
  }
  function noProfile(box) {
    clear(box).appendChild(h("div", { "class": "mx-empty" }, h("h2", { text: "Build your profile first" }), h("p", { text: "Your matches are based on your profile, which is saved only in this browser." }),
      h("a", { "class": "btn btn-primary", href: "/scholarship-matcher/profile" }, "Build my profile")));
  }

  /* ---------- profile wizard */
  var FIELD_LABELS = { nationality: "Nationality", residence: "Residence", current_status: "Current situation", current_level: "Studying now", completed: "Highest qualification", desired_degree: "Level wanted", grading_scale: "Grading system", grade: "Result", subjects: "Subjects", countries: "Preferred countries", funding: "Funding wishes", ielts_status: "IELTS", toefl_status: "TOEFL" };
  function readForm(form) {
    var p = {}, fd = new FormData(form);
    ["nationality", "residence", "age_range", "language", "completed", "current_status", "current_level", "desired_degree", "institution", "grading_scale", "achievements", "ielts_status", "toefl_status", "other_language"].forEach(function (k) { p[k] = (fd.get(k) || "").toString().trim(); });
    ["graduation_year", "grade", "ielts_score", "toefl_score"].forEach(function (k) { var v = (fd.get(k) || "").toString().trim(); p[k] = v === "" ? null : Number(v); });
    ["research_experience", "work_experience", "english_medium", "results_awaited"].forEach(function (k) { p[k] = !!fd.get(k); });
    p.countries = fd.getAll("countries"); p.funding = fd.getAll("funding");
    ["subjects", "research_interests", "universities"].forEach(function (k) { p[k] = (fd.get(k) || "").toString().split(",").map(function (s) { return s.trim(); }).filter(Boolean); });
    return p;
  }
  function fillForm(form, p) {
    if (!p) return;
    Object.keys(p).forEach(function (k) {
      var els = form.elements[k]; if (!els) return; var v = p[k];
      if (els.length && els[0] && els[0].type === "checkbox") { $$("input[name='" + k + "']", form).forEach(function (c) { c.checked = (v || []).indexOf(c.value) !== -1; }); }
      else if (els.type === "checkbox") els.checked = !!v;
      else els.value = Array.isArray(v) ? v.join(", ") : (v == null ? "" : v);
    });
  }
  function initProfile() {
    var form = $("[data-profile-form]"), steps = $$(".mx-step", form), n = 0, total = steps.length;
    var prev = $("[data-prev]"), next = $("[data-next]"), submit = $("[data-submit]"), err = $("[data-form-error]");
    fillForm(form, profile());
    function isSchool() { var p = readForm(form); return p.current_level === "matric" || p.current_level === "intermediate" || p.desired_degree === "school" || p.desired_degree === "intermediate"; }
    function adapt() {
      var studying = form.elements.current_status.value === "studying";
      $$("[data-when-studying]", form).forEach(function (el) { el.hidden = !studying; });
      var school = isSchool(), scale = form.elements.grading_scale;
      $$("option", scale).forEach(function (o) { var off = school && o.value !== "" && o.value !== "percentage"; o.hidden = off; o.disabled = off; });
      if (school && scale.value !== "percentage") scale.value = "percentage";   // the only system shown to school students
      $("[data-school-note]", form).hidden = !school; $("[data-university-only]", form).hidden = school;
    }
    ["current_status", "current_level", "desired_degree"].forEach(function (k) { form.elements[k].addEventListener("change", adapt); });
    adapt();
    function setErr(name, msg) { var e = document.getElementById("e-" + name), f = form.elements[name]; if (e) e.textContent = msg || ""; if (f && f.setAttribute) { if (msg) f.setAttribute("aria-invalid", "true"); else f.removeAttribute("aria-invalid"); } }
    function validate(i) {
      var p = readForm(form), ok = true; err.textContent = "";
      ["nationality", "current_status", "current_level", "completed", "desired_degree", "grade", "ielts_score", "toefl_score"].forEach(function (k) { setErr(k, ""); });
      if (i === 0 && !p.nationality) { setErr("nationality", "Choose your nationality."); ok = false; }
      if (i === 1) { if (!p.current_status) { setErr("current_status", "Choose your current situation."); ok = false; } if (p.current_status === "studying" && !p.current_level) { setErr("current_level", "Choose what you are studying now."); ok = false; } if (!p.completed) { setErr("completed", "Choose the highest qualification you have completed."); ok = false; } if (!p.desired_degree) { setErr("desired_degree", "Choose the degree you want to study."); ok = false; } }
      if (i === 2 && p.grade != null) {
        var max = { cgpa4: 4, cgpa5: 5, cgpa10: 10, percentage: 100 }[p.grading_scale];
        if (!max) { setErr("grade", "Choose a grading system first."); ok = false; } else if (isNaN(p.grade) || p.grade < 0 || p.grade > max) { setErr("grade", "Enter a result between 0 and " + max + " for the system you chose."); ok = false; }
      }
      if (i === 4) { [["ielts", 9], ["toefl", 120]].forEach(function (t) { var s = p[t[0] + "_score"]; if (p[t[0] + "_status"] === "have" && s != null && (isNaN(s) || s < 0 || s > t[1])) { setErr(t[0] + "_score", "Enter a score between 0 and " + t[1] + "."); ok = false; } }); }
      if (!ok) { var bad = $("[aria-invalid='true']", steps[i]); if (bad) bad.focus(); err.textContent = "Please fix the highlighted answers."; }
      return ok;
    }
    function review() {
      var p = readForm(form), box = clear($("[data-review]")), wrap = h("div", { "class": "mx-review" });
      Object.keys(FIELD_LABELS).forEach(function (k) { var v = p[k]; if (Array.isArray(v)) v = v.join(", "); if (v === null || v === "" || (Array.isArray(p[k]) && !p[k].length)) v = "Not provided"; wrap.appendChild(h("dl", {}, h("dt", { text: FIELD_LABELS[k] }), h("dd", { text: String(v) }))); });
      wrap.appendChild(h("button", { "class": "btn btn-ghost btn-sm", type: "button", onclick: function () { show(0); } }, "Edit answers"));
      box.appendChild(wrap);
    }
    function show(i) {
      n = i; steps.forEach(function (s, k) { s.hidden = k !== i; });
      $("[data-step-count]").textContent = "Step " + (i + 1) + " of " + total; $("[data-step-title]").textContent = steps[i].getAttribute("data-title");
      $("[data-progress-fill]").style.width = Math.round(((i + 1) / total) * 100) + "%";
      adapt(); prev.hidden = i === 0; next.hidden = i === total - 1; submit.hidden = i !== total - 1; if (i === total - 1) review();
      var f = $("input, select", steps[i]); if (f && !reduce) window.scrollTo({ top: 0 }); if (f) f.focus({ preventScroll: true });
    }
    next.addEventListener("click", function () { if (validate(n)) show(n + 1); });
    prev.addEventListener("click", function () { show(n - 1); });
    form.addEventListener("keydown", function (e) { if (e.key === "Enter" && e.target.tagName !== "TEXTAREA" && n < total - 1) { e.preventDefault(); next.click(); } });
    form.addEventListener("submit", function (e) {
      e.preventDefault(); if (submit.disabled) return;
      for (var i = 0; i < total - 1; i++) if (!validate(i)) { show(i); return; }
      submit.disabled = true; submit.classList.add("is-loading"); set(KEYS.profile, readForm(form)); location.href = "/scholarship-matcher/results";
    });
    show(0);
  }

  /* ---------- results: filtering, sorting and paging happen on the server; the browser only asks for the next page */
  function initResults() {
    var list = $("[data-list]"), moreBox = $("[data-more-box]"), p = profile(), PER = 20;
    var items = [], seen = {}, state = { page: 0, total: 0, hasMore: false }, token = 0, busy = false, timer = null, facetsDone = false;
    function filters() {
      var f = {}; $$("[data-f]").forEach(function (el) { var k = el.getAttribute("data-f"); f[k === "score" ? "min_score" : k] = el.value; });
      f.min_score = Number(f.min_score || 0); return f;
    }
    function sortKey() { return $("[data-sort]").value; }
    function summaryBar(j) {
      var sm = $("[data-summary]"); sm.hidden = false; clear(sm); var x = j.summary;
      [["Eligible", x.eligible], ["Likely matches", x.likely_match], ["Needs verification", x.needs_verification + x.insufficient_information], ["Saved scholarships", get(KEYS.saved, []).length]].forEach(function (t) { sm.appendChild(h("div", { "class": "mx-stat" }, h("b", { text: String(t[1]) }), t[0])); });
    }
    function countries(j) {
      if (facetsDone) return; facetsDone = true; var sel = $("[data-f='country']"), cur = sel.value; clear(sel).appendChild(h("option", { value: "", text: "All countries" }));
      j.countries.forEach(function (c) { sel.appendChild(h("option", { value: c.code, text: c.name })); }); sel.value = cur;
    }
    function paint() {
      list.setAttribute("aria-busy", "false"); clear(list); clear(moreBox); moreBox.hidden = true;
      $("[data-count]").textContent = state.total + " result" + (state.total === 1 ? "" : "s") + (items.length < state.total ? " (showing " + items.length + ")" : "");
      if (!items.length) { list.appendChild(h("div", { "class": "mx-empty" }, h("h2", { text: "No Matching Scholarships Found" }), h("p", { text: "Try adjusting your filters or updating your academic profile." }),
        h("a", { "class": "btn btn-primary", href: "/scholarship-matcher/profile" }, "Edit profile"), " ", h("a", { "class": "btn btn-ghost", href: "/scholarships" }, "Explore All Scholarships"))); return; }
      items.forEach(function (r) { list.appendChild(card(r)); });
      moreBox.hidden = false;
      if (state.hasMore) moreBox.appendChild(h("button", { "class": "btn btn-primary", type: "button", "data-more": "", onclick: function () { fetchPage(false); } }, "Load more (" + (state.total - items.length) + " remaining)"));
      else moreBox.appendChild(h("p", { "class": "mx-muted", role: "status", text: "You have seen all " + state.total + " result" + (state.total === 1 ? "" : "s") + "." }));
      refreshSaved(); updateCompareBar();
    }
    function fail(e, reset) {
      var box = h("div", { "class": "mx-empty", role: "alert" }, h("h2", { text: reset ? "We could not load your matches" : "We could not load more results" }), h("p", { text: e.message }),
        h("button", { "class": "btn btn-primary", type: "button", onclick: function () { fetchPage(reset); } }, "Try again"));
      if (reset) { clear(list).appendChild(box); list.setAttribute("aria-busy", "false"); clear(moreBox); } else { clear(moreBox).appendChild(box); }
    }
    function fetchPage(reset) {
      if (!p) { noProfile(list); return; }
      if (busy && !reset) return;
      var my = ++token; busy = true;
      if (reset) { items = []; seen = {}; state = { page: 0, total: 0, hasMore: false }; clear(list).appendChild(h("div", { "class": "mx-skel" })); list.setAttribute("aria-busy", "true"); clear(moreBox); moreBox.hidden = true; }
      else { var b = $("[data-more]", moreBox); if (b) { b.disabled = true; b.classList.add("is-loading"); b.textContent = "Loading..."; } }
      post("/scholarship-matcher/api/match", { profile: p, filters: filters(), sort: sortKey(), page: state.page + 1, per_page: PER }).then(function (j) {
        if (my !== token) return; busy = false;
        j.results.forEach(function (r) { if (!seen[r.id]) { seen[r.id] = true; items.push(r); } });
        state.page = j.page; state.total = j.total; state.hasMore = j.has_more;
        $("[data-disclaimer]").textContent = j.disclaimer + " " + (j.score_note || ""); countries(j); summaryBar(j); paint();
      }).catch(function (e) { if (my !== token) return; busy = false; fail(e, reset); });
    }
    function changed() { $("[data-score-out]").textContent = filters().min_score; clearTimeout(timer); timer = setTimeout(function () { fetchPage(true); }, 250); }
    $$("[data-f], [data-sort]").forEach(function (el) { el.addEventListener(el.type === "search" || el.type === "range" ? "input" : "change", changed); });
    $("[data-reset]").addEventListener("click", function () { $$("[data-f]").forEach(function (el) { el.value = el.type === "range" ? 0 : ""; }); changed(); });
    $("[data-refresh]").addEventListener("click", function () { facetsDone = false; fetchPage(true); });
    var ft = $("[data-filter-toggle]"), fb = $("[data-filter-body]");
    function fsync() { var small = window.matchMedia("(max-width: 640px)").matches; fb.hidden = small && ft.getAttribute("aria-expanded") !== "true"; }
    ft.addEventListener("click", function () { ft.setAttribute("aria-expanded", String(ft.getAttribute("aria-expanded") !== "true")); fsync(); }); window.addEventListener("resize", fsync); fsync();
    $("[data-compare-clear]").addEventListener("click", function () { cmpSave([]); updateCompareBar(); paint(); });
    fetchPage(true);
  }

  /* ---------- detail */
  function initDetail() {
    var id = Number(root.getAttribute("data-id")), p = profile(), side = $("[data-side]"), box = $("[data-breakdown]");
    var dl = root.getAttribute("data-deadline"), cd = $("[data-countdown]");
    if (dl && cd) { var d = Math.ceil((new Date(dl) - new Date()) / 86400000); cd.textContent = d < 0 ? "The deadline has passed." : d === 0 ? "Closes today." : d + " day" + (d === 1 ? "" : "s") + " left"; }
    if (!p) { clear(box).appendChild(h("p", {}, "Build a profile to see how this scholarship fits you. ", h("a", { href: "/scholarship-matcher/profile", text: "Build my profile" }))); return; }
    post("/scholarship-matcher/api/match", { profile: p, ids: [id] }).then(function (j) {
      var r = j.results[0]; if (!r) return;
      clear(box); var ul = h("ul", { "class": "mx-checks" });
      r.checks.forEach(function (c) { ul.appendChild(h("li", { "class": c.result }, h("strong", { text: c.label + ": " }), c.detail)); });
      box.appendChild(h("p", {}, h("span", { "class": "mx-cat " + r.category, text: r.category_label }), " " + r.status_label)); box.appendChild(ul);
      box.appendChild(h("p", { "class": "mx-muted", text: r.status_reason + " " + r.confidence.confirmed + " of " + r.confidence.total + " checks confirmed." }));
      box.appendChild(h("h3", { text: "Preference match: " + r.score_label }));
      box.appendChild(h("p", { "class": "mx-muted", text: r.score_explanation + " " + (j.score_note || "") }));
      if (r.breakdown.length) {
        var tb = h("table", { "class": "mx-table mx-breakdown" }, h("thead", {}, h("tr", {}, h("th", { scope: "col", text: "Factor" }), h("th", { scope: "col", text: "Weight" }), h("th", { scope: "col", text: "Fit" }), h("th", { scope: "col", text: "Points" }), h("th", { scope: "col", text: "Why" }))));
        var tbody = h("tbody"); r.breakdown.forEach(function (x) { tbody.appendChild(h("tr", {}, h("th", { scope: "row", text: x.label }), h("td", { text: x.weight + "%" }), h("td", { text: Math.round(x.fit * 100) + "%" }), h("td", { text: String(x.points) }), h("td", { text: x.text }))); });
        tb.appendChild(tbody); box.appendChild(h("div", { "class": "mx-tablewrap" }, tb));
      }
      box.appendChild(h("p", { "class": "mx-disclaimer", text: j.disclaimer }));
      side.hidden = false; var rs = $(".mx-ring", side); if (rs) rs.replaceWith(ring(r.score)); $("[data-status]", side).textContent = r.category_label + " · " + r.status_label;
      refreshSaved();
    }).catch(function (e) { clear(box).appendChild(h("p", { role: "alert", text: e.message })); });
  }

  /* ---------- compare */
  function initCompare() {
    var ids = cmpIds(), box = $("[data-compare]"), p = profile();
    if (ids.length < 2) { clear(box).appendChild(h("div", { "class": "mx-empty" }, h("p", { text: "Choose two or three scholarships from your results to compare." }), h("a", { "class": "btn btn-primary", href: "/scholarship-matcher/results" }, "Go to results"))); return; }
    var body = { ids: ids }; if (p) body.profile = p;
    post("/scholarship-matcher/api/match", body).then(function (j) {
      var rs = j.results, rows = [
        ["Country", function (r) { return r.country; }], ["Organization", function (r) { return r.facts.organization; }], ["Degree", function (r) { return r.levels.join(", "); }],
        ["Subject", function (r) { return r.subject; }], ["Funding", function (r) { return r.funding.join(", "); }], ["What is covered", function (r) { return r.facts.coverage; }],
        ["Deadline", function (r) { return r.deadline_human; }], ["Academic requirement", function (r) { return r.facts.qualification || r.facts.marks; }],
        ["Language", function (r) { return r.facts.language + (r.facts.language_details ? ": " + r.facts.language_details : ""); }],
        ["International applicants", function (r) { return r.facts.international; }]];
      if (p) rows.push(["Eligibility", function (r) { return r.category_label + " (" + r.status_label + ")"; }], ["Preference match", function (r) { return r.score == null ? "Not scored" : r.score + "% (" + r.score_label + ")"; }]);
      var t = h("table", { "class": "mx-table" }), hr = h("tr", {}, h("th", { scope: "col", text: "" }));
      rs.forEach(function (r) { hr.appendChild(h("th", { scope: "col" }, h("a", { href: "/scholarship-matcher/scholarship/" + r.id, text: r.title }))); });
      t.appendChild(h("thead", {}, hr)); var tb = h("tbody"); t.appendChild(tb);
      rows.forEach(function (row) { var tr = h("tr", {}, h("th", { scope: "row", text: row[0] })); rs.forEach(function (r) { var v = row[1](r); tr.appendChild(h("td", { text: v && v !== "Not stated" ? v : "Not specified" })); }); tb.appendChild(tr); });
      var lk = h("tr", {}, h("th", { scope: "row", text: "Official page" })); rs.forEach(function (r) { lk.appendChild(h("td", {}, r.official_url ? h("a", { href: r.official_url, target: "_blank", rel: "noopener", text: "Open official page" }) : "Not specified")); }); tb.appendChild(lk);
      clear(box).appendChild(t);
      if (!p) box.appendChild(h("p", { "class": "mx-muted" }, "Build a profile to also compare your eligibility. ", h("a", { href: "/scholarship-matcher/profile", text: "Build my profile" })));
    }).catch(function (e) { clear(box).appendChild(h("p", { role: "alert", text: e.message })); });
  }

  /* ---------- dashboard */
  function bars(title, rows) {
    var max = Math.max.apply(null, rows.map(function (r) { return r.n; }).concat([1])), c = h("div", { "class": "mx-chart" }, h("h3", { text: title }));
    rows.forEach(function (r) { var i = h("i"); c.appendChild(h("div", { "class": "mx-bar-row" }, h("span", { text: r.label }), h("span", {}, i), h("b", { text: String(r.n) }))); requestAnimationFrame(function () { i.style.width = Math.round(100 * r.n / max) + "%"; }); });
    return c;
  }
  function initDashboard() {
    var p = profile(); if (!p) { $("[data-empty]").hidden = false; return; }
    $("[data-body]").hidden = false;
    var keys = ["nationality", "completed", "desired_degree", "grading_scale", "grade", "countries", "subjects", "funding", "ielts_status"], filled = keys.filter(function (k) { var v = p[k]; return Array.isArray(v) ? v.length : (v !== "" && v != null && v !== "none"); });
    var pct = Math.round(100 * filled.length / keys.length), bar = $("[data-completion-bar]"); bar.setAttribute("aria-valuenow", pct); $("span", bar).style.width = pct + "%";
    $("[data-missing]").textContent = "Profile completion: " + pct + "%" + (filled.length < keys.length ? ". Missing: " + keys.filter(function (k) { return filled.indexOf(k) === -1; }).map(function (k) { return FIELD_LABELS[k] || k; }).join(", ") : "");
    var pf = clear($("[data-profile]")), dl = h("dl", { "class": "mx-facts" }); ["nationality", "completed", "desired_degree", "countries"].forEach(function (k) { var v = p[k]; v = Array.isArray(v) ? v.join(", ") : v; dl.appendChild(h("div", { "class": "mx-fact" }, h("dt", { text: FIELD_LABELS[k] }), h("dd", { text: v || "Not provided" }))); }); pf.appendChild(dl);
    $("[data-delete-data]").addEventListener("click", function () { if (confirm("Delete your profile, saved scholarships, application tracker and Scholar AI chats from this device?")) { ["cs_profile", "cs_saved", "cs_apps", "cs_ai_chats", "cs_ai_active"].forEach(function (k) { try { localStorage.removeItem(k); } catch (e) {} }); location.reload(); } });
    var apps = get(KEYS.apps, {}), saved = get(KEYS.saved, []);
    var tracked = Object.keys(apps).map(Number).filter(Boolean), want = saved.concat(tracked).filter(function (v, i, a) { return a.indexOf(v) === i; }).slice(0, 50);
    var top3 = post("/scholarship-matcher/api/match", { profile: p, filters: {}, sort: "best", page: 1, per_page: 6 });
    var soon = post("/scholarship-matcher/api/match", { profile: p, filters: { deadline: "90" }, sort: "deadline", page: 1, per_page: 20 });
    var mine = want.length ? post("/scholarship-matcher/api/match", { profile: p, ids: want }) : Promise.resolve({ results: [] });
    Promise.all([top3, soon, mine]).then(function (all) {
      var j = all[0], by = {}; all[2].results.forEach(function (r) { by[r.id] = r; }); j.results.forEach(function (r) { by[r.id] = by[r.id] || r; });
      var upcoming = all[1].results.filter(function (r) { return r.days_left != null && r.days_left <= 60; }), x = j.summary, cards = clear($("[data-cards]"));
      [["Total scholarships checked", x.total - x.not_eligible], ["Eligible", x.eligible], ["Likely matches", x.likely_match], ["Saved", saved.length], ["Deadlines in 60 days", upcoming.length]].forEach(function (t) { cards.appendChild(h("div", { "class": "mx-stat" }, h("b", { text: String(t[1]) }), t[0])); });
      var rec = clear($("[data-recommended]")); if (!j.results.length) rec.appendChild(h("p", { "class": "mx-muted", text: "No matches yet. Try updating your profile." })); j.results.slice(0, 3).forEach(function (r) { rec.appendChild(card(r)); });
      var dd = clear($("[data-deadlines]")); upcoming.slice(0, 6).forEach(function (r) { dd.appendChild(h("p", {}, h("a", { href: "/scholarship-matcher/scholarship/" + r.id, text: r.title }), " · " + r.deadline_human + " · " + r.days_left + " days")); }); if (!upcoming.length) dd.appendChild(h("p", { "class": "mx-muted", text: "No deadlines in the next 60 days among your matches." }));
      var sv = clear($("[data-saved]")); if (!saved.length) sv.appendChild(h("p", { "class": "mx-muted", text: "Nothing saved yet. Use Save on any scholarship." }));
      saved.forEach(function (id) { var r = by[id]; if (!r) return; sv.appendChild(h("p", {}, h("a", { href: "/scholarship-matcher/scholarship/" + id, text: r.title }), " ", statusSelect(id))); });
      board(by); refreshSaved();
    }).catch(function (e) { $("[data-recommended]").textContent = e.message; });
    function statusSelect(id) {
      var s = h("select", { "aria-label": "Application status", "class": "input mx-inline-select", onchange: function () { if (s.value === "") delete apps[id]; else apps[id] = s.value; set(KEYS.apps, apps); location.reload(); } }, h("option", { value: "", text: "Not tracked" }));
      STATUS.forEach(function (x) { var o = h("option", { value: x, text: x }); if (apps[id] === x) o.selected = true; s.appendChild(o); }); return s;
    }
    function board(by) {
      var b = clear($("[data-board]")); STATUS.forEach(function (st) {
        var col = h("div", { "class": "mx-col" }, h("h3", { text: st })), n = 0;
        Object.keys(apps).forEach(function (id) { if (apps[id] === st && by[id]) { n++; col.appendChild(h("div", { "class": "mx-item" }, h("a", { href: "/scholarship-matcher/scholarship/" + id, text: by[id].title }))); } });
        if (!n) col.appendChild(h("p", { "class": "mx-muted", text: "None" })); b.appendChild(col);
      });
    }
    fetch("/scholarship-matcher/api/stats").then(function (r) { return r.json(); }).then(function (s) { var c = clear($("[data-charts]")); c.appendChild(bars("Open scholarships by country", s.countries)); c.appendChild(bars("By degree level", s.levels)); c.appendChild(bars("By funding type", s.funding)); }).catch(function () {});
    var chats = clear($("[data-chats]")), all = get(KEYS.chats, []).slice().sort(function (a, b) { return b.updatedAt - a.updatedAt; }).slice(0, 3);
    if (!all.length) chats.appendChild(h("p", { "class": "mx-muted", text: "No conversations yet. Start a new chat with Scholar AI." })); all.forEach(function (c) { chats.appendChild(h("p", { text: c.title })); });
  }

  ({ profile: initProfile, results: initResults, detail: initDetail, compare: initCompare, dashboard: initDashboard }[PAGE] || function () {})();
})();
