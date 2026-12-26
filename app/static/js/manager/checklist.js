/* Smart Checklist: every open and finished task across opportunities. Generated tasks follow your real records; you tick off the rest. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), oppSel = document.querySelector("[data-opp]"), stSel = document.querySelector("[data-state]"), B = "/scholar-manager";
  var tasks = [], opps = [];
  function draw() {
    var st = stSel.value, rows = tasks.filter(function (t) { return !st || t.status === st; });
    if (!rows.length) return SM.render(root, SM.empty("list", opps.length ? "No tasks here" : "No checklist yet", opps.length ? "Nothing matches this filter." : "Add an opportunity and its requirements: Scholar Manager builds the checklist from them.", opps.length ? "" : '<a class="btn btn-primary" href="' + B + '/opportunities?new=1">Add opportunity</a>'));
    var by = {}; rows.forEach(function (t) { (by[t.opportunity_id] = by[t.opportunity_id] || []).push(t); });
    SM.render(root, Object.keys(by).map(function (id) {
      var g = by[id], done = g.filter(function (t) { return t.status === "done"; }).length;
      return '<section class="sm-card"><div class="sm-card-head"><h3><a href="' + B + "/opportunities/" + id + '#checklist">' + SM.esc(g[0].opportunity_title) + "</a></h3><span class=\"sm-muted\">" + done + " of " + g.length + "</span></div>" + SM.bar(done, g.length) +
        '<ul class="sm-list">' + g.map(function (t) {
          var auto = t.auto && !t.manual;
          return '<li class="sm-task" data-tid="' + t.id + '"><label class="sm-check"><input type="checkbox" ' + (auto ? 'title="This step ticks by itself when you add the matching document or requirement, or mark it submitted." ' : "") + (t.status === "done" ? "checked" : "") + (auto ? " disabled" : "") + '> <span class="' + (t.status === "done" ? "sm-done" : "") + '">' + SM.esc(t.title) + "</span></label><small>" + (auto ? "Ticks by itself when you add the document or requirement" : "") + (t.due_date ? (auto ? " · " : "") + "Due " + SM.date(t.due_date) : "") + (t.overdue ? " · Overdue" : "") + "</small></li>";
        }).join("") + "</ul></section>";
    }).join(""));
  }
  function load() {
    SM.get("tasks" + (oppSel.value ? "?opportunity_id=" + oppSel.value : "")).then(function (r) {
      tasks = r.tasks; if (oppSel.options.length === 1) { opps = r.opportunities; r.opportunities.forEach(function (o) { oppSel.add(new Option(o.title, o.id)); }); } draw();
    }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); });
  }
  SM.reload = load; oppSel.addEventListener("change", load); stSel.addEventListener("change", draw);
  root.addEventListener("change", function (e) {
    var li = e.target.closest("[data-tid]"); if (!li) return;
    SM.post("tasks/" + li.getAttribute("data-tid") + "/done", { done: e.target.checked }).then(load).catch(function (err) { SM.fail(err); load(); });
  });
  load();
})();
