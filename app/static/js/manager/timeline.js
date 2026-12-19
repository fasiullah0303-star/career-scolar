/* Application Timeline: what changed and when, from the activity records. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), sel = document.querySelector("[data-opp]"), loaded = false;
  /* Upcoming steps: open tasks with a due date and pending reminders, from the records already stored. Nothing is guessed. */
  function upcoming() {
    var q = sel.value ? "&opportunity_id=" + sel.value : "";
    return Promise.all([SM.get("tasks?status=open" + q), SM.get("reminders?status=pending" + q)]).then(function (a) {
      var items = [];
      a[0].tasks.forEach(function (t) { if (t.due_date) items.push({ when: t.due_date, label: t.title, opp: t.opportunity_title, oid: t.opportunity_id, kind: "Task", overdue: t.overdue }); });
      a[1].reminders.forEach(function (m) { items.push({ when: String(m.remind_at || "").slice(0, 10), label: m.title || m.message || "Reminder", opp: m.opportunity_title, oid: m.opportunity_id, kind: "Reminder" }); });
      items = items.filter(function (i) { return i.when; }).sort(function (x, y) { return x.when < y.when ? -1 : x.when > y.when ? 1 : 0; }).slice(0, 12);
      if (!items.length) return "";
      return '<section class="sm-card" data-upcoming><div class="sm-card-head"><h3>Upcoming steps</h3></div><ol class="sm-timeline">' + items.map(function (i) {
        return "<li><b>" + SM.esc(i.label) + "</b> " + (i.oid && !sel.value ? '<a href="/scholar-manager/opportunities/' + i.oid + '#checklist">' + SM.esc(i.opp || "") + "</a>" : "") + '<span class="sm-muted"> ' + i.kind + (i.overdue ? " · Overdue" : "") + "</span><time>" + SM.date(i.when) + "</time></li>";
      }).join("") + "</ol></section>";
    }).catch(function () { return ""; });
  }
  function load() {
    upcoming().then(function (up) { return SM.get("activity" + (sel.value ? "?opportunity_id=" + sel.value : "")).then(function (r) { return [r, up]; }); }).then(function (pair) {
      var r = pair[0], up = pair[1];
      if (!loaded) { loaded = true; r.opportunities.forEach(function (o) { sel.add(new Option(o.title, o.id)); }); }
      SM.render(root, up + (r.events.length ? '<section class="sm-card"><ol class="sm-timeline">' + r.events.map(function (e) {
        return "<li><b>" + SM.esc(e.label) + "</b> " + (e.opportunity_id && !sel.value ? '<a href="/scholar-manager/opportunities/' + e.opportunity_id + '#timeline">' + SM.esc(e.opportunity_title || "") + "</a>" : "") + "<span class=\"sm-muted\"> " + SM.esc(e.summary) + "</span><time>" + SM.dateTime(e.created_at) + "</time></li>";
      }).join("") + "</ol></section>" : SM.empty("clock", "No activity yet", "Adding opportunities, changing statuses, completing tasks and uploading documents are recorded here.")));
    }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); });
  }
  SM.reload = load; sel.addEventListener("change", load); load();
})();
