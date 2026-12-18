/* Reminders: your own, separate from the site's Deadline Tracker. Deadline alerts come from your opportunities. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), stSel = document.querySelector("[data-state]"), B = "/scholar-manager", kinds = JSON.parse(document.getElementById("sm-kinds").textContent), opps = [];
  function load() {
    SM.get("reminders?status=" + encodeURIComponent(stSel.value)).then(function (r) {
      opps = r.opportunities;
      var alerts = r.alerts.length ? '<section class="sm-card"><div class="sm-card-head"><h2>' + SM.icon("alert") + ' Needs attention</h2></div><ul class="sm-list">' + r.alerts.map(function (a) { return '<li class="sm-row"><div>' + SM.badge(a.severity === "high" ? "Urgent" : "Heads up", a.severity === "high" ? "red" : "amber") + " " + SM.esc(a.text) + '</div><a class="btn btn-ghost btn-sm" href="' + B + "/opportunities/" + a.opportunity_id + '">Open</a></li>'; }).join("") + "</ul></section>" : "";
      var list = r.reminders.length ? '<ul class="sm-list">' + r.reminders.map(function (x) {
        return '<li class="sm-card sm-row" data-id="' + x.id + '"><div><b>' + SM.esc(x.title) + "</b><small>" + SM.esc(x.kind_label) + " · " + SM.date(x.remind_at) + (x.opportunity_title ? " · " + SM.esc(x.opportunity_title) : "") + (x.overdue ? " · Overdue" : "") + "</small>" + (x.notes ? '<small>' + SM.esc(x.notes) + "</small>" : "") + "</div>" +
          '<div class="sm-actions">' + (x.status === "pending" ? '<button class="btn btn-ghost btn-sm" type="button" data-done>Mark done</button>' : SM.badge("Done", "green")) + '<button class="sm-iconbtn danger" type="button" data-del aria-label="Delete reminder">' + SM.icon("trash") + "</button></div></li>";
      }).join("") + "</ul>" : SM.empty("bell", "No reminders", "Add a reminder for a deadline, a missing document or a follow-up. Deadline alerts also appear above automatically.", '<button class="btn btn-primary" type="button" data-add>Add reminder</button>');
      SM.render(root, alerts + list + (r.email_available ? "" : '<p class="sm-hint">Email reminders are not switched on for this site. Reminders show here when you open Scholar Manager.</p>'));
    }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); });
  }
  SM.reload = load; stSel.addEventListener("change", load);
  document.addEventListener("click", function (e) {
    if (e.target.closest("[data-add]")) return SM.dialog('<h2 id="sm-dialog-title">Add a reminder</h2><form class="sm-form" novalidate><label for="m-title">Title</label><input id="m-title" name="title" maxlength="160" required><label for="m-kind">Type</label><select id="m-kind" name="kind">' + SM.opts(kinds, "custom") + '</select><label for="m-opp">Opportunity <span class="sm-opt">(optional)</span></label><select id="m-opp" name="opportunity_id"><option value="">None</option>' + opps.map(function (o) { return '<option value="' + o.id + '">' + SM.esc(o.title) + "</option>"; }).join("") + '</select><label for="m-at">Remind me on</label><input id="m-at" name="remind_at" type="date" required><label for="m-pri">Priority</label><select id="m-pri" name="priority"><option value="low">Low</option><option value="normal" selected>Normal</option><option value="high">High</option></select><label for="m-n">Notes <span class="sm-opt">(optional)</span></label><textarea id="m-n" name="notes" maxlength="1000"></textarea><div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">Add reminder</button></div></form>', function (b) {
      SM.submit(b.querySelector("form"), function (f) { return SM.post("reminders", { title: f.title, kind: f.kind, remind_at: f.remind_at, priority: f.priority, notes: f.notes, opportunity_id: f.opportunity_id ? +f.opportunity_id : null }); }, function () { SM.closeDialog(); SM.toast("Reminder added.", "success"); load(); });
    });
    var li = e.target.closest("[data-id]"); if (!li) return; var id = li.getAttribute("data-id");
    if (e.target.closest("[data-done]")) SM.patch("reminders/" + id, { status: "done" }).then(function () { SM.toast("Marked done.", "success"); load(); }).catch(SM.fail);
    if (e.target.closest("[data-del]")) SM.confirm({ title: "Delete this reminder?", ok: "Delete", danger: true }).then(function (y) { if (y) SM.del("reminders/" + id).then(load).catch(SM.fail); });
  });
  load();
})();
