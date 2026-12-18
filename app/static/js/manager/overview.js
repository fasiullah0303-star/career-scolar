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
      '<div class="sm-elig">' + SM.ring(e.verified, e.total, cls, "requirements verified") +
      '<ul class="sm-checks"><li><span class="sm-dot pass" aria-hidden="true">&#10003;</span><span><b>' + e.verified + "</b> verified</span></li>" +
      '<li><span class="sm-dot fail" aria-hidden="true">!</span><span><b>' + e.unmet + "</b> not met</span></li>" +
      '<li><span class="sm-dot unknown" aria-hidden="true">?</span><span><b>' + e.unverified + "</b> unverified</span></li></ul></div>" +
      '<p class="sm-note ' + ({ not_eligible: "red", confirmed: "green", estimated: "", unknown: "amber" }[e.overall]) + '"><b>' + SM.esc(e.overall_label) + ".</b> " +
      (e.overall === "confirmed" ? "Every requirement you entered is verified." : e.overall === "not_eligible" ? "At least one requirement is not met." : "Some requirements are still unverified.") + " This is not a guarantee of acceptance.</p></div>";
  }

  function applications(list) {
    var body = list.length ? '<ul class="sm-list">' + list.slice(0, 5).map(function (o) {
      return '<li class="sm-row"><div><b><a href="' + B + "/opportunities/" + o.id + '">' + SM.esc(o.title) + "</a></b><small>" + SM.esc([o.organization, o.country, o.category_label].filter(Boolean).join(" · ")) +
        (o.deadline_human ? " · Deadline " + SM.esc(o.deadline_human) + " (" + SM.left(o.days_left) + ")" : "") + "</small>" +
        SM.bar(o.progress.done, o.progress.total) + '</div><div class="sm-actions">' + SM.statusBadge(o) + SM.readyBadge(o.readiness_label, o.readiness) + "</div></li>";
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

  function attention(d) {
    if (!d.next_actions.length && !d.alerts.length) return "";
    var a = d.next_actions.slice(0, 4).map(function (n) { return '<li class="sm-row"><div>' + SM.esc(n.text) + '</div><a class="sm-more" href="' + B + "/opportunities/" + n.opportunity_id + '">Open</a></li>'; }).join("");
    var w = d.alerts.slice(0, 4).map(function (n) { return '<li class="sm-row"><div>' + SM.badge(n.severity === "high" ? "Urgent" : "Heads up", n.severity === "high" ? "red" : "amber") + " " + SM.esc(n.text) + "</div></li>"; }).join("");
    return '<div class="sm-card">' + head("bulb", "What to do next", B + "/assistant", "Ask the assistant") + '<ul class="sm-list">' + a + w + "</ul></div>";
  }

  function load() {
    SM.render(root, SM.skeleton(3));
    SM.get("overview").then(function (d) {
      var s = d.summary, html = "";
      html += '<div class="sm-stats">' +
        stat(B + "/opportunities", "briefcase", "blue", s.total, "Total Opportunities", "Scholarships · Jobs · Internships") +
        stat(B + "/opportunities?readiness=ready_to_apply", "check", "green", s.ready_to_apply, "Ready to Apply", "All requirements met") +
        stat(B + "/opportunities?status=in_progress", "rocket", "violet", s.in_progress, "In Progress", "Being prepared") +
        stat(B + "/checklist?status=open", "clock", "amber", s.pending_tasks, "Pending Tasks", "Open checklist items") +
        stat(B + "/reminders", "bell", "red", s.upcoming_deadlines, "Upcoming Deadlines", "In the next 30 days") + "</div>";
      if (d.profile_gaps.length && s.total) html += '<p class="sm-note amber">Your profile is missing: ' + SM.esc(d.profile_gaps.join(", ")) + '. Requirements that depend on it stay unverified. <a href="' + B + '/eligibility#profile">Complete your profile</a></p>';
      html += attention(d);
      html += '<div class="sm-grid-2">' + eligibility(d.focus) + applications(d.opportunities) + "</div>";
      html += '<div class="sm-grid-3">' + documents(d.documents) + checklist(d.tasks, s) + reminders(d.reminders) + "</div>";
      SM.render(root, html);
    }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); });
  }
  SM.reload = load;
  load();
})();
