/* Overview: every number and list comes from GET /scholar-manager/api/overview (counted from the user's own rows). */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), B = "/scholar-manager";

  function stat(href, icon, cls, n, title, sub) {
    return '<a class="sm-card sm-stat" href="' + href + '"><span class="sm-stat-ico ' + cls + '">' + SM.icon(icon) + "</span><div><b>" + n + "</b><span>" + title + "</span><small>" + sub + "</small></div></a>";
  }
  function head(icon, title, href, label) {
    return '<div class="sm-card-head"><h2>' + SM.icon(icon) + SM.esc(title) + '</h2><a class="sm-more" href="' + href + '">' + label + " &rarr;</a></div>";
  }

  function eligibility(f) {
    if (!f) return '<div class="sm-card">' + head("shield", "Eligibility Check", B + "/eligibility", "View details") +
      SM.empty("shield", "Nothing to check yet", "Add the requirements of an opportunity and Scholar Manager compares them with your profile.", '<a class="btn btn-primary btn-sm" href="' + B + '/opportunities">Add requirements</a>') + "</div>";
    var e = f.eligibility;
    var cls = SM.eligClass(e.overall);
    return '<div class="sm-card">' + head("shield", "Eligibility Check", B + "/eligibility", "View details") +
      '<p class="sm-muted sm-small">For <a href="' + B + "/opportunities/" + f.id + '#requirements">' + SM.esc(f.title) + "</a></p>" +
      '<div class="sm-elig">' + SM.ring(e.verified, e.total, cls, "requirements met") +
      '<ul class="sm-checks"><li><span class="sm-dot pass" aria-hidden="true">&#10003;</span><span><b>' + e.verified + "</b> Meets Requirement</span></li>" +
      '<li><span class="sm-dot fail" aria-hidden="true">!</span><span><b>' + e.unmet + "</b> Does Not Meet</span></li>" +
      '<li><span class="sm-dot unknown" aria-hidden="true">?</span><span><b>' + e.unverified + "</b> Needs Confirmation</span></li></ul></div>" +
      '<p class="sm-note ' + ({ not_eligible: "red", confirmed: "green", estimated: "", unknown: "amber" }[e.overall]) + '"><b>' + SM.esc(e.overall_label) + ".</b> " +
      (e.overall === "confirmed" ? "Every requirement you entered is met." : e.overall === "not_eligible" ? "At least one requirement is not met." : e.overall === "unknown" ? "Add requirements from the official page." : "Some requirements still need your confirmation, so this is an estimate.") + " This is not a guarantee of acceptance.</p></div>";
  }

  function applications(list) {
    var body = list.length ? '<ul class="sm-list">' + list.slice(0, 5).map(function (o) {
      return '<li class="sm-row"><div><b><a href="' + B + "/opportunities/" + o.id + '">' + SM.esc(o.title) + "</a></b><small>" + SM.esc([o.organization, o.country, o.category_label].filter(Boolean).join(" · ")) +
        (o.deadline_human ? " · Deadline " + SM.esc(o.deadline_human) + " (" + SM.left(o.days_left) + ")" : "") + "</small>" +
        SM.bar(o.progress.done, o.progress.total) + '</div><div class="sm-actions">' + SM.statusBadge(o) + SM.eligBadge(o.eligibility) + SM.badge("Documents " + o.documents.ready + " of " + o.documents.required, o.documents.required && o.documents.ready >= o.documents.required ? "green" : "gray") + "</div></li>";
    }).join("") + "</ul>" : SM.empty("briefcase", "No opportunities yet", "Add a scholarship, internship or university job you want to apply for.", '<a class="btn btn-primary btn-sm" href="' + B + '/opportunities?new=1">Add your first opportunity</a>');
    return '<div class="sm-card">' + head("briefcase", "My Opportunities", B + "/opportunities", "View all") + body + "</div>";
  }

  function documents(docs) {
    var shown = docs.filter(function (d) { return d.in_vault || d.needed_by; });
    var body = shown.length ? '<ul class="sm-list">' + shown.map(function (d) {
      var badge = d.missing ? SM.badge(d.missing + " missing", "red") : d.in_vault ? SM.badge("Ready", "green") : SM.badge("Not needed yet", "gray");
      return '<li class="sm-row"><div><b>' + SM.esc(d.label) + "</b><small>" + d.in_vault + " in your vault" + (d.needed_by ? " · needed by " + d.needed_by : "") + "</small></div>" + badge + "</li>";
    }).join("") + "</ul>" : SM.empty("file", "Your vault is empty", "Upload your CV, transcripts and other documents once and reuse them.");
    return '<div class="sm-card">' + head("file", "Documents Vault", B + "/documents", "View all") + body +
      '<p><a class="btn btn-ghost btn-sm btn-block" href="' + B + '/documents">Manage documents</a></p></div>';
  }

  function checklist(tasks, summary) {
    var body = tasks.length ? '<ul class="sm-list">' + tasks.map(function (t) {
      return '<li class="sm-row"><div><b>' + SM.esc(t.title) + "</b><small>" + SM.esc(t.opportunity_title) + (t.due_date ? " · due " + SM.date(t.due_date) : "") + "</small></div>" + (t.overdue ? SM.badge("Overdue", "red") : "") + "</li>";
    }).join("") + "</ul>" : SM.empty("list", "No open tasks", summary.total ? "Everything on your checklists is done." : "Tasks appear once you add an opportunity.");
    return '<div class="sm-card">' + head("list", "Smart Checklist", B + "/checklist", "View all") + body + "</div>";
  }

  function reminders(list) {
    var body = list.length ? '<ul class="sm-list">' + list.map(function (r) {
      return '<li class="sm-row"><div><b>' + SM.esc(r.title) + "</b><small>" + SM.date(r.remind_at) + (r.opportunity_title ? " · " + SM.esc(r.opportunity_title) : "") + "</small></div>" +
        SM.badge(r.overdue ? "Overdue" : r.priority === "high" ? "High priority" : r.kind_label, r.overdue || r.priority === "high" ? "red" : "") + "</li>";
    }).join("") + "</ul>" : SM.empty("bell", "No reminders", "Set a reminder for a follow-up, a missing letter or a form you still need to finish.");
    return '<div class="sm-card">' + head("bell", "Reminders", B + "/reminders", "View all") + body +
      '<p><a class="btn btn-ghost btn-sm btn-block" href="' + B + '/reminders">Set reminders</a></p></div>';
  }

  /* The one thing to do now. Computed by the server from the records every time the page loads: nothing here is stored or decorative. */
  function nextStep(n) {
    var then = (n.then || []).map(function (t) { return '<li><a href="' + SM.esc(t.href) + '">' + SM.esc(t.text) + "</a></li>"; }).join("");
    return '<section class="sm-card sm-next" aria-labelledby="sm-next-h"><div class="sm-next-ico" aria-hidden="true">' + SM.icon("rocket") + "</div><div class=\"sm-next-body\">" +
      '<p class="sm-next-eyebrow">Your next step</p><h2 id="sm-next-h">' + SM.esc(n.title) + "</h2><p>" + SM.esc(n.why) + "</p>" +
      '<div class="sm-next-actions"><a class="btn btn-primary" href="' + SM.esc(n.href) + '">' + SM.esc(n.action_label) + " &rarr;</a>" +
      (n.alt ? '<a class="btn btn-ghost" href="' + SM.esc(n.alt.href) + '">' + SM.esc(n.alt.label) + "</a>" : "") + "</div>" +
      (then ? '<details class="sm-next-then"><summary>After that</summary><ul>' + then + "</ul></details>" : "") + "</div></section>";
  }
  function headsUp(d) {
    if (!d.alerts.length) return "";
    var w = d.alerts.slice(0, 4).map(function (n) { return '<li class="sm-row"><div>' + SM.badge(n.severity === "high" ? "Urgent" : "Heads up", n.severity === "high" ? "red" : "amber") + " " + SM.esc(n.text) + '</div><a class="sm-more" href="' + B + "/opportunities/" + n.opportunity_id + '">Open</a></li>'; }).join("");
    return '<div class="sm-card">' + head("bell", "Needs attention", B + "/reminders", "All deadlines") + '<ul class="sm-list">' + w + "</ul></div>";
  }

  /* First-time guide. Shown only to a student who opened an empty workspace, driven by what really exists (a step is ticked only when its records exist),
     and never again once skipped or finished. A student who already has opportunities is never shown it. */
  var KEY = "sm_onboard";
  function mem(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function onboarding(d) {
    var state = mem(KEY);
    if (!state) { state = d.summary.total === 0 ? "active" : "off"; mem(KEY, state); }
    if (state !== "active") return "";
    var p = d.has_progress, first = d.opportunities[0];
    var steps = [
      ["Find an opportunity", d.summary.total > 0, B + "/opportunities?new=1", "Add one by hand, or use “Add to Scholar Manager” on any listing or Matcher result."],
      ["Complete your profile", !d.profile_gaps.length, B + "/eligibility#profile", "A few facts about you, so requirements can be checked."],
      ["Check eligibility", p.requirements, first ? B + "/opportunities/" + first.id + "#requirements" : B + "/opportunities", "Paste the official requirements; you review what is found."],
      ["Prepare documents", p.documents, B + "/documents", "Upload each document once and attach it where it is needed."],
      ["Complete the checklist", p.tasks, B + "/checklist", "Tick off each task as you finish it."],
      ["Track your status", p.status, first ? B + "/opportunities/" + first.id : B + "/opportunities", "Move it to Preparing, Ready to Apply, then Applied."]
    ];
    var done = steps.filter(function (x) { return x[1]; }).length;
    if (done === steps.length) { mem(KEY, "done"); return ""; }
    var cur = steps.findIndex(function (x) { return !x[1]; });
    return '<section class="sm-card sm-onb" aria-labelledby="sm-onb-h"><div class="sm-card-head"><h2 id="sm-onb-h">' + SM.icon("bulb") + "Getting started</h2>" +
      '<button type="button" class="btn btn-ghost btn-sm" data-onb-skip>Skip guide</button></div>' +
      '<p class="sm-muted sm-small">' + done + " of " + steps.length + " steps done. Each step ticks itself when you do it.</p>" + SM.bar(done, steps.length) +
      '<ol class="sm-onb-steps">' + steps.map(function (x, i) {
        return '<li class="' + (x[1] ? "done" : i === cur ? "cur" : "") + '"><span class="sm-onb-n" aria-hidden="true">' + (x[1] ? "&#10003;" : i + 1) + "</span><div><b>" +
          (x[1] ? "" : '<a href="' + x[2] + '">') + SM.esc(x[0]) + (x[1] ? "" : "</a>") + (x[1] ? '<span class="sr-only"> (done)</span>' : "") + "</b><small>" + SM.esc(x[3]) + "</small></div></li>";
      }).join("") + "</ol></section>";
  }

  function load() {
    SM.render(root, SM.skeleton(3));
    SM.get("overview").then(function (d) {
      var s = d.summary, html = "";
      html += nextStep(d.next_step) + onboarding(d);
      html += '<div class="sm-stats">' +
        stat(B + "/opportunities", "briefcase", "blue", s.total, "Total Opportunities", "Scholarships · Jobs · Internships") +
        stat(B + "/opportunities?status=in_progress", "rocket", "violet", s.in_progress, "Preparing", "You are working on it") +
        stat(B + "/opportunities?status=ready_to_apply", "check", "green", s.ready_to_apply, "Ready to Apply", "You marked it ready") +
        stat(B + "/checklist?status=open", "clock", "amber", s.pending_tasks, "Pending Tasks", "Open checklist items") +
        stat(B + "/reminders", "bell", "red", s.upcoming_deadlines, "Deadlines", "In the next 30 days") + "</div>";
      if (d.profile_gaps.length && s.total) html += '<p class="sm-note amber">Your profile is missing: ' + SM.esc(d.profile_gaps.join(", ")) + '. Requirements that depend on it stay unverified. <a href="' + B + '/eligibility#profile">Complete your profile</a></p>';
      html += headsUp(d);
      html += '<div class="sm-grid-2">' + eligibility(d.focus) + applications(d.opportunities) + "</div>";
      html += '<div class="sm-grid-3">' + documents(d.documents) + checklist(d.tasks, s) + reminders(d.reminders) + "</div>";
      SM.render(root, html);
      if (SM.local && window.SMBackup) {      // local mode: this browser is the only copy, so ask for a backup now and then, and ask the browser to protect the data
        SMBackup.due(14).then(function (due) {
          if (!due) return;
          SMStore.persist();
          var n = document.createElement("div"); n.className = "sm-note amber sm-backup"; n.setAttribute("role", "status");
          n.innerHTML = "<b>Back up your workspace.</b> Everything is saved only in this browser, so clearing browser data would erase it. <button class=\"btn btn-primary btn-sm\" type=\"button\" data-backup-now>Download backup</button>";
          root.insertBefore(n, root.firstChild);
          n.querySelector("[data-backup-now]").addEventListener("click", function () { SMBackup.build().then(function (o) { SMBackup.download(o); n.remove(); SM.toast("Backup downloaded.", "success"); }).catch(SM.fail); });
        });
      }
      var skip = root.querySelector("[data-onb-skip]");
      if (skip) skip.addEventListener("click", function () { mem(KEY, "off"); var c = skip.closest(".sm-onb"); if (c) c.remove(); SM.toast("Guide hidden. You can still find everything in the menu."); });
    }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); });
  }
  SM.reload = load;
  load();
})();
