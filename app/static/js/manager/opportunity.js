/* One opportunity: tabs for Overview, Requirements & Eligibility, Documents, Checklist, Reminders and Timeline. Everything shown comes from the API. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root][data-oid]");
  if (!root) return;
  var oid = +root.getAttribute("data-oid"), B = "/scholar-manager", D = {}, data = null, tab = "overview";
  try { D = JSON.parse(document.getElementById("sm-opp-data").textContent); } catch (e) {}
  var countriesHtml = document.querySelector("template[data-sm-countries]").innerHTML;
  var TABS = [["overview", "Overview"], ["requirements", "Requirements & eligibility"], ["documents", "Documents"], ["checklist", "Checklist"], ["reminders", "Reminders"], ["timeline", "Timeline"]];
  var extra = {};           // reminders / timeline, loaded when their tab opens

  function tabFromHash() { var h = location.hash.replace("#", ""); return TABS.some(function (t) { return t[0] === h; }) ? h : "overview"; }

  function head(d) {
    var o = d.opportunity;
    return '<section class="sm-card sm-opp-head"><div><h2>' + SM.esc(o.title) + '</h2><p class="sm-muted">' + SM.esc([o.organization, o.country, o.category_label].filter(Boolean).join(" · ")) + "</p>" +
      '<div class="sm-actions">' + SM.statusBadge(o) + (d.readiness.state === "submitted" ? "" : " " + SM.readyBadge(d.readiness.label, d.readiness.state)) + (d.assessment.total ? " " + SM.eligBadge(d.assessment) : "") + "</div></div>" +
      '<div class="sm-actions"><label class="sm-opt" for="o-status">Status</label><select id="o-status" class="sm-select" data-status>' + SM.opts(window.SM_STATUSES, o.status) + "</select>" +
      '<button class="btn btn-ghost" type="button" data-edit>' + SM.icon("edit") + " Edit</button>" +
      '<button class="btn btn-ghost sm-danger" type="button" data-del>' + SM.icon("trash") + " Delete</button></div></section>" +
      '<div class="sm-tabs" role="tablist" aria-label="Opportunity sections">' + TABS.map(function (t) {
        return '<button role="tab" type="button" id="tab-' + t[0] + '" aria-selected="' + (t[0] === tab) + '" aria-controls="panel" data-tab="' + t[0] + '">' + t[1] + "</button>";
      }).join("") + "</div>";
  }

  /* ---------- tab bodies */
  function overviewTab(d) {
    var o = d.opportunity, r = d.readiness, p = d.progress, a = d.assessment;
    var dl = o.deadline_human ? SM.esc(o.deadline_human) + " &middot; " + SM.esc(SM.left(o.days_left)) : "No deadline set";
    return '<div class="sm-grid2"><section class="sm-card"><h3>Application readiness</h3><p><b>' + SM.esc(r.label) + "</b></p>" +
      (r.reasons.length ? "<ul class=\"sm-bullets\">" + r.reasons.map(function (x) { return "<li>" + SM.esc(x) + "</li>"; }).join("") + "</ul>" : "") +
      '<p class="sm-hint">Ready to Apply only means your records look complete. Scholar Manager never submits anything for you: apply on the official website, then mark this opportunity Submitted.</p>' +
      (o.application_url ? '<p><a class="btn btn-primary" href="' + SM.esc(o.application_url) + '" target="_blank" rel="noopener noreferrer">Open the official application page ' + SM.icon("external") + "</a></p>" : "") + "</section>" +
      '<section class="sm-card"><h3>Key facts</h3><dl class="sm-dl"><dt>Deadline</dt><dd>' + dl + "</dd><dt>Requirements verified</dt><dd>" + a.verified + " of " + a.total + "</dd><dt>Checklist</dt><dd>" + p.done + " of " + p.total + " tasks done</dd><dt>Required documents</dt><dd>" +
      (d.documents.required ? d.documents.ready + " of " + d.documents.required + " attached" : "None listed") + "</dd></dl>" + SM.bar(p.done, p.total) + "</section></div>" +
      '<section class="sm-card"><h3>Notes</h3><p>' + (o.notes ? SM.esc(o.notes).replace(/\n/g, "<br>") : '<span class="sm-muted">No notes yet. Use Edit to add some.</span>') + "</p></section>";
  }

  function reqValueForm(kind, v) {
    v = v || {};
    var edu = SM.opts(D.edu, v.min, "Choose…"), tests = SM.opts(D.tests, v.test, "Choose…");
    switch (kind) {
      case "education_level": return '<label for="r-min">Minimum completed qualification</label><select id="r-min" name="min">' + edu + "</select>";
      case "min_grade": return '<div class="sm-row2"><div><label for="r-scale">Grading system</label><select id="r-scale" name="scale"><option value="">Choose…</option><option value="percentage">Percentage</option><option value="cgpa4">CGPA out of 4</option><option value="cgpa5">CGPA out of 5</option><option value="cgpa10">CGPA out of 10</option></select></div><div><label for="r-min">Minimum</label><input id="r-min" name="min" inputmode="decimal" value="' + SM.esc(v.min == null ? "" : v.min) + '"></div></div>';
      case "nationality": case "country": return '<label for="r-mode">Rule</label><select id="r-mode" name="mode"><option value="allow">Only these countries</option><option value="deny">Everyone except these</option></select><label for="r-countries">Countries</label><select id="r-countries" name="countries" multiple size="6">' + countriesHtml + '</select><p class="sm-hint">Hold Ctrl or Cmd to pick several.</p>';
      case "age": return '<div class="sm-row2"><div><label for="r-amin">Minimum age <span class="sm-opt">(optional)</span></label><input id="r-amin" name="min" inputmode="numeric" value="' + SM.esc(v.min == null ? "" : v.min) + '"></div><div><label for="r-amax">Maximum age <span class="sm-opt">(optional)</span></label><input id="r-amax" name="max" inputmode="numeric" value="' + SM.esc(v.max == null ? "" : v.max) + '"></div></div>';
      case "subject": return '<label for="r-subjects">Subjects or degrees accepted</label><input id="r-subjects" name="subjects" placeholder="e.g. Computer Science, Engineering" value="' + SM.esc((v.subjects || []).join(", ")) + '"><p class="sm-hint">Separate several with commas.</p>';
      case "language": return '<div class="sm-row2"><div><label for="r-test">Language or test</label><select id="r-test" name="test">' + tests + '</select></div><div><label for="r-min">Minimum score <span class="sm-opt">(optional)</span></label><input id="r-min" name="min" inputmode="decimal" value="' + SM.esc(v.min == null ? "" : v.min) + '"></div></div>';
      case "experience": return '<div class="sm-row2"><div><label for="r-type">Type</label><select id="r-type" name="type"><option value="work">Work</option><option value="research">Research</option></select></div><div><label for="r-years">Years <span class="sm-opt">(optional)</span></label><input id="r-years" name="years" inputmode="numeric" value="' + SM.esc(v.years == null ? "" : v.years) + '"></div></div>';
      default: return '<p class="sm-hint">Write the condition in your own words. Scholar Manager cannot check it automatically, so you decide whether you meet it.</p>';
    }
  }
  function readValue(kind, form) {
    var f = SM.formData(form), num = function (x) { return x === "" || x == null ? null : x; };
    if (kind === "nationality" || kind === "country") return { mode: f.mode, countries: Array.prototype.map.call(form.countries.selectedOptions, function (o) { return o.value; }) };
    if (kind === "subject") return { subjects: (f.subjects || "").split(",").map(function (s) { return s.trim(); }).filter(Boolean) };
    if (kind === "other") return {};
    var v = {}; ["min", "max", "scale", "test", "type", "years"].forEach(function (k) { if (k in f) v[k] = k === "scale" || k === "test" || k === "type" ? f[k] : num(f[k]); });
    return v;
  }

  function reqDialog(req) {
    var editing = !!req, kind = req ? req.kind : "education_level";
    var html = '<h2 id="sm-dialog-title">' + (editing ? "Edit requirement" : "Add a requirement") + '</h2><p class="sm-muted sm-small">Copy requirements from the official announcement. Scholar Manager only checks what you enter here.</p><form class="sm-form" novalidate>' +
      (editing ? "" : '<label for="r-kind">Requirement type</label><select id="r-kind" name="kind">' + SM.opts(D.kinds, kind) + "</select>") +
      '<div data-value>' + reqValueForm(kind, req && req.value) + '</div><label for="r-label">How the official page words it <span class="sm-opt">(optional' + (kind === "other" ? " for most types, required here" : "") + ')</span></label><input id="r-label" name="label" maxlength="300" value="' + SM.esc(req ? req.label : "") + '">' +
      '<div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">' + (editing ? "Save" : "Add requirement") + "</button></div></form>";
    SM.dialog(html, function (b) {
      var form = b.querySelector("form"), wrap = b.querySelector("[data-value]");
      function fill(v) {
        if (kind === "min_grade" && v && v.scale) form.scale.value = v.scale;
        if ((kind === "nationality" || kind === "country") && v) { form.mode.value = v.mode || "allow"; Array.prototype.forEach.call(form.countries.options, function (o) { o.selected = (v.countries || []).indexOf(o.value) >= 0; }); }
        if (kind === "experience" && v) form.type.value = v.type || "work";
      }
      fill(req && req.value);
      var kindSel = form.kind;
      if (kindSel) kindSel.addEventListener("change", function () { kind = kindSel.value; wrap.innerHTML = reqValueForm(kind, null); });
      SM.submit(form, function () {
        var body = { value: readValue(kind, form), label: form.label.value };
        return editing ? SM.patch("requirements/" + req.id, body) : SM.post("opportunities/" + oid + "/requirements", Object.assign({ kind: kind }, body));
      }, function (r) { SM.closeDialog(); SM.toast(editing ? "Requirement saved." : "Requirement added.", "success"); load(r.detail || r); });
    });
  }

  var RES = { pass: ["green", "Met", "check"], fail: ["red", "Not met", "x"], unknown: ["amber", "Cannot verify", "info"] };
  function requirementsTab(d) {
    var a = d.assessment, byId = {};
    a.results.forEach(function (x) { byId[x.id] = x; });
    var list = d.requirements.length ? '<ul class="sm-list">' + d.requirements.map(function (q) {
      var x = byId[q.id] || { result: "unknown", explanation: "", evidence: [], action: "" }, s = RES[x.result];
      return '<li class="sm-req ' + s[0] + '" data-rid="' + q.id + '"><div class="sm-req-top"><span class="sm-badge ' + s[0] + '">' + SM.icon(s[2]) + " " + s[1] + "</span><b>" + SM.esc(q.label) + '</b><span class="sm-muted sm-small">' + SM.esc(q.kind_label) + "</span></div>" +
        "<p>" + SM.esc(x.explanation) + "</p>" + (x.evidence.length ? '<ul class="sm-bullets">' + x.evidence.map(function (e) { return "<li>" + SM.esc(e) + "</li>"; }).join("") + "</ul>" : "") +
        (x.result !== "pass" && x.action ? '<p class="sm-next"><b>Next step:</b> ' + SM.esc(x.action) + "</p>" : "") +
        '<div class="sm-actions">' + (x.result !== "pass" || q.self_confirmed ? '<label class="sm-check"><input type="checkbox" data-selfconf ' + (q.self_confirmed ? "checked" : "") + "> <span>I confirm I meet this requirement</span></label>" : "") +
        '<button class="sm-iconbtn" type="button" data-redit aria-label="Edit requirement">' + SM.icon("edit") + '</button><button class="sm-iconbtn danger" type="button" data-rdel aria-label="Delete requirement">' + SM.icon("trash") + "</button></div></li>";
    }).join("") + "</ul>" : SM.empty("shield", "No requirements yet", "Add the requirements from the official announcement, one by one. Scholar Manager checks each against your profile and never makes any up.");
    var top = '<section class="sm-card sm-elig"><div>' + SM.ring(a.verified, a.total, SM.eligClass(a.overall), "verified") + '</div><div><h3>' + SM.esc(a.overall_label) + "</h3><p>" + SM.esc(a.explanation) + "</p>" +
      '<p class="sm-small sm-muted">' + a.verified + " verified, " + a.unmet + " not met, " + a.unverified + ' that cannot be verified.</p></div></section>';
    return top + '<div class="sm-toolbar"><button class="btn btn-primary" type="button" data-radd>' + SM.icon("plus") + " Add requirement</button>" +
      '<label class="sm-check"><input type="checkbox" data-complete ' + (a.requirements_complete ? "checked" : "") + '> <span>This is the complete requirement list from the official page</span></label>' +
      '<a class="btn btn-ghost" href="' + B + '/eligibility">Update my profile</a></div>' + list +
      (a.recommendations.length ? '<section class="sm-card"><h3>Recommended next steps</h3><ul class="sm-bullets">' + a.recommendations.map(function (x) { return "<li>" + SM.esc(x) + "</li>"; }).join("") + "</ul></section>" : "") +
      '<p class="sm-disclaimer">' + SM.esc(d.disclaimer) + "</p>";
  }

  function documentsTab(d) {
    var rows = d.required_documents.length ? '<ul class="sm-list">' + d.required_documents.map(function (r) {
      var cls = { missing: "red", available: "amber", uploaded: "", needs_review: "amber", expired: "red" }[r.status];
      var attach = r.document_id ? "<span>" + SM.icon("file") + " " + SM.esc(r.document_title) + "</span>" : "";
      var pick = r.suggestions.length ? '<select class="sm-select" data-attach aria-label="Attach a document for ' + SM.esc(r.label) + '"><option value="">Attach from vault…</option>' + r.suggestions.map(function (s) { return '<option value="' + s.id + '">' + SM.esc(s.title) + "</option>"; }).join("") + "</select>" : "";
      return '<li class="sm-row" data-rdid="' + r.id + '"><div><b>' + SM.esc(r.label || r.category_label) + "</b><small>" + SM.esc(r.category_label) + (r.required ? "" : " · optional") + " " + attach + '</small></div><div class="sm-actions">' + SM.badge(r.status_label, cls) +
        (r.status === "uploaded" || r.status === "needs_review" ? '<button class="btn btn-ghost btn-sm" type="button" data-review="' + (r.review_state === "needs_review" ? "ok" : "needs_review") + '">' + (r.review_state === "needs_review" ? "Mark reviewed" : "Needs review") + "</button>" : "") +
        pick + (r.document_id ? '<button class="btn btn-ghost btn-sm" type="button" data-detach>Detach</button>' : "") +
        '<button class="sm-iconbtn danger" type="button" data-rddel aria-label="Remove from this opportunity">' + SM.icon("trash") + "</button></div></li>";
    }).join("") + "</ul>" : SM.empty("file", "No documents listed", "Add the documents this opportunity asks for. Matching files in your vault can be attached with one click.");
    return '<div class="sm-toolbar"><button class="btn btn-primary" type="button" data-rdadd>' + SM.icon("plus") + ' Add required document</button><a class="btn btn-ghost" href="' + B + '/documents">Open Documents Vault</a></div>' + rows;
  }

  function checklistTab(d) {
    var t = d.tasks;
    return '<div class="sm-toolbar"><button class="btn btn-primary" type="button" data-tadd>' + SM.icon("plus") + " Add task</button><span class=\"sm-muted\">" + d.progress.done + " of " + d.progress.total + " done</span></div>" + SM.bar(d.progress.done, d.progress.total) +
      (t.length ? '<ul class="sm-list">' + t.map(function (x) {
        var auto = x.auto && !x.manual;
        return '<li class="sm-task" data-tid="' + x.id + '"><label class="sm-check"><input type="checkbox" data-tdone ' + (x.status === "done" ? "checked" : "") + (auto ? " disabled" : "") + '> <span class="' + (x.status === "done" ? "sm-done" : "") + '">' + SM.esc(x.title) + "</span></label>" +
          '<small>' + (auto ? "Updates by itself from your requirements and documents" : "") + (x.due_date ? (auto ? " · " : "") + "Due " + SM.date(x.due_date) : "") + (x.overdue ? " · " + "Overdue" : "") + "</small>" +
          (!x.auto ? '<button class="sm-iconbtn danger" type="button" data-tdel aria-label="Delete task">' + SM.icon("trash") + "</button>" : "") + "</li>";
      }).join("") + "</ul>" : SM.empty("list", "No tasks yet", "Tasks appear as you add requirements and documents."));
  }

  function remindersTab() {
    var r = extra.reminders;
    if (!r) return SM.skeleton(2);
    return '<div class="sm-toolbar"><button class="btn btn-primary" type="button" data-remadd>' + SM.icon("plus") + " Add reminder</button><a class=\"btn btn-ghost\" href=\"" + B + "/reminders\">All reminders</a></div>" +
      (r.length ? '<ul class="sm-list">' + r.map(function (x) {
        return '<li class="sm-row" data-remid="' + x.id + '"><div><b>' + SM.esc(x.title) + "</b><small>" + SM.esc(x.kind_label) + " · " + SM.date(x.remind_at) + "</small></div>" + '<div class="sm-actions">' + (x.status === "pending" ? '<button class="btn btn-ghost btn-sm" type="button" data-remdone>Done</button>' : SM.badge("Done", "green")) + '<button class="sm-iconbtn danger" type="button" data-remdel aria-label="Delete reminder">' + SM.icon("trash") + "</button></div></li>";
      }).join("") + "</ul>" : SM.empty("bell", "No reminders for this opportunity", "Create one to be reminded about a deadline, a missing document or a follow-up."));
  }

  function timelineTab() {
    var ev = extra.events;
    if (!ev) return SM.skeleton(3);
    return ev.length ? '<ol class="sm-timeline">' + ev.map(function (e) { return "<li><b>" + SM.esc(e.label) + "</b><span>" + SM.esc(e.summary) + "</span><time>" + SM.dateTime(e.created_at) + "</time></li>"; }).join("") + "</ol>" : SM.empty("clock", "Nothing has happened yet", "Changes to this opportunity are recorded here.");
  }

  var BODY = { overview: overviewTab, requirements: requirementsTab, documents: documentsTab, checklist: checklistTab, reminders: remindersTab, timeline: timelineTab };

  function draw() {
    SM.render(root, head(data) + '<div id="panel" role="tabpanel" aria-labelledby="tab-' + tab + '" tabindex="0">' + BODY[tab](data) + "</div>");
    document.title = data.opportunity.title + " | Scholar Manager";
  }
  function load(d) {
    if (d && d.opportunity) { data = d; draw(); return; }
    SM.get("opportunities/" + oid).then(function (x) { data = x; draw(); loadExtra(); }).catch(function (e) { SM.render(root, e.status === 404 ? SM.empty("search", "Opportunity not found", "It may have been deleted.", '<a class="btn btn-primary" href="' + B + '/opportunities">Back to opportunities</a>') : SM.errorBox(e.message)); });
  }
  function loadExtra() {
    SM.get("reminders?opportunity_id=" + oid).then(function (r) { extra.reminders = r.reminders; if (tab === "reminders") draw(); });
    SM.get("activity?opportunity_id=" + oid).then(function (r) { extra.events = r.events; if (tab === "timeline") draw(); });
  }
  SM.reload = function () { load(); };

  function mut(p) { return p.then(function (r) { load(r); loadExtra(); return r; }).catch(SM.fail); }

  root.addEventListener("click", function (e) {
    var t = e.target.closest("button, [data-tab]"); if (!t) return;
    var li;
    if (t.hasAttribute("data-tab")) { tab = t.getAttribute("data-tab"); history.replaceState(null, "", "#" + tab); draw(); return; }
    if (t.hasAttribute("data-edit")) return SM.oppDialog(data.opportunity, function (r) { load(r); }, countriesHtml);
    if (t.hasAttribute("data-del")) return SM.deleteOpp(data.opportunity, function () { window.location = B + "/opportunities"; });
    if (t.hasAttribute("data-radd")) return reqDialog(null);
    if ((li = t.closest("[data-rid]"))) {
      var q = data.requirements.filter(function (x) { return x.id === +li.getAttribute("data-rid"); })[0];
      if (t.hasAttribute("data-redit")) return reqDialog(q);
      if (t.hasAttribute("data-rdel")) return SM.confirm({ title: "Delete this requirement?", text: q.label, ok: "Delete", danger: true }).then(function (y) { if (y) mut(SM.del("requirements/" + q.id)); });
    }
    if (t.hasAttribute("data-rdadd")) return reqDocDialog();
    if ((li = t.closest("[data-rdid]"))) {
      var id = li.getAttribute("data-rdid");
      if (t.hasAttribute("data-detach")) return mut(SM.patch("required-documents/" + id, { document_id: null }));
      if (t.hasAttribute("data-review")) return mut(SM.patch("required-documents/" + id, { review_state: t.getAttribute("data-review") }));
      if (t.hasAttribute("data-rddel")) return SM.confirm({ title: "Remove this document requirement?", text: "Your vault file is kept.", ok: "Remove", danger: true }).then(function (y) { if (y) mut(SM.del("required-documents/" + id)); });
    }
    if (t.hasAttribute("data-tadd")) return taskDialog();
    if (t.hasAttribute("data-tdel")) return mut(SM.del("tasks/" + t.closest("[data-tid]").getAttribute("data-tid")));
    if (t.hasAttribute("data-remadd")) return reminderDialog();
    if ((li = t.closest("[data-remid]"))) {
      var rid = li.getAttribute("data-remid");
      if (t.hasAttribute("data-remdone")) return SM.patch("reminders/" + rid, { status: "done" }).then(function () { loadExtra(); SM.toast("Reminder marked done.", "success"); }).catch(SM.fail);
      if (t.hasAttribute("data-remdel")) return SM.confirm({ title: "Delete this reminder?", ok: "Delete", danger: true }).then(function (y) { if (y) SM.del("reminders/" + rid).then(loadExtra).catch(SM.fail); });
    }
  });
  root.addEventListener("change", function (e) {
    var t = e.target, li;
    if (t.matches("[data-status]")) return mut(SM.post("opportunities/" + oid + "/status", { status: t.value }).then(function (r) { SM.toast("Status updated.", "success"); return r; }));
    if (t.matches("[data-complete]")) return mut(SM.post("opportunities/" + oid + "/requirements-complete", { complete: t.checked }));
    if (t.matches("[data-selfconf]")) return mut(SM.patch("requirements/" + t.closest("[data-rid]").getAttribute("data-rid"), { self_confirmed: t.checked }));
    if (t.matches("[data-tdone]")) return mut(SM.post("tasks/" + t.closest("[data-tid]").getAttribute("data-tid") + "/done", { done: t.checked }));
    if (t.matches("[data-attach]") && t.value) return mut(SM.patch("required-documents/" + t.closest("[data-rdid]").getAttribute("data-rdid"), { document_id: +t.value }));
  });

  function reqDocDialog() {
    SM.dialog('<h2 id="sm-dialog-title">Add a required document</h2><form class="sm-form" novalidate><label for="d-cat">Category</label><select id="d-cat" name="category">' + SM.opts(D.docs, "cv") + '</select><label for="d-label">Name <span class="sm-opt">(optional)</span></label><input id="d-label" name="label" maxlength="120" placeholder="e.g. Two recommendation letters">' +
      '<label class="sm-check"><input type="checkbox" name="required" checked> <span>Required (untick if optional)</span></label><div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">Add</button></div></form>', function (b) {
      SM.submit(b.querySelector("form"), function (f) { return SM.post("opportunities/" + oid + "/required-documents", { category: f.category, label: f.label, required: f.required }); }, function (r) { SM.closeDialog(); load(r); loadExtra(); });
    });
  }
  function taskDialog() {
    SM.dialog('<h2 id="sm-dialog-title">Add a task</h2><form class="sm-form" novalidate><label for="t-title">Task</label><input id="t-title" name="title" maxlength="160" required><label for="t-due">Due date <span class="sm-opt">(optional)</span></label><input id="t-due" name="due_date" type="date">' +
      '<div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">Add task</button></div></form>', function (b) {
      SM.submit(b.querySelector("form"), function (f) { return SM.post("opportunities/" + oid + "/tasks", { title: f.title, due_date: f.due_date }); }, function (r) { SM.closeDialog(); load(r); loadExtra(); });
    });
  }
  function reminderDialog() {
    SM.dialog('<h2 id="sm-dialog-title">Add a reminder</h2><form class="sm-form" novalidate><label for="m-title">What should we remind you about?</label><input id="m-title" name="title" maxlength="160" required><label for="m-kind">Type</label><select id="m-kind" name="kind">' + SM.opts(D.reminders, "custom") + '</select>' +
      '<label for="m-at">Remind me on</label><input id="m-at" name="remind_at" type="date" required><label for="m-pri">Priority</label><select id="m-pri" name="priority"><option value="low">Low</option><option value="normal" selected>Normal</option><option value="high">High</option></select>' +
      '<div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">Add reminder</button></div></form>', function (b) {
      SM.submit(b.querySelector("form"), function (f) { return SM.post("reminders", { title: f.title, kind: f.kind, remind_at: f.remind_at, priority: f.priority, opportunity_id: oid }); }, function () { SM.closeDialog(); SM.toast("Reminder added.", "success"); loadExtra(); });
    });
  }

  window.addEventListener("hashchange", function () { tab = tabFromHash(); if (data) draw(); });
  tab = tabFromHash();
  SM.get("opportunities?sort=deadline").then(function (d) { window.SM_STATUSES = d.statuses; window.SM_CATEGORIES = d.categories; load(); }).catch(function () { window.SM_STATUSES = []; load(); });
})();
