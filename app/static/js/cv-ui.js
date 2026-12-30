/* CV builder page: the three tabs, sections that open and close, and "go to section". It moves and shows what is
   already on the page; the CV itself belongs to cv.js and the score to cv-ats.js. */
(function () {
  "use strict";

  var page = document.querySelector("[data-cvx]");
  if (!page) return;
  var $ = function (s, r) { return (r || page).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || page).querySelectorAll(s)); };
  var tabs = $$("[data-tab]"), panels = $$("[data-panel]"), slot = $("[data-tpl-slot]");
  var dialog = document.querySelector("[data-theme-dialog]"), grid = dialog && dialog.querySelector("[data-theme-browser]");
  var HASH = { build: "", ats: "#ats-checker", templates: "#templates" }, UPLOAD = "#ats-upload-cv";

  /* ---- the ATS tab holds two separate checks: the website CV and an uploaded one */
  var systems = $$("[data-sys]"), system = "builder";
  function pick(kind, focus) {
    system = kind;
    systems.forEach(function (t) {
      var on = t.getAttribute("data-sys") === kind;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      if (on && focus) t.focus();
    });
    $$("[data-ats]").forEach(function (p) { p.hidden = p.getAttribute("data-ats") !== kind; });
  }

  function show(name, focusTab) {
    tabs.forEach(function (t) {
      var on = t.getAttribute("data-tab") === name;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      if (on && focusTab) t.focus();
    });
    // A hidden panel is moved off screen, not removed, so the preview keeps its real size for the page count.
    panels.forEach(function (p) { p.toggleAttribute("data-off", p.getAttribute("data-panel") !== name); });
    // One gallery: it sits in the Templates tab while that is open, and in the dialog otherwise.
    if (grid) {
      if (name === "templates") { slot.appendChild(grid); document.dispatchEvent(new CustomEvent("cv:templates")); }
      else if (grid.parentNode !== dialog) dialog.appendChild(grid);
    }
    if (window.history && history.replaceState) history.replaceState(null, "", location.pathname + location.search + (name === "ats" && system === "upload" ? UPLOAD : HASH[name]));
    window.dispatchEvent(new Event("resize"));
  }
  function wire(list, attr, open) {
    list.forEach(function (t, i) {
      t.addEventListener("click", function () { open(t.getAttribute(attr)); });
      t.addEventListener("keydown", function (e) {
        var to = e.key === "ArrowRight" ? i + 1 : e.key === "ArrowLeft" ? i - 1 : e.key === "Home" ? 0 : e.key === "End" ? list.length - 1 : null;
        if (to === null) return;
        e.preventDefault();
        open(list[(to + list.length) % list.length].getAttribute(attr), true);
      });
    });
  }
  wire(tabs, "data-tab", show);
  wire(systems, "data-sys", function (kind, focus) { pick(kind, focus); show("ats"); });
  $$("[data-goto-tab]").forEach(function (b) {
    b.addEventListener("click", function () { show(b.getAttribute("data-goto-tab")); $(".cvx-tabs").scrollIntoView({ block: "start" }); });
  });

  /* ---- six steps: the cards give the overview, one step is filled in at a time beside the preview */
  var sections = $$("[data-sec]"), shell = $("[data-cv]"), rows = $$("[data-row]"), steps = $$("[data-step]");
  var ORDER = sections.map(function (s) { return s.getAttribute("data-sec"); }), current = "";
  var TARGET = { name: "#cv-name", title: "#cv-title", email: "#cv-email", phone: "#cv-phone", city: "#cv-city", link: "#cv-link", summary: "#cv-summary",
    education: "[data-list=education] input", experience: "[data-list=experience] textarea", projects: "[data-list=projects] input",
    skills: "#cv-skills", certs: "#cv-certs", langs: "#cv-langs", pubs: "#cv-pubs", awards: "#cv-awards", refs: "#cv-refs" };
  function view(name) {                                   // phones show the form or the preview, not both
    shell.classList.toggle("show-preview", name === "preview");
    $$("[data-view]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-view") === name)); });
    window.dispatchEvent(new Event("resize"));
  }
  $$("[data-view]").forEach(function (b) { b.addEventListener("click", function () { view(b.getAttribute("data-view")); }); });
  function edit(sec, field) {
    current = sec;
    view("form");
    page.classList.add("cvx-editing");
    shell.classList.add("is-editing");
    sections.forEach(function (fs) {
      var on = fs.getAttribute("data-sec") === sec;
      fs.classList.toggle("is-current", on);
      $("[data-of]", fs).textContent = on ? "Step " + (ORDER.indexOf(sec) + 1) + " of " + ORDER.length : "";
    });
    $("[data-next-text]").textContent = ORDER.indexOf(sec) === ORDER.length - 1 ? "Finish" : "Continue";
    states();
    var target = field || $('[data-sec="' + sec + '"] .input');
    if (target) target.focus({ preventScroll: true });
    window.dispatchEvent(new Event("resize"));
  }
  function list() {
    current = "";
    page.classList.remove("cvx-editing");
    shell.classList.remove("is-editing");
    states();
    window.dispatchEvent(new Event("resize"));
  }
  function intoView(el) { el.scrollIntoView({ block: "start" }); }
  rows.concat(steps).forEach(function (row) {
    row.addEventListener("click", function () { edit(row.getAttribute("data-open") || row.getAttribute("data-step")); intoView($(".cvx-progress")); });
  });
  $("[data-start]").addEventListener("click", function () {
    var next = ORDER.filter(function (k) { return !DONE[k](); })[0] || ORDER[0];
    edit(next);
    intoView($(".cvx-progress"));
  });
  $("[data-sec-back]").addEventListener("click", list);
  $("[data-prev]").addEventListener("click", function () {
    var i = ORDER.indexOf(current);
    if (i > 0) edit(ORDER[i - 1]); else list();
    intoView($(".cvx-progress"));
  });
  $("[data-next]").addEventListener("click", function () {
    var i = ORDER.indexOf(current);
    if (i < ORDER.length - 1) { edit(ORDER[i + 1]); intoView($(".cvx-progress")); }
    else { list(); document.dispatchEvent(new CustomEvent("cv:finish")); }
  });

  function filled(sel) { return $$(sel).some(function (f) { return f.value.trim(); }); }
  var DONE = {
    personal: function () { return $("#cv-name").value.trim() && $("#cv-email").value.trim(); },
    education: function () { return filled("[data-list=education] .cv-entry input"); },
    experience: function () { return filled("[data-list=experience] .cv-entry input"); },
    projects: function () { return filled("[data-list=projects] .cv-entry input"); },
    skills: function () { return filled("#cv-skills"); },
    extra: function () { return filled("#cv-pubs, #cv-awards, #cv-refs"); }
  };
  var OPTIONAL = { experience: 1, projects: 1, extra: 1 };
  function started(key) { return filled('[data-sec="' + key + '"] .input'); }
  function states() {
    var n = 0;
    rows.forEach(function (row) {
      var key = row.getAttribute("data-row"), mark = $("[data-mark]", row), done = !!DONE[key]();
      var s = key === current ? "current" : done ? "done" : started(key) ? "todo" : OPTIONAL[key] ? "optional" : "new";
      if (done) n++;
      mark.textContent = { current: "Current", done: "Completed", todo: "In progress", optional: "Optional", "new": "Not started" }[s];
      mark.setAttribute("data-s", s);
      row.classList.toggle("is-current", key === current);
      row.setAttribute("aria-label", $(".sec-t", row).textContent + ": " + mark.textContent);
    });
    steps.forEach(function (b) {
      var key = b.getAttribute("data-step"), done = !!DONE[key](), i = ORDER.indexOf(key);
      b.classList.toggle("is-done", done);
      b.classList.toggle("is-current", key === current);
      if (key === current) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current");
      $("[data-step-n]", b).textContent = done ? "\u2713" : String(i + 1);          // as soon as the step is filled in, also while it is open
    });
    $("[data-count]").textContent = n + " of " + rows.length + " complete";
    $("[data-bar-fill]").style.width = Math.round(100 * n / rows.length) + "%";
    $("[data-bar]").setAttribute("aria-valuenow", String(n));
  }
  var form = $("[data-cv-form]");
  form.addEventListener("input", states);
  form.addEventListener("click", function (e) { if (e.target.closest("[data-remove], [data-add]")) setTimeout(states, 0); });
  form.addEventListener("keydown", function (e) { if (e.key === "Enter" && e.target.tagName === "INPUT") e.preventDefault(); });
  states();

  /* ---- a full-width look at the CV */
  var wide = $("[data-preview-wide]");
  wide.addEventListener("click", function () {
    var on = !shell.classList.contains("is-wide");
    view("form");
    shell.classList.toggle("is-wide", on);
    wide.setAttribute("aria-pressed", String(on));
    wide.querySelector("span").textContent = on ? "Close preview" : "Preview CV";
    window.dispatchEvent(new Event("resize"));
    $("#cv-preview").scrollIntoView({ block: "start" });
  });

  /* ---- go to the place a suggestion is about */
  document.addEventListener("cv:goto", function (e) {
    var to = e.detail.target;
    if (to === "ats") { pick(e.detail.kind); show("ats"); $(".cvx-tabs").scrollIntoView({ block: "start" }); return; }
    if (to === "theme") { show("templates"); $(".cvx-tabs").scrollIntoView({ block: "start" }); return; }
    if (to === "jd") {
      pick(e.detail.kind);
      show("ats");                                                 // the link is also shown beside the preview, on the Build CV tab
      var tool = $("[data-ats=" + e.detail.kind + "] [data-tool=jd]");
      tool.open = true;
      tool.scrollIntoView({ block: "center" });
      $("[data-ats-jd]", tool).focus({ preventScroll: true });
      return;
    }
    var field = TARGET[to] && $(TARGET[to]);
    if (!field) return;
    show("build");
    var fs = field.closest("[data-sec]");
    if (shell.classList.contains("is-wide")) wide.click();
    edit(fs.getAttribute("data-sec"), field);
    field.scrollIntoView({ block: "center" });
    field.focus({ preventScroll: true });
    fs.classList.remove("is-flash");
    void fs.offsetWidth;                                  // restart the highlight
    fs.classList.add("is-flash");
  });

  // A link such as /cv-builder#ats-checker followed while the page is already open.
  function follow() {
    if (location.hash === HASH.ats) { pick("builder"); show("ats"); }
    else if (location.hash === UPLOAD) { pick("upload"); show("ats"); }
    else if (location.hash === HASH.templates) show("templates");
  }
  window.addEventListener("hashchange", follow);
  follow();
})();
