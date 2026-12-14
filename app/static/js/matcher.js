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
    var s = mk("svg", { "class": "mx-ring", viewBox: "0 0 64 64", role: "img", "aria-label": "Preference match " + score + " percent" });
    s.appendChild(mk("circle", { "class": "mx-ring-bg", cx: 32, cy: 32, r: 26 }));
    var fg = mk("circle", { "class": "mx-ring-fg", cx: 32, cy: 32, r: 26 }); s.appendChild(fg);
    var t = mk("text", { x: 32, y: 37, "text-anchor": "middle", "class": "mx-ring-num" }); t.textContent = score + "%"; s.appendChild(t);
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
        h("div", { "class": "mx-btns" },
          h("a", { "class": "btn btn-primary btn-sm", href: "/scholarship-matcher/scholarship/" + r.id }, "View details"),
          h("button", { "class": "btn btn-ghost btn-sm mx-save", type: "button", "data-save-id": r.id, "aria-pressed": "false" }, h("span", { "data-save-text": "", "data-off": "Save" }, "Save")),
          h("label", { "class": "mx-check-inline" }, h("input", { type: "checkbox", checked: inCmp ? "" : false, onchange: function (e) { toggleCompare(r.id, e.target); } }), "Compare"),
          h("a", { "class": "btn btn-ghost btn-sm", href: "/scholarship-matcher/assistant?s=" + r.id }, "Ask Scholar AI"),
          r.official_url ? h("a", { "class": "btn btn-ghost btn-sm", href: r.official_url, target: "_blank", rel: "noopener" }, "Official page") : null)),
      h("div", { "class": "mx-scorecol" }, ring(r.score), h("p", { "class": "mx-scorecap", text: "Preference match" })));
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
  var FIELD_LABELS = { nationality: "Nationality", residence: "Residence", completed: "Highest qualification", desired_degree: "Degree wanted", grading_scale: "Grading system", grade: "Result", subjects: "Subjects", countries: "Preferred countries", funding: "Funding wishes", ielts_status: "IELTS", toefl_status: "TOEFL" };
  function readForm(form) {
    var p = {}, fd = new FormData(form);
    ["nationality", "residence", "age_range", "language", "completed", "current_status", "desired_degree", "institution", "grading_scale", "achievements", "ielts_status", "toefl_status", "other_language"].forEach(function (k) { p[k] = (fd.get(k) || "").toString().trim(); });
    ["graduation_year", "grade", "ielts_score", "toefl_score"].forEach(function (k) { var v = (fd.get(k) || "").toString().trim(); p[k] = v === "" ? null : Number(v); });
    ["research_experience", "work_experience", "english_medium"].forEach(function (k) { p[k] = !!fd.get(k); });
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
    function setErr(name, msg) { var e = document.getElementById("e-" + name), f = form.elements[name]; if (e) e.textContent = msg || ""; if (f && f.setAttribute) { if (msg) f.setAttribute("aria-invalid", "true"); else f.removeAttribute("aria-invalid"); } }
    function validate(i) {
      var p = readForm(form), ok = true; err.textContent = "";
      ["nationality", "completed", "desired_degree", "grade", "ielts_score", "toefl_score"].forEach(function (k) { setErr(k, ""); });
      if (i === 0 && !p.nationality) { setErr("nationality", "Choose your nationality."); ok = false; }
      if (i === 1) { if (!p.completed) { setErr("completed", "Choose the highest qualification you have completed."); ok = false; } if (!p.desired_degree) { setErr("desired_degree", "Choose the degree you want to study."); ok = false; } }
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
      prev.hidden = i === 0; next.hidden = i === total - 1; submit.hidden = i !== total - 1; if (i === total - 1) review();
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

  /* ---------- results */
  function initResults() {
    var list = $("[data-list]"), data = [], p = profile();
    function filters() { var f = {}; $$("[data-f]").forEach(function (el) { f[el.getAttribute("data-f")] = el.value; }); return f; }
    function render() {
      var f = filters(), s = $("[data-sort]").value; $("[data-score-out]").textContent = f.score || 0;
      var rows = data.filter(function (r) {
        if (f.country && r.country_code !== f.country) return false;
        if (f.degree && !f.degree.split(",").some(function (c) { return r.level_codes.indexOf(c) !== -1; })) return false;
        if (f.subject && r.subject.toLowerCase().indexOf(f.subject.toLowerCase()) === -1) return false;
        if (f.funding && r.funding_codes.indexOf(f.funding) === -1) return false;
        if (f.deadline === "none" && r.deadline) return false;
        if ((f.deadline === "30" || f.deadline === "90") && (r.days_left == null || r.days_left > Number(f.deadline))) return false;
        if (f.category === "" && r.category === "not_eligible") return false;
        if (f.category && f.category !== "all" && r.category !== f.category) return false;
        return r.score >= Number(f.score || 0);
      });
      rows.sort(function (a, b) {
        if (s === "deadline") return (a.deadline || "9999").localeCompare(b.deadline || "9999");
        if (s === "verified") return (b.verified || "").localeCompare(a.verified || "");
        if (s === "funded") return (b.funding_codes.indexOf("fully_funded") !== -1) - (a.funding_codes.indexOf("fully_funded") !== -1) || b.score - a.score;
        return b.score - a.score;
      });
      list.setAttribute("aria-busy", "false"); clear(list);
      $("[data-count]").textContent = rows.length + " result" + (rows.length === 1 ? "" : "s");
      if (!rows.length) { list.appendChild(h("div", { "class": "mx-empty" }, h("h2", { text: "No Matching Scholarships Found" }), h("p", { text: "Try adjusting your preferences or updating your academic profile." }),
        h("a", { "class": "btn btn-primary", href: "/scholarship-matcher/profile" }, "Edit profile"), " ", h("a", { "class": "btn btn-ghost", href: "/scholarships" }, "Explore All Scholarships"))); return; }
      rows.slice(0, 60).forEach(function (r) { list.appendChild(card(r)); });
      if (rows.length > 60) list.appendChild(h("p", { "class": "mx-muted", text: "Showing the first 60. Use the filters to narrow the list." }));
      refreshSaved(); updateCompareBar();
    }
    function load() {
      if (!p) { noProfile(list); return; }
      clear(list).appendChild(h("div", { "class": "mx-skel" })); list.setAttribute("aria-busy", "true");
      post("/scholarship-matcher/api/match", { profile: p }).then(function (j) {
        data = j.results; $("[data-disclaimer]").textContent = j.disclaimer;
        var seen = {}; data.forEach(function (r) { if (r.country_code && !seen[r.country_code]) seen[r.country_code] = r.country; });
        var sel = $("[data-f='country']"); clear(sel).appendChild(h("option", { value: "", text: "All countries" }));
        Object.keys(seen).sort(function (a, b) { return seen[a].localeCompare(seen[b]); }).forEach(function (c) { sel.appendChild(h("option", { value: c, text: seen[c] })); });
        var sm = $("[data-summary]"); sm.hidden = false; clear(sm);
        [["Strong matches", j.summary.strong], ["Possible matches", j.summary.possible], ["Needs verification", j.summary.needs_verification], ["Saved scholarships", get(KEYS.saved, []).length]].forEach(function (x) { sm.appendChild(h("div", { "class": "mx-stat" }, h("b", { text: String(x[1]) }), x[0])); });
        render();
      }).catch(function (e) {
        clear(list).appendChild(h("div", { "class": "mx-empty", role: "alert" }, h("h2", { text: "We could not load your matches" }), h("p", { text: e.message }), h("button", { "class": "btn btn-primary", type: "button", onclick: load }, "Try again")));
      });
    }
    $$("[data-f], [data-sort]").forEach(function (el) { el.addEventListener(el.type === "search" ? "input" : "change", render); if (el.type === "range") el.addEventListener("input", render); });
    $("[data-reset]").addEventListener("click", function () { $$("[data-f]").forEach(function (el) { el.value = el.type === "range" ? 0 : ""; }); render(); });
    $("[data-refresh]").addEventListener("click", load);
    var ft = $("[data-filter-toggle]"), fb = $("[data-filter-body]");
    function fsync() { var small = window.matchMedia("(max-width: 640px)").matches; fb.hidden = small && ft.getAttribute("aria-expanded") !== "true"; }
    ft.addEventListener("click", function () { ft.setAttribute("aria-expanded", String(ft.getAttribute("aria-expanded") !== "true")); fsync(); }); window.addEventListener("resize", fsync); fsync();
    $("[data-compare-clear]").addEventListener("click", function () { cmpSave([]); updateCompareBar(); render(); });
    load();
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
      var why = h("ul", {}); r.reasons.forEach(function (x) { why.appendChild(h("li", { text: x.text })); });
      if (r.reasons.length) { box.appendChild(h("h3", { text: "Preference match" })); box.appendChild(why); }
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
      if (p) rows.push(["Eligibility", function (r) { return r.category_label + " (" + r.status_label + ")"; }], ["Preference match", function (r) { return r.score + "%"; }]);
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
    post("/scholarship-matcher/api/match", { profile: p }).then(function (j) {
      var by = {}; j.results.forEach(function (r) { by[r.id] = r; });
      var cards = clear($("[data-cards]")); var upcoming = j.results.filter(function (r) { return r.days_left != null && r.category !== "not_eligible" && r.days_left <= 60; });
      [["Total matched", j.results.filter(function (r) { return r.category !== "not_eligible"; }).length], ["Strong matches", j.summary.strong], ["Possible matches", j.summary.possible], ["Saved", saved.length], ["Deadlines in 60 days", upcoming.length]].forEach(function (x) { cards.appendChild(h("div", { "class": "mx-stat" }, h("b", { text: String(x[1]) }), x[0])); });
      var rec = clear($("[data-recommended]")); var top = j.results.filter(function (r) { return r.category !== "not_eligible"; }).slice(0, 3); if (!top.length) rec.appendChild(h("p", { "class": "mx-muted", text: "No matches yet. Try updating your profile." })); top.forEach(function (r) { rec.appendChild(card(r)); });
      var dd = clear($("[data-deadlines]")); upcoming.sort(function (a, b) { return a.days_left - b.days_left; }).slice(0, 6).forEach(function (r) { dd.appendChild(h("p", {}, h("a", { href: "/scholarship-matcher/scholarship/" + r.id, text: r.title }), " · " + r.deadline_human + " · " + r.days_left + " days")); }); if (!upcoming.length) dd.appendChild(h("p", { "class": "mx-muted", text: "No deadlines in the next 60 days among your matches." }));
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
