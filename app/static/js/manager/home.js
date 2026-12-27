/* Screen 1 (overview: how many of each, and how far each one is) and the "Track" / "Extra info" menu links, which open the nearest deadline. */
(function () {
  "use strict";
  var B = "/scholar-manager";
  var box = document.querySelector("[data-sm-home]"), pick = document.querySelector("[data-sm-pick]");
  function nearest(list) {
    var open = list.filter(function (o) { return o.days_left != null && o.days_left >= 0; }).sort(function (a, b) { return a.days_left - b.days_left; });
    return open[0] || list[0];
  }
  if (pick) {
    SM.get("opportunities?sort=deadline").then(function (d) {
      var o = nearest(d.opportunities);
      if (o) { window.location.replace(B + "/opportunities/" + o.id + "#" + pick.getAttribute("data-sm-pick")); return; }
      SM.render(pick, SM.empty("briefcase", "Nothing added yet", "Add a scholarship, job or internship first.", '<a class="btn btn-primary sm-big" href="' + B + '">Go to Overview</a>'));
    }).catch(function (e) { SM.render(pick, SM.errorBox(e.message)); });
    return;
  }
  if (!box) return;

  var GROUPS = [["scholarship", "Scholarships", "cap"], ["job", "Jobs", "briefcase"], ["internship", "Internships", "users"]];
  var counts = document.querySelector("[data-counts]"), all = [], only = "";
  function group(o) { return o.category === "scholarship" ? "scholarship" : o.category === "research_internship" ? "internship" : "job"; }
  function card(o) {
    var p = SM.percent(o.eligibility.verified, o.eligibility.total, o.documents.ready, o.documents.required, o.status);
    var tone = o.days_left == null ? "" : o.days_left <= 14 ? "red" : o.days_left <= 60 ? "amber" : "green";
    var meta = [o.organization, o.country].filter(Boolean).map(SM.esc).join(" \u00b7 ");
    return '<article class="sm-card sm-s3-item ' + group(o) + '"><h3>' + SM.esc(o.title) + "</h3>" + (meta ? '<p class="sm-muted">' + meta + "</p>" : "") +
      '<p class="sm-s3-date">' + SM.icon("calendar") + " " + (o.deadline_human ? SM.esc(o.deadline_human) + ' <em class="sm-od-count ' + tone + '">' + SM.esc(SM.left(o.days_left)) + "</em>" : "No deadline set") + "</p>" +
      '<div class="sm-s3-bar">' + SM.bar(p.done, p.total, p.pct === 100 ? "green" : "") + "<b>" + p.pct + "%</b></div>" +
      '<ul class="sm-s3-facts"><li>Rules you meet: <b>' + o.eligibility.verified + " of " + o.eligibility.total + "</b></li><li>Documents ready: <b>" + o.documents.ready + " of " + o.documents.required + "</b></li><li>" +
      (SM.applied(o.status) ? "<b>You applied</b>" : "Not applied yet") + "</li></ul>" +
      '<div class="sm-s3-btns"><a class="btn btn-primary sm-big" href="' + B + "/opportunities/" + o.id + '#steps">' + SM.icon("check") + " Track</a>" +
      '<a class="btn btn-ghost sm-big" href="' + B + "/opportunities/" + o.id + '#info">' + SM.icon("info") + " Extra info</a></div></article>";
  }
  function draw() {
    SM.render(counts, GROUPS.map(function (g) {
      var n = all.filter(function (o) { return group(o) === g[0]; }).length;
      return '<button type="button" class="sm-s3-count ' + g[0] + '" data-only="' + g[0] + '" aria-pressed="' + (only === g[0]) + '">' + SM.icon(g[2]) + "<b>" + n + "</b><span>" + g[1] + "</span></button>";
    }).join(""));
    var rows = all.filter(function (o) { return !only || group(o) === only; });
    SM.render(box, rows.length ? '<div class="sm-s3-list">' + rows.map(card).join("") + "</div>" :
      SM.empty("briefcase", all.length ? "None of this kind yet" : "Add your first one", "Press \u201cAdd from Scholar Career\u201d and type the name. Its rules and documents come in by themselves."));
  }
  function load() {
    SM.get("opportunities?sort=deadline").then(function (d) { window.SM_STATUSES = d.statuses; window.SM_CATEGORIES = d.categories; all = d.opportunities; draw(); })
      .catch(function (e) { SM.render(box, SM.errorBox(e.message)); });
  }
  SM.reload = load;
  var countries = document.querySelector("template[data-sm-countries]");
  function savedIds() { try { var v = JSON.parse(localStorage.getItem("cs_saved")); return Array.isArray(v) ? v.filter(function (x) { return typeof x === "number"; }) : []; } catch (e) { return []; } }
  var savedBtn = document.querySelector("[data-home-saved]");
  if (savedIds().length) { savedBtn.hidden = false; savedBtn.querySelector("[data-saved-n]").textContent = String(savedIds().length); }
  document.addEventListener("click", function (e) {
    var only1 = e.target.closest("[data-only]");
    if (only1) { only = only === only1.getAttribute("data-only") ? "" : only1.getAttribute("data-only"); return draw(); }
    if (e.target.closest("[data-import]")) return SM.importDialog();
    if (e.target.closest("[data-add]")) return SM.oppDialog(null, function (r) { window.location = B + "/opportunities/" + r.id + "#steps"; }, countries.innerHTML);
    if (e.target.closest("[data-home-saved]")) {
      savedBtn.disabled = true;
      var made = 0, failed = 0;
      savedIds().reduce(function (chain, id) { return chain.then(function () { return SM.post("opportunities/import", { listing_id: id }).then(function (r) { if (r.created) made++; }, function () { failed++; }); }); }, Promise.resolve())
        .then(function () { savedBtn.disabled = false; SM.toast("Added " + made + (failed ? ", " + failed + " could not be added (closed or removed)" : "") + "."); load(); });
    }
  });
  load();
})();
