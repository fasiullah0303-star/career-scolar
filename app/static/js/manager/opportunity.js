/* One item, two screens: Track (a notepad of steps with ticks) and Extra info (everything else, all open). Everything shown comes from the API. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root][data-oid]");
  if (!root) return;
  var oid = +root.getAttribute("data-oid"), B = "/scholar-manager", D = {}, data = null, tab = "steps", others = [];
  try { D = JSON.parse(document.getElementById("sm-opp-data").textContent); } catch (e) {}
  var countriesHtml = document.querySelector("template[data-sm-countries]").innerHTML;
  var TABS = [["steps", "Track", "check"], ["info", "Extra info", "info"]];
  var extra = {};           // reminders / timeline, loaded when their tab opens

  /* "#steps" or "#info"; older links ("#requirements:12", "#documents:3", "#checklist") land on the steps, "#reminders" and "#timeline" on extra info. */
  function tabFromHash() { var h = location.hash.replace("#", "").split(":")[0]; return ["info", "overview", "reminders", "timeline"].indexOf(h) >= 0 ? "info" : "steps"; }

  function head(d) {
    var o = d.opportunity;
    var pick = others.length > 1 ? '<label class="sm-s3-pick">Choose which one:<select class="sm-select" data-pick>' + SM.opts(others.map(function (x) { return [x.id, x.title]; }), o.id) + "</select></label>" : "";
    return pick + '<section class="sm-od-hero">' + (/^[A-Z]{2}$/.test(o.country_code || "") && o.country_code !== "WW" ? '<img class="sm-od-flag" src="/static/flags/' + o.country_code.toLowerCase() + '.svg" alt="">' : "") + '<img class="sm-od-art" src="/static/img/hero-cap.svg" alt="" width="150" height="150">' +
      '<div class="sm-od-head"><h2>' + SM.esc(o.title) + '</h2><p class="sm-od-sub">' + SM.esc([o.organization, o.country, o.category_label].filter(Boolean).join(" \u00b7 ")) + "</p>" +
      '<div class="sm-od-chips"><span class="sm-od-chip">' + SM.icon("calendar") + " " + SM.esc(o.deadline_human ? o.deadline_human + " (" + SM.left(o.days_left) + ")" : "No deadline set") + "</span></div></div>" +
      '<div class="sm-od-status"><label class="sr-only" for="o-status">Status</label><select id="o-status" class="sm-select" data-status>' + SM.opts(window.SM_STATUSES, o.status) + "</select></div>" +
      '<div class="sm-od-tools"><button class="sm-od-tool" type="button" data-edit>' + SM.icon("edit") + " Edit</button>" +
      '<button class="sm-od-tool danger" type="button" data-del>' + SM.icon("trash") + " Delete</button></div></section>" +
      '<div class="sm-tabs sm-od-tabs sm-s3-tabs" role="tablist" aria-label="Screens">' + TABS.map(function (t) {
        return '<button role="tab" type="button" id="tab-' + t[0] + '" aria-selected="' + (t[0] === tab) + '" aria-controls="panel" data-tab="' + t[0] + '">' + SM.icon(t[2]) + " " + t[1] + "</button>";
      }).join("") + "</div>";
  }

  /* ---------- screen 2: a notepad of steps with ticks */
  function tickRow(done, attrs, inputAttrs, title, body, extraHtml) {
    return '<li class="sm-s3-row' + (done ? " done" : "") + '" ' + attrs + '><label class="sm-s3-tick"><input type="checkbox" ' + inputAttrs + (done ? " checked" : "") + "><b>" + title + "</b></label>" + (body || "") + (extraHtml || "") + "</li>";
  }
  function section(n, title, help, done, total, bodyHtml) {
    var ok = total > 0 && done === total;
    return '<section class="sm-card sm-s3-step' + (ok ? " ok" : "") + '"><div class="sm-s3-stephead"><span class="sm-s3-num">' + (ok ? SM.icon("check") : n) + "</span><div><h3>" + title + "</h3><p>" + help + "</p></div>" +
      (total ? '<em>' + done + " of " + total + "</em>" : "") + "</div>" + bodyHtml + "</section>";
  }
  function stepsTab(d) {
    var o = d.opportunity, a = d.assessment, byId = {};
    a.results.forEach(function (x) { byId[x.id] = x; });
    var reqDocs = d.required_documents.filter(function (r) { return r.required; });
    var p = SM.percent(a.verified, a.total, d.documents.ready, d.documents.required, o.status);

    var rules = d.requirements.length ? '<ul class="sm-s3-rows">' + d.requirements.map(function (q) {
      var x = byId[q.id] || { result: "unknown", explanation: "", basis: "" };
      var full = q.label, cut = full.indexOf(":"), short = cut > 0 && cut < 60;
      var title = SM.esc(short ? full.slice(0, cut).replace(/ \(as listed\)/, "") : "Rule"), body = SM.ruleBody((short ? full.slice(cut + 1) : full).replace(/^[\s\-\u2022]+/, ""), o.application_url);
      if (x.result === "pass" && !q.self_confirmed) return '<li class="sm-s3-row done" data-rid="' + q.id + '"><p class="sm-s3-auto">' + SM.icon("check") + " <b>" + title + "</b>: your profile shows you meet this.</p>" + body + "</li>";
      if (x.result === "fail") return '<li class="sm-s3-row bad" data-rid="' + q.id + '"><p class="sm-s3-auto">' + SM.icon("x") + " <b>" + title + "</b>: your profile says you do not meet this.</p>" + body + '<p class="sm-s3-why">' + SM.esc(x.explanation) + ' <a href="' + B + '/eligibility">Check my profile</a></p></li>';
      return tickRow(x.result === "pass", 'data-rid="' + q.id + '"', "data-selfconf", title, body, '<small>Tick if you meet this.</small>');
    }).join("") + "</ul>" : '<p class="sm-muted">No rules are saved for this one. Read them on the official page. You can also add them in Extra info.</p>';

    var docs = reqDocs.length ? '<ul class="sm-s3-rows">' + reqDocs.map(function (r) {
      var have = r.status === "have" || r.status === "uploaded";
      var file = r.status === "uploaded" || r.status === "needs_review" || r.status === "expired";
      var act = file ? '<p class="sm-s3-file">' + SM.icon("file") + " " + SM.esc(r.document_title) + (r.status === "expired" ? " (expired)" : "") + ' <button class="btn btn-ghost btn-sm" type="button" data-detach>Remove file</button></p>'
        : '<p class="sm-s3-file"><button class="btn btn-ghost btn-sm" type="button" data-rdupload>' + SM.icon("plus") + " Keep a copy here (PDF)</button></p>";
      return tickRow(have, 'data-rdid="' + r.id + '"', "data-have" + (file ? " disabled" : ""), SM.esc(r.label || r.category_label), "", act);
    }).join("") + "</ul>" : '<p class="sm-muted">No documents are listed for this one. Check the official page. You can also add them in Extra info.</p>';

    var sent = SM.applied(o.status), url = o.application_url;
    var apply = '<ul class="sm-s3-rows">' + tickRow(sent, "", "data-applied", "I have applied", "",
      (url ? '<p><a class="btn btn-primary sm-big" href="' + SM.esc(url) + '" target="_blank" rel="noopener noreferrer">Apply on the official website ' + SM.icon("external") + "</a></p>" :
        '<p><button class="btn btn-ghost sm-big" type="button" data-edit>Add the official link</button></p>') + "<small>Scholar Manager never sends your application. You do it on the official website, then tick here.</small>") + "</ul>";

    var after = '<div class="sm-s3-after">' + [["interview", "I got an interview"], ["accepted", "I was accepted"], ["rejected", "I was not selected"]].map(function (x) {
      return '<button type="button" class="sm-s3-result ' + x[0] + '" data-result="' + x[0] + '" aria-pressed="' + (o.status === x[0]) + '">' + x[1] + "</button>";
    }).join("") + "</div>";

    var next = o.status === "accepted" ? "Well done, you were accepted." : o.status === "rejected" ? "Not this time. Add another one on the Overview." :
      sent ? "You applied. Watch your email." : !a.total && !reqDocs.length ? "Read the official page, then apply." : a.unmet ? "One rule does not match your profile. Read it before you spend more time." :
      a.verified < a.total ? "Now: go through the rules in step 1." : d.documents.ready < d.documents.required ? "Now: get your documents ready (step 2)." : !sent ? "Now: apply on the official website (step 3)." : "You applied. Watch your email.";

    return '<section class="sm-card sm-s3-total"><div class="sm-s3-pct">' + p.pct + "%</div><div><h3>" + p.done + " of " + p.total + " steps done</h3>" + SM.bar(p.done, p.total, p.pct === 100 ? "green" : "") + "<p>" + next + "</p></div></section>" +
      section(1, "Can you apply?", "Read each rule. Tick the ones you meet.", a.verified, a.total, rules) +
      section(2, "Get your documents", "Tick each one you have.", d.documents.ready, d.documents.required, docs) +
      section(3, "Apply", "Open the official website and send your application.", sent ? 1 : 0, 1, apply) +
      section(4, "After you apply", "Tell us what happened.", 0, 0, after);
  }

  /* ---------- screen 3: everything else about this one, all open */
  function infoTab(d) {
    var o = d.opportunity;
    function box(title, html) { return '<section class="sm-card"><h3>' + title + "</h3>" + html + "</section>"; }
    return box("What is it?", "<p>" + (o.description ? SM.esc(o.description).replace(/\n/g, "<br>") : "No description saved.") + "</p>" +
        (o.source_url ? '<p><a class="btn btn-ghost" href="' + SM.esc(o.source_url) + '" target="_blank" rel="noopener noreferrer">Official source ' + SM.icon("external") + "</a></p>" : "")) +
      box("My notes", "<p>" + (o.notes ? SM.esc(o.notes).replace(/\n/g, "<br>") : "No notes yet.") + '</p><p><button class="btn btn-ghost" type="button" data-edit>' + SM.icon("edit") + " Edit notes and details</button></p>") +
      '<h2 class="sm-h2">Rules</h2>' + requirementsTab(d) + '<h2 class="sm-h2">Documents</h2>' + documentsTab(d) +
      '<h2 class="sm-h2">Reminders</h2>' + remindersTab() + '<h2 class="sm-h2">History</h2>' + timelineTab();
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

  var RES = { pass: ["green", SM.RESULT.pass, "check"], fail: ["red", SM.RESULT.fail, "x"], unknown: ["amber", SM.RESULT.unknown, "info"] };
  function requirementsTab(d) {
    var a = d.assessment, byId = {};
    a.results.forEach(function (x) { byId[x.id] = x; });
    var list = d.requirements.length ? '<ul class="sm-list">' + d.requirements.map(function (q) {
      var x = byId[q.id] || { result: "unknown", explanation: "", evidence: [], action: "" }, s = RES[x.result];
      return '<li class="sm-req ' + s[0] + '" data-rid="' + q.id + '"><div class="sm-req-top"><span class="sm-badge ' + s[0] + '">' + SM.icon(s[2]) + " " + s[1] + "</span><b>" + SM.esc(q.label) + '</b><span class="sm-muted sm-small">' + SM.esc(q.kind_label) + "</span></div>" +
        '<dl class="sm-dl sm-req-dl"><dt>Your information</dt><dd>' + SM.esc(x.student || "Not in your profile") + "</dd><dt>Result</dt><dd><b>" + s[1] + "</b> &middot; " + SM.esc(x.basis_label || "") + "</dd></dl>" +
        "<p>" + SM.esc(x.explanation) + "</p>" + (x.evidence.length > 1 ? '<ul class="sm-bullets">' + x.evidence.slice(1).map(function (e) { return "<li>" + SM.esc(e) + "</li>"; }).join("") + "</ul>" : "") +
        (x.result !== "pass" && x.action ? '<p class="sm-next"><b>Next step:</b> ' + SM.esc(x.action) + "</p>" : "") +
        '<div class="sm-actions">' + (x.result !== "pass" || q.self_confirmed ? '<label class="sm-check"><input type="checkbox" data-selfconf ' + (q.self_confirmed ? "checked" : "") + "> <span>I confirm I meet this requirement (I checked it myself)</span></label>" : "") +
        '<button class="sm-iconbtn" type="button" data-redit aria-label="Edit requirement">' + SM.icon("edit") + '</button><button class="sm-iconbtn danger" type="button" data-rdel aria-label="Delete requirement">' + SM.icon("trash") + "</button></div></li>";
    }).join("") + "</ul>" : SM.empty("shield", "No requirements yet", "Paste the official requirements text and review what is found, or add them one by one. Scholar Manager checks each against your profile and never makes any up.", '<button class="btn btn-primary" type="button" data-extract>Paste official text</button>');
    var top = '<section class="sm-card sm-elig"><div>' + SM.ring(a.verified, a.total, SM.eligClass(a.overall), "met") + '</div><div><h3>' + SM.esc(a.overall_label) + "</h3><p>" + SM.esc(a.explanation) + "</p>" +
      '<p class="sm-small sm-muted">' + a.verified + " Meets Requirement, " + a.unmet + " Does Not Meet, " + a.unverified + ' Needs Confirmation. <button class="sm-link" type="button" data-how>How is this decided?</button></p></div></section>';
    return top + '<div class="sm-toolbar"><button class="btn btn-primary" type="button" data-extract>' + SM.icon("bulb") + " Paste official text</button>" + '<button class="btn btn-ghost" type="button" data-radd>' + SM.icon("plus") + " Add one by hand</button>" +
      '<label class="sm-check"><input type="checkbox" data-complete ' + (a.requirements_complete ? "checked" : "") + '> <span>This is the complete requirement list from the official page</span></label>' +
      '<a class="btn btn-ghost" href="' + B + '/eligibility">Update my profile</a></div>' + list +
      (a.recommendations.length ? '<section class="sm-card"><h3>Recommended next steps</h3><ul class="sm-bullets">' + a.recommendations.map(function (x) { return "<li>" + SM.esc(x) + "</li>"; }).join("") + "</ul></section>" : "") +
      '<p class="sm-disclaimer">' + SM.esc(d.disclaimer) + "</p>";
  }

  function documentsTab(d) {
    var rows = d.required_documents.length ? '<ul class="sm-list">' + d.required_documents.map(function (r) {
      var cls = { missing: "red", available: "amber", uploaded: "", needs_review: "amber", expired: "red" }[r.status];
      var attach = r.document_id ? "<span>" + SM.icon("file") + " " + SM.esc(r.document_title) + "</span>" : "";
      var sug = r.status === "available" && r.suggestions.length ? '<small class="sm-suggest">Suggested from your vault: <b>' + SM.esc(r.suggestions[0].title) + '</b> <button class="btn btn-primary btn-sm" type="button" data-use="' + r.suggestions[0].id + '">Use this document</button></small>' : "";
      var pick = r.suggestions.length ? '<select class="sm-select" data-attach aria-label="Attach a document for ' + SM.esc(r.label) + '"><option value="">Attach from vault…</option>' + r.suggestions.map(function (s) { return '<option value="' + s.id + '">' + SM.esc(s.title) + "</option>"; }).join("") + "</select>" : "";
      return '<li class="sm-row" data-rdid="' + r.id + '"><div><b>' + SM.esc(r.label || r.category_label) + "</b><small>" + SM.esc(r.category_label) + (r.required ? "" : " · optional") + " " + attach + "</small>" + sug + '</div><div class="sm-actions">' + SM.badge(r.status_label, cls) +
        (r.status === "uploaded" || r.status === "needs_review" ? '<button class="btn btn-ghost btn-sm" type="button" data-review="' + (r.review_state === "needs_review" ? "ok" : "needs_review") + '">' + (r.review_state === "needs_review" ? "Mark reviewed" : "Needs review") + "</button>" : "") +
        ((r.status === "missing" || r.status === "available" || r.status === "expired" || r.status === "have") ? '<button class="btn btn-primary btn-sm" type="button" data-rdupload>Upload</button>' : "") +
        pick + (r.document_id ? '<button class="btn btn-ghost btn-sm" type="button" data-detach>Detach</button>' : "") +
        '<button class="sm-iconbtn danger" type="button" data-rddel aria-label="Remove from this opportunity">' + SM.icon("trash") + "</button></div></li>";
    }).join("") + "</ul>" : SM.empty("file", "No documents listed", "Add the documents this opportunity asks for. Matching files in your vault can be attached with one click.");
    var note = d.documents.suggested ? '<p class="sm-note">' + d.documents.suggested + " required document" + (d.documents.suggested === 1 ? " has" : "s have") + " a file of the same type in your vault. <b>Nothing is attached until you choose.</b> Scholar Manager does not read your files, so check that each one is the right document.</p>" : "";
    return note + '<div class="sm-toolbar"><button class="btn btn-primary" type="button" data-rdadd>' + SM.icon("plus") + ' Add required document</button><a class="btn btn-ghost" href="' + B + '/documents">Open Documents Vault</a></div>' + rows;
  }

  function checklistTab(d) {
    var t = d.tasks;
    return '<div class="sm-toolbar"><button class="btn btn-primary" type="button" data-tadd>' + SM.icon("plus") + " Add task</button><span class=\"sm-muted\">" + d.progress.done + " of " + d.progress.total + " done</span></div>" + SM.bar(d.progress.done, d.progress.total) +
      (t.length ? '<ul class="sm-list">' + t.map(function (x) { return SM.step(x, "data-tdone ");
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

  /* ---------- paste the official text: suggestions the student reviews, edits and confirms */
  function kindLabel(k) { var m = (D.kinds || []).filter(function (x) { return x[0] === k; })[0]; return m ? m[1] : k; }
  function fillValue(kind, form, v) {
    if (!v) return;
    if (kind === "min_grade" && v.scale && form.scale) form.scale.value = v.scale;
    if ((kind === "nationality" || kind === "country") && form.mode) { form.mode.value = v.mode || "allow"; Array.prototype.forEach.call(form.countries.options, function (o) { o.selected = (v.countries || []).indexOf(o.value) >= 0; }); }
    if (kind === "experience" && form.type) form.type.value = v.type || "work";
  }
  function extractDialog() {
    var text = data.opportunity.requirements_text || "";
    SM.dialog('<h2 id="sm-dialog-title">Paste the official requirements</h2><p class="sm-muted sm-small">Copy the eligibility text from the official page. Scholar Manager suggests requirements from it, and <b>you review, edit and confirm</b> before anything is saved. Only the pasted text is sent to be read: nothing from your profile or records.</p>' +
      '<form class="sm-form" novalidate><label for="x-text">Official text</label><textarea id="x-text" name="text" rows="9" maxlength="8000" required>' + SM.esc(text) + '</textarea><p class="sm-hint">Up to 8,000 characters. A copy stays with this opportunity as your reference.</p>' +
      '<div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">Find requirements</button></div></form>', function (b) {
      var form = b.querySelector("form");
      SM.submit(form, function (f) { return SM.post("opportunities/" + oid + "/extract", { text: f.text }); }, function (r) { review(b, r); });
    });
  }
  function review(b, r) {
    var items = r.items || [], docs = r.documents || [];
    var rows = items.map(function (it, i) {
      var vf = it.kind === "other" ? "" : '<form class="sm-form sm-xvalue" data-xv>' + reqValueForm(it.kind, it.value).replace(/ id="r-/g, ' id="x' + i + '-r-').replace(/ for="r-/g, ' for="x' + i + '-r-') + "</form>";
      return '<li class="sm-xrow" data-i="' + i + '"><label class="sm-check"><input type="checkbox" data-pick ' + (it.confidence === "found" ? "checked" : "") + '> <span><b>' + SM.esc(kindLabel(it.kind)) + "</b> " +
        (it.confidence === "found" ? SM.badge("Found in the text", "green") : SM.badge("Uncertain: please check", "amber")) + "</span></label>" +
        '<p class="sm-quote">From your text: &ldquo;' + SM.esc(it.quote) + "&rdquo;</p>" + vf +
        '<label for="x' + i + '-label">Requirement as it will be saved</label><input id="x' + i + '-label" class="sm-input" data-xl maxlength="300" value="' + SM.esc(it.label) + '"></li>';
    }).join("");
    var drows = docs.map(function (d, i) {
      return '<li><label class="sm-check"><input type="checkbox" data-dpick="' + SM.esc(d.category) + '" checked> <span><b>' + SM.esc(d.label) + '</b></span></label><p class="sm-quote">From your text: &ldquo;' + SM.esc(d.quote) + "&rdquo;</p></li>";
    }).join("");
    b.innerHTML = '<h2 id="sm-dialog-title">Review what was found</h2>' + (r.notice ? '<p class="sm-note amber">' + SM.esc(r.notice) + "</p>" : "") +
      '<p class="sm-muted sm-small">' + (r.method === "ai" ? "Read by the AI extractor." : "Found by simple pattern matching.") + " Tick what is correct, fix anything that is wrong, then save. <b>Nothing is marked as met</b>: each requirement is checked against your profile afterwards.</p>" +
      (items.length ? '<ul class="sm-list sm-xlist">' + rows + "</ul>" : '<p class="sm-muted">No requirement could be found in this text. You can add them by hand.</p>') +
      (docs.length ? "<h3>Documents the text mentions</h3><p class=\"sm-hint\">Saved as required documents for this opportunity.</p><ul class=\"sm-list\">" + drows + "</ul>" : "") +
      '<p class="sm-error" data-xerr hidden></p><div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="button" data-xsave>Save the ticked ones</button></div>';
    SM.paint(b);
    b.querySelectorAll("[data-xv]").forEach(function (f) { f.addEventListener("submit", function (e) { e.preventDefault(); }); });
    items.forEach(function (it, i) { var f = b.querySelector('[data-i="' + i + '"] [data-xv]'); if (f) fillValue(it.kind, f, it.value); });
    b.querySelector("[data-xsave]").addEventListener("click", function (ev) {
      var btn = ev.currentTarget, err = b.querySelector("[data-xerr]"), reqs = [];
      b.querySelectorAll(".sm-xrow").forEach(function (li) {
        if (!li.querySelector("[data-pick]").checked) return;
        var it = items[+li.getAttribute("data-i")], vf = li.querySelector("[data-xv]");
        reqs.push({ kind: it.kind, label: li.querySelector("[data-xl]").value, value: vf ? readValue(it.kind, vf) : {} });
      });
      var cats = Array.prototype.map.call(b.querySelectorAll("[data-dpick]:checked"), function (x) { return x.getAttribute("data-dpick"); });
      if (!reqs.length && !cats.length) { err.textContent = "Tick at least one item, or close this window."; err.hidden = false; return; }
      btn.disabled = true; err.hidden = true;
      SM.post("opportunities/" + oid + "/extract/confirm", { text: r.text, requirements: reqs, documents: cats }).then(function (res) {
        SM.closeDialog();
        SM.toast("Saved " + res.saved + " requirement" + (res.saved === 1 ? "" : "s") + (res.documents_added ? " and " + res.documents_added + " document" + (res.documents_added === 1 ? "" : "s") : "") + (res.skipped ? " (" + res.skipped + " already existed)" : "") + ". Check each against your profile below.", "success");
        if (res.errors && res.errors.length) SM.toast(res.errors[0], "error");
        load(res.detail); loadExtra();
      }).catch(function (e) { btn.disabled = false; err.textContent = e.message; err.hidden = false; });
    });
  }
  function howDialog() {
    SM.dialog('<h2 id="sm-dialog-title">How is this decided?</h2><ul class="sm-bullets"><li><b>Meets Requirement</b>: your profile shows you meet it (or you confirmed it yourself, and that is stated).</li>' +
      '<li><b>Does Not Meet</b>: your profile clearly shows you do not meet a stated requirement.</li><li><b>Needs Confirmation</b>: your profile does not have the information, or the check is not safe to do automatically. Missing information is never treated as a failure, and an unknown is never treated as a success.</li></ul>' +
      '<p>The overall line is <b>Meets all requirements</b> only when every requirement is met from your profile and you marked the list complete. Otherwise it is an <b>estimate</b>. Scholar Manager never guarantees acceptance: the provider decides.</p><div class="sm-dialog-foot"><button class="btn btn-primary" type="button" data-close>Got it</button></div>');
  }

  var BODY = { steps: stepsTab, info: infoTab };

  /* The menu and the top title say which of the two screens is open, and choosing one brings its content up into view. */
  function mark() {
    var label = tab === "info" ? "Extra info" : "Track", h1 = document.querySelector(".sm h1");
    if (h1) h1.textContent = label;
    Array.prototype.forEach.call(document.querySelectorAll(".sm-nav a, .sm-tabbar a"), function (a) {
      var href = a.getAttribute("href");
      if (href === B + "/info") a[tab === "info" ? "setAttribute" : "removeAttribute"]("aria-current", "page");
      if (href === B + "/track") a[tab === "steps" ? "setAttribute" : "removeAttribute"]("aria-current", "page");
    });
  }
  function reveal() { var t = root.querySelector(".sm-s3-tabs"); if (t) t.scrollIntoView({ block: "start" }); }

  function draw() {
    SM.render(root, head(data) + '<div id="panel" role="tabpanel" aria-labelledby="tab-' + tab + '" tabindex="0">' + BODY[tab](data) + "</div>");
    mark();
    document.title = data.opportunity.title + " | Scholar Manager";
    focusFromHash();
  }
  /* "#requirements:12" or "#documents:3" comes from a checklist button: scroll to that one row and mark it. */
  var focused = "";
  function focusFromHash() {
    var p = location.hash.replace("#", "").split(":");
    if (tab !== "steps" || !/^\d+$/.test(p[1] || "") || focused === location.hash) return;
    var el = root.querySelector((p[0] === "documents" ? '[data-rdid="' : '[data-rid="') + p[1] + '"]');
    if (!el) return;
    focused = location.hash;
    el.classList.add("sm-focus");
    el.scrollIntoView({ block: "center" });
  }
  function load(d) {
    if (d && d.opportunity) { data = d; draw(); return; }
    SM.get("opportunities/" + oid).then(function (x) { var first = !data; data = x; draw(); if (first && location.hash === "#info") reveal(); loadExtra(); }).catch(function (e) { SM.render(root, e.status === 404 ? SM.empty("search", "Opportunity not found", "It may have been deleted.", '<a class="btn btn-primary" href="' + B + '">Back to Overview</a>') : SM.errorBox(e.message)); });
  }
  function loadExtra() {
    SM.get("reminders?opportunity_id=" + oid).then(function (r) { extra.reminders = r.reminders; if (tab === "info") draw(); });
    SM.get("activity?opportunity_id=" + oid).then(function (r) { extra.events = r.events; if (tab === "info") draw(); });
  }
  SM.reload = function () { load(); };

  /* Upload straight from a missing-document row: the file goes into the vault under the right category and is attached to this requirement. */
  function uploadFor(rid, label, category) {
    SM.dialog('<h2 id="sm-dialog-title">Upload: ' + SM.esc(label) + '</h2><form class="sm-form" novalidate><label for="ru-file">File <span class="sm-opt">(PDF, PNG, JPG or Word .docx, up to 5 MB)</span></label><input id="ru-file" name="file" type="file" accept=".pdf,.png,.jpg,.jpeg,.docx" required>' +
      '<label for="ru-title">Name</label><input id="ru-title" name="title" maxlength="120" required value="' + SM.esc(label) + '"><input type="hidden" name="category" value="' + SM.esc(category) + '">' +
      '<label for="ru-exp">Expiry date <span class="sm-opt">(optional)</span></label><input id="ru-exp" name="expiry_date" type="date">' +
      '<div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">Upload and attach</button></div></form>', function (b) {
      var f = b.querySelector("form");
      SM.submit(f, function () {
        var fd = new FormData(); ["title", "category", "expiry_date"].forEach(function (k) { fd.append(k, f[k].value); }); if (f.file.files[0]) fd.append("file", f.file.files[0]);
        return SM.api("POST", "documents", fd).then(function (r) { return SM.patch("required-documents/" + rid, { document_id: r.id }); });
      }, function (r) { SM.closeDialog(); SM.toast("Uploaded and attached. Check that it is the right file.", "success"); load(r); loadExtra(); });
    });
  }
  function mut(p) { return p.then(function (r) { load(r); loadExtra(); return r; }).catch(SM.fail); }

  root.addEventListener("click", function (e) {
    var t = e.target.closest("button, [data-tab]"); if (!t) return;
    var li;
    if (t.hasAttribute("data-tab")) { tab = t.getAttribute("data-tab"); history.replaceState(null, "", "#" + tab); draw(); reveal(); return; }
    if (t.hasAttribute("data-edit")) return SM.oppDialog(data.opportunity, function (r) { load(r); }, countriesHtml);
    if (t.hasAttribute("data-del")) return SM.deleteOpp(data.opportunity, function () { window.location = B; });
    if (t.hasAttribute("data-radd")) return reqDialog(null);
    if (t.hasAttribute("data-extract")) return extractDialog();
    if (t.hasAttribute("data-how")) return howDialog();
    if (t.hasAttribute("data-status-help")) return SM.statusHelp();
    if (t.hasAttribute("data-result")) return mut(SM.post("opportunities/" + oid + "/status", { status: t.getAttribute("data-result") }));
    if (t.hasAttribute("data-markready")) return mut(SM.post("opportunities/" + oid + "/status", { status: "ready_to_apply" }).then(function (r) { SM.toast("Marked as Ready to Apply. Apply on the official website, then set it to Applied.", "success"); return r; }));
    if ((li = t.closest("[data-rid]"))) {
      var q = data.requirements.filter(function (x) { return x.id === +li.getAttribute("data-rid"); })[0];
      if (t.hasAttribute("data-redit")) return reqDialog(q);
      if (t.hasAttribute("data-rdel")) return SM.confirm({ title: "Delete this requirement?", text: q.label, ok: "Delete", danger: true }).then(function (y) { if (y) mut(SM.del("requirements/" + q.id)); });
    }
    if (t.hasAttribute("data-rdadd")) return reqDocDialog();
    if ((li = t.closest("[data-rdid]"))) {
      var id = li.getAttribute("data-rdid");
      if (t.hasAttribute("data-use")) return mut(SM.patch("required-documents/" + id, { document_id: +t.getAttribute("data-use") }).then(function (r) { SM.toast("Attached. Check that it is the right file.", "success"); return r; }));
      if (t.hasAttribute("data-rdupload")) return uploadFor(id, li.querySelector("b").textContent, (data.required_documents.filter(function (x) { return String(x.id) === id; })[0] || {}).category || "other");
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
    if (t.matches("[data-pick]") && !t.closest("[data-rid], [data-rdid]")) { window.location = B + "/opportunities/" + t.value + "#" + tab; return; }
    if (t.matches("[data-have]")) return mut(SM.patch("required-documents/" + t.closest("[data-rdid]").getAttribute("data-rdid"), { review_state: t.checked ? "ok" : "pending" }));
    if (t.matches("[data-applied]")) return mut(SM.post("opportunities/" + oid + "/status", { status: t.checked ? "submitted" : "in_progress" }));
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

  window.addEventListener("hashchange", function () { tab = tabFromHash(); if (data) { draw(); if (tab === "info") reveal(); } });
  tab = tabFromHash();
  SM.get("opportunities?sort=deadline").then(function (d) { window.SM_STATUSES = d.statuses; window.SM_CATEGORIES = d.categories; others = d.opportunities; load(); }).catch(function () { window.SM_STATUSES = []; load(); });
})();
