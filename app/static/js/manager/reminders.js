/* Deadlines & reminders in one place. Deadlines come from your opportunities (overdue / due soon / upcoming); reminders are your own and can be edited.
   The site's public Deadline Tracker (calendar, on-device saves and email alerts for listings) is separate and linked below. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), stSel = document.querySelector("[data-state]"), B = "/scholar-manager", kinds = JSON.parse(document.getElementById("sm-kinds").textContent), opps = [], cur = null;

  function dlRow(x, tracked) {
    var sev = x.days_left < 0 ? "red" : x.days_left <= 7 ? "amber" : "";
    return '<li class="sm-row" data-oid="' + x.opportunity_id + '"><div><b><a href="' + B + "/opportunities/" + x.opportunity_id + '">' + SM.esc(x.title) + "</a></b><small>" + SM.esc(x.deadline_human) + " &middot; " + SM.esc(x.when) +
      " &middot; " + SM.esc(x.status_label) + "</small></div><div class=\"sm-actions\">" + SM.badge(x.days_left < 0 ? "Overdue" : x.days_left === 0 ? "Today" : SM.left(x.days_left), sev) +
      (tracked[x.opportunity_id] ? SM.badge("Reminder set", "green") : '<button class="btn btn-ghost btn-sm" type="button" data-remind="' + x.opportunity_id + '" data-date="' + x.deadline_date + '">Remind me</button>') + "</div></li>";
  }
  function group(title, icon, list, tracked, empty) {
    return '<section class="sm-card"><div class="sm-card-head"><h2>' + SM.icon(icon) + " " + title + " <small class=\"sm-muted\">(" + list.length + ")</small></h2></div>" +
      (list.length ? '<ul class="sm-list">' + list.map(function (x) { return dlRow(x, tracked); }).join("") + "</ul>" : '<p class="sm-muted">' + empty + "</p>") + "</section>";
  }
  function load() {
    SM.get("reminders?status=" + encodeURIComponent(stSel.value)).then(function (r) {
      opps = r.opportunities; cur = r;
      var tracked = {};
      (r.reminders || []).forEach(function (x) { if (x.status === "pending" && x.kind === "deadline" && x.opportunity_id) tracked[x.opportunity_id] = true; });
      var d = r.deadlines, none = !d.overdue.length && !d.soon.length && !d.upcoming.length;
      var deadlines = none ? '<section class="sm-card">' + SM.empty("calendar", "No deadlines to watch", "Deadlines of your active opportunities appear here, grouped by how close they are. Add a deadline to an opportunity to see it.", '<a class="btn btn-primary btn-sm" href="' + B + '/opportunities">My opportunities</a>') + "</section>" :
        group("Overdue", "alert", d.overdue, tracked, "Nothing is overdue.") + group("Due soon (next " + r.preferences.deadline_lead + " days)", "clock", d.soon, tracked, "Nothing is due soon.") + group("Upcoming (next 60 days)", "calendar", d.upcoming, tracked, "Nothing else in the next 60 days.");
      var list = r.reminders.length ? '<ul class="sm-list">' + r.reminders.map(function (x) {
        return '<li class="sm-card sm-row" data-id="' + x.id + '"><div><b>' + SM.esc(x.title) + "</b><small>" + SM.esc(x.kind_label) + " · " + SM.date(x.remind_at) + (x.opportunity_title ? " · " + SM.esc(x.opportunity_title) : "") + (x.overdue ? " · Overdue" : "") + "</small>" + (x.notes ? "<small>" + SM.esc(x.notes) + "</small>" : "") + "</div>" +
          '<div class="sm-actions">' + (x.status === "pending" ? '<button class="btn btn-ghost btn-sm" type="button" data-done>Mark done</button>' : SM.badge("Done", "green")) + '<button class="sm-iconbtn" type="button" data-edit aria-label="Edit reminder">' + SM.icon("edit") + '</button><button class="sm-iconbtn danger" type="button" data-del aria-label="Delete reminder">' + SM.icon("trash") + "</button></div></li>";
      }).join("") + "</ul>" : SM.empty("bell", "No reminders", "Add a reminder for a follow-up, a missing document or a form you still need to finish.", '<button class="btn btn-primary" type="button" data-add>Add reminder</button>');
      SM.render(root, deadlines + '<h2 class="sm-h2">My reminders</h2>' + list + notifyCard() +
        '<p class="sm-hint">The site&rsquo;s <a href="/deadlines">public Deadlines calendar</a> shows every open listing. Those on-device reminders and email alerts are separate from the reminders here. ' +
        (r.email_available ? "" : "Email reminders are not switched on for Scholar Manager, so nothing is ever emailed from here: reminders show on this page") + (r.email_available ? "" : " and, if you allow it, as browser notifications while Scholar Manager is open.") + "</p>");
    }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); });
  }

  /* ---------- optional browser notifications: only after the student clicks and the browser grants permission */
  function notifyCard() {
    var supported = "Notification" in window, perm = supported ? Notification.permission : "unsupported", on = SMNotify.enabled();
    var body = !supported ? "<p>This browser does not support notifications. Reminders still show on this page.</p>" :
      perm === "denied" ? "<p>Notifications are blocked for this site in your browser settings. Reminders keep showing on this page. You can allow them in the browser&rsquo;s site settings.</p>" :
      on ? '<p><b>On.</b> You will get a notification for due reminders and close deadlines.</p><button class="btn btn-ghost btn-sm" type="button" data-notify-off>Turn off</button>' :
      '<p>Get a notification for due reminders and deadlines that are close.</p><button class="btn btn-primary btn-sm" type="button" data-notify-on>Turn on browser notifications</button>';
    return '<section class="sm-card"><div class="sm-card-head"><h2>' + SM.icon("bell") + " Browser notifications</h2></div>" + body +
      '<p class="sm-hint">Optional. Your browser will ask for permission only when you click the button. They appear only while Scholar Manager is open in a browser tab: this is not email, and nothing is sent when the site is closed.</p></section>';
  }

  function reminderDialog(x) {
    var editing = !!x; x = x || {};
    SM.dialog('<h2 id="sm-dialog-title">' + (editing ? "Edit reminder" : "Add a reminder") + '</h2><form class="sm-form" novalidate><label for="m-title">Title</label><input id="m-title" name="title" maxlength="160" required value="' + SM.esc(x.title || "") + '"><label for="m-kind">Type</label><select id="m-kind" name="kind">' + SM.opts(kinds, x.kind || "custom") +
      '</select><label for="m-opp">Opportunity <span class="sm-opt">(optional)</span></label><select id="m-opp" name="opportunity_id"><option value="">None</option>' + opps.map(function (o) { return '<option value="' + o.id + '"' + (o.id === x.opportunity_id ? " selected" : "") + ">" + SM.esc(o.title) + "</option>"; }).join("") +
      '</select><label for="m-at">Remind me on</label><input id="m-at" name="remind_at" type="date" required value="' + SM.esc(x.remind_at || "") + '"><label for="m-pri">Priority</label><select id="m-pri" name="priority">' +
      SM.opts([["low", "Low"], ["normal", "Normal"], ["high", "High"]], x.priority || "normal") + '</select><label for="m-n">Notes <span class="sm-opt">(optional)</span></label><textarea id="m-n" name="notes" maxlength="1000">' + SM.esc(x.notes || "") +
      '</textarea><div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">' + (editing ? "Save changes" : "Add reminder") + "</button></div></form>", function (b) {
      SM.submit(b.querySelector("form"), function (f) {
        var body = { title: f.title, kind: f.kind, remind_at: f.remind_at, priority: f.priority, notes: f.notes, opportunity_id: f.opportunity_id ? +f.opportunity_id : null };
        return editing ? SM.patch("reminders/" + x.id, body) : SM.post("reminders", body);
      }, function () { SM.closeDialog(); SM.toast(editing ? "Reminder saved." : "Reminder added.", "success"); load(); });
    });
  }

  SM.reload = load; stSel.addEventListener("change", load);
  document.addEventListener("click", function (e) {
    if (e.target.closest("[data-add]")) return reminderDialog(null);
    var rb = e.target.closest("[data-remind]");
    if (rb) {
      var lead = cur ? cur.preferences.deadline_lead : 7, d = new Date(rb.getAttribute("data-date") + "T00:00:00"); d.setDate(d.getDate() - lead);
      var at = d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); if (at < SM.today()) at = SM.today();
      var o = opps.filter(function (x) { return x.id === +rb.getAttribute("data-remind"); })[0];
      rb.disabled = true;
      return SM.post("reminders", { title: "Deadline: " + (o ? o.title : "opportunity"), kind: "deadline", remind_at: at, priority: "high", opportunity_id: +rb.getAttribute("data-remind") })
        .then(function () { SM.toast("Reminder set for " + SM.date(at) + ".", "success"); load(); }).catch(function (err) { rb.disabled = false; SM.fail(err); });
    }
    if (e.target.closest("[data-notify-on]")) return SMNotify.enable().then(function (state) { SM.toast(state === "on" ? "Browser notifications are on." : "Notifications were not allowed. Reminders keep showing on this page.", state === "on" ? "success" : "error"); load(); });
    if (e.target.closest("[data-notify-off]")) { SMNotify.disable(); SM.toast("Browser notifications are off."); return load(); }
    var li = e.target.closest("[data-id]"); if (!li) return; var id = li.getAttribute("data-id");
    if (e.target.closest("[data-edit]")) return reminderDialog(cur.reminders.filter(function (x) { return x.id === +id; })[0]);
    if (e.target.closest("[data-done]")) SM.patch("reminders/" + id, { status: "done" }).then(function () { SM.toast("Marked done.", "success"); load(); }).catch(SM.fail);
    if (e.target.closest("[data-del]")) SM.confirm({ title: "Delete this reminder?", ok: "Delete", danger: true }).then(function (y) { if (y) SM.del("reminders/" + id).then(load).catch(SM.fail); });
  });
  load();
})();
