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
  /* The next few deadlines and your own reminders, so one screen answers "what now?". */
  function dates() {
    var box = document.querySelector("[data-dates-list]");
    SM.get("reminders?status=pending").then(function (r) {
      var d = r.deadlines, rows = d.overdue.concat(d.soon, d.upcoming).map(function (x) {
        return { at: x.deadline_date, title: x.title, id: x.opportunity_id, label: x.days_left < 0 ? "Overdue" : x.days_left === 0 ? "Today" : SM.left(x.days_left), tone: x.days_left < 0 ? "red" : x.days_left <= 30 ? "amber" : "" };
      }).concat((r.reminders || []).map(function (x) { return { at: x.remind_at, title: x.title, id: x.opportunity_id, label: "Reminder", tone: "green" }; }));
      rows.sort(function (a, b) { return String(a.at).localeCompare(String(b.at)); });
      SM.render(box, rows.length ? '<ul class="sm-list">' + rows.slice(0, 4).map(function (x) {
        var t = x.id ? '<a href="' + B + "/opportunities/" + x.id + '">' + SM.esc(x.title) + "</a>" : SM.esc(x.title);
        return '<li class="sm-row"><div><b>' + t + "</b><small>" + SM.date(x.at) + "</small></div>" + SM.badge(x.label, x.tone) + "</li>";
      }).join("") + "</ul>" : '<p class="sm-muted">No dates yet. Add a deadline to a scholarship in My list.</p>');
    }).catch(function (e) { SM.render(box, SM.errorBox(e.message)); });
  }
  dates();
  SM.reload = load; oppSel.addEventListener("change", load); stSel.addEventListener("change", draw);
  root.addEventListener("change", function (e) {
    var li = e.target.closest("[data-tid]"); if (!li) return;
    SM.post("tasks/" + li.getAttribute("data-tid") + "/done", { done: e.target.checked }).then(load).catch(function (err) { SM.fail(err); load(); });
  });
  load();
})();
