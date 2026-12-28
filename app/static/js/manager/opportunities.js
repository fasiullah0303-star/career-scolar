/* My Opportunities: list, search/filter/sort, add, edit, delete (with confirmation), change status, import from the public listings.
   The add/edit dialog (SM.oppDialog) is shared with the opportunity page. */
(function () {
  "use strict";
  var B = "/scholar-manager";
  var countriesTpl = document.querySelector("template[data-sm-countries]");
  var docsTpl = document.querySelector("template[data-sm-docs]");

  /* ---------- the add / edit dialog */
  SM.oppDialog = function (o, saved, countriesHtml) {
    var editing = !!o, v = o || {};
    var tzs = (window.Intl && Intl.supportedValuesOf) ? Intl.supportedValuesOf("timeZone") : [];
    var html = '<h2 id="sm-dialog-title">' + (editing ? "Edit opportunity" : "Add an opportunity") + '</h2><form class="sm-form" novalidate>' +
      '<label for="f-title">Title</label><input id="f-title" name="title" maxlength="160" required value="' + SM.esc(v.title || "") + '" placeholder="e.g. DAAD Master\'s Scholarship">' +
      '<label for="f-org">Organization or university <span class="sm-opt">(optional)</span></label><input id="f-org" name="organization" maxlength="160" value="' + SM.esc(v.organization || "") + '">' +
      '<div class="sm-row2"><div><label for="f-cat">Type</label><select id="f-cat" name="category">' + SM.opts(window.SM_CATEGORIES, v.category || "scholarship") + "</select></div>" +
      '<div><label for="f-country">Country <span class="sm-opt">(optional)</span></label><select id="f-country" name="country_code"><option value="">Not set</option>' + (countriesHtml || "") + "</select></div></div>" +
      '<label for="f-url">Official application link <span class="sm-opt">(optional)</span></label><input id="f-url" name="application_url" type="url" maxlength="600" value="' + SM.esc(v.application_url || "") + '" placeholder="https://">' +
      '<div class="sm-row2"><div><label for="f-dl">Deadline <span class="sm-opt">(optional)</span></label><input id="f-dl" name="deadline_date" type="date" value="' + SM.esc(v.deadline_date || "") + '"></div>' +
      '<div><label for="f-time">Time <span class="sm-opt">(optional)</span></label><input id="f-time" name="deadline_time" type="time" value="' + SM.esc(v.deadline_time || "") + '"></div></div>' +
      '<div data-tz ' + (v.deadline_time ? "" : "hidden") + '><label for="f-tz">Time zone of the deadline</label><input id="f-tz" name="deadline_tz" list="sm-tzs" value="' + SM.esc(v.deadline_tz || "") + '" placeholder="e.g. Europe/Berlin"><datalist id="sm-tzs">' +
      tzs.map(function (z) { return '<option value="' + z + '">'; }).join("") + '</datalist><p class="sm-hint">Without a time, the deadline counts to the end of that day.</p></div>' +
      (editing ? "" : '<fieldset class="sm-field"><legend class="sm-opt">Documents it asks for <span class="sm-opt">(you can change this later)</span></legend>' + (docsTpl ? docsTpl.innerHTML : "") + "</fieldset>") +
      '<label for="f-notes">Notes <span class="sm-opt">(optional)</span></label><textarea id="f-notes" name="notes" maxlength="4000">' + SM.esc(v.notes || "") + "</textarea>" +
      '<div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">' + (editing ? "Save changes" : "Add opportunity") + "</button></div></form>";
    SM.dialog(html, function (b) {
      var f = b.querySelector("form"), time = f.querySelector("[name=deadline_time]");
      time.addEventListener("input", function () { f.querySelector("[data-tz]").hidden = !time.value; });
      SM.submit(f, function (d) {
        var body = { title: d.title, organization: d.organization, category: d.category, country_code: d.country_code, application_url: d.application_url,
          deadline_date: d.deadline_date, deadline_time: d.deadline_time, deadline_tz: d.deadline_tz, notes: d.notes };
        if (!editing) body.required_documents = Object.keys(d).filter(function (k) { return k.indexOf("doc_") === 0 && d[k]; }).map(function (k) { return k.slice(4); });
        return editing ? SM.patch("opportunities/" + o.id, body) : SM.post("opportunities", body);
      }, function (r) { SM.closeDialog(); SM.toast(editing ? "Changes saved." : "Opportunity added.", "success"); saved(r); });
    });
    var c = document.querySelector("#f-country");
    if (c && v.country_code) c.value = v.country_code;
  };

  SM.deleteOpp = function (o, done) {
    SM.confirm({ title: "Delete this opportunity?", text: "\"" + o.title + "\" and its requirements, tasks, reminders and history will be deleted. Documents in your vault are kept. This cannot be undone.", ok: "Delete", danger: true }).then(function (yes) {
      if (!yes) return;
      SM.del("opportunities/" + o.id + "?confirm=yes").then(function () { SM.toast("Opportunity deleted.", "success"); done(); }).catch(SM.fail);
    });
  };

  SM.importDialog = importDialog;                      // used by the overview screen too
  var list = document.querySelector("[data-sm-opps]");
  if (!list) return;                                   // the opportunity page only needs the helpers above

  var f = {}, all = [], total = 0;
  document.querySelectorAll("[data-f]").forEach(function (el) { f[el.getAttribute("data-f")] = el; });
  var urlStatus = SM.qs("status"), urlReady = SM.qs("readiness"), urlDeadline = SM.qs("deadline");
  if (urlStatus) f.status.value = urlStatus;

  /* An imported listing may not state everything: say exactly which details are still empty (never guessed). */
  function missingNote(o) {
    if (!o.source_opportunity_id) return "";
    var m = []; if (!o.deadline_date) m.push("deadline"); if (!o.application_url) m.push("application link"); if (!o.country_code) m.push("country"); if (!o.eligibility.total) m.push("requirements");
    return m.length ? '<p class="sm-hint sm-small">Still to add: ' + m.join(", ") + ".</p>" : "";
  }
  function card(o) {
    var soon = o.deadline_human && o.days_left != null && o.days_left <= 30;
    var meta = [o.organization, o.country].filter(Boolean).map(SM.esc).join(" \u00b7 ");
    var needReq = !o.eligibility.total;
    return '<article class="sm-opp sm-opp2" data-id="' + o.id + '">' +
      '<div class="sm-opp2-main"><span class="sm-opp2-ico" aria-hidden="true">' + SM.icon("cap") + '</span><div><h3><a href="' + B + "/opportunities/" + o.id + '">' + SM.esc(o.title) + "</a></h3>" +
      (meta ? '<p class="sm-opp2-meta">' + SM.icon("pin") + " " + meta + "</p>" : "") +
      '<p class="sm-opp2-date' + (soon ? " soon" : "") + '">' + SM.icon("calendar") + " " + (o.deadline_human ? SM.esc(o.deadline_human) + " (" + SM.left(o.days_left) + ")" : "No deadline set") + "</p>" +
      missingNote(o) + "</div></div>" +
      '<div class="sm-opp2-stats"><div class="sm-pstat"><b>Tasks Completed</b><span>' + o.progress.done + " of " + o.progress.total + "</span>" + SM.bar(o.progress.done, o.progress.total) +
      '<small>' + (o.documents.required ? o.documents.ready + " of " + o.documents.required + " documents uploaded" : "No documents listed") + "</small></div>" +
      '<div class="sm-pstat"><b>Eligibility Requirements</b><span>' + o.eligibility.verified + " of " + o.eligibility.total + "</span>" + SM.bar(o.eligibility.verified, o.eligibility.total, "green") +
      "<small>" + (needReq ? "None added yet" : "met") + "</small></div></div>" +
      '<div class="sm-opp2-side"><select class="sm-select" data-status aria-label="Status of ' + SM.esc(o.title) + '">' + SM.opts(window.SM_STATUSES, o.status) + "</select>" +
      '<div class="sm-opp2-ed"><button class="sm-tilebtn" type="button" data-edit aria-label="Edit ' + SM.esc(o.title) + '">' + SM.icon("edit") + "<span>Edit</span></button>" +
      '<button class="sm-tilebtn danger" type="button" data-del aria-label="Delete ' + SM.esc(o.title) + '">' + SM.icon("trash") + "<span>Delete</span></button></div></div>" +
      '<div class="sm-opp2-act">' +
      (o.application_url ? '<a class="btn btn-primary sm-big" href="' + SM.esc(o.application_url) + '" target="_blank" rel="noopener noreferrer">' + SM.icon("external") + " Start Application</a>" : "") +
      '<a class="btn btn-ghost sm-big" href="' + B + "/opportunities/" + o.id + '#checklist">' + SM.icon("plus") + " Add Your Tasks</a>" +
      (needReq ? '<a class="btn btn-ghost sm-big" href="' + B + "/opportunities/" + o.id + '#requirements">' + SM.icon("shield") + " Add requirements</a>" : "") +
      "</div></article>";
  }

  function show() {
    var rows = all.filter(function (o) {
      if (urlReady && o.readiness !== urlReady) return false;
      if (urlDeadline && !(o.days_left != null && o.days_left >= 0 && o.days_left <= +urlDeadline && ["not_started", "in_progress", "ready_to_apply"].indexOf(o.status) >= 0)) return false;
      return true;
    });
    var note = document.querySelector("[data-filter-note]");
    note.hidden = !(urlReady || urlDeadline);
    if (!note.hidden) note.innerHTML = "Showing " + (urlReady ? "applications that are Ready to Apply" : "deadlines in the next " + urlDeadline + " days") + ' &middot; <a href="' + B + '/opportunities">Show all</a>';
    if (!rows.length) {
      var filtered = f.q.value || f.status.value || f.category.value || urlReady || urlDeadline;
      SM.render(list, filtered ? SM.empty("search", "No opportunities match", "Try a different search or clear the filters.") :
        SM.empty("briefcase", "Add your first opportunity", "Track a scholarship, research internship or university job. Add its requirements and required documents and Scholar Manager shows what is missing.",
          '<button class="btn btn-primary sm-big" type="button" data-add>' + SM.icon("plus") + " Add opportunity</button> " +
          '<button class="btn btn-ghost sm-big" type="button" data-import>' + SM.icon("search") + " Choose from Scholar Career</button>"));
      return;
    }
    SM.render(list, '<div class="sm-list">' + rows.map(card).join("") + "</div>");
  }

  function load() {
    SM.render(list, SM.skeleton(3));
    var q = new URLSearchParams({ q: f.q.value, status: f.status.value, category: f.category.value, sort: f.sort.value });
    SM.get("opportunities?" + q).then(function (d) {
      window.SM_STATUSES = d.statuses; window.SM_CATEGORIES = d.categories; all = d.opportunities; total = d.total; show();
    }).catch(function (e) { SM.render(list, SM.errorBox(e.message)); });
  }
  SM.reload = load;
  var again = SM.debounce(load, 250);
  f.q.addEventListener("input", again);
  ["status", "category", "sort"].forEach(function (k) { f[k].addEventListener("change", load); });

  function add() { SM.oppDialog(null, function (r) { window.location = B + "/opportunities/" + r.id; }, countriesTpl.innerHTML); }
  document.addEventListener("click", function (e) {
    if (e.target.closest("[data-add]")) return add();
    if (e.target.closest("[data-import-saved]")) return importSaved(e.target.closest("[data-import-saved]"));
    if (e.target.closest("[data-import]")) return importDialog();
    if (e.target.closest("[data-status-help]")) return SM.statusHelp();
    var art = e.target.closest(".sm-opp"); if (!art) return;
    var o = all.filter(function (x) { return x.id === +art.getAttribute("data-id"); })[0];
    if (e.target.closest("[data-edit]")) SM.oppDialog(o, load, countriesTpl.innerHTML);
    if (e.target.closest("[data-del]")) SM.deleteOpp(o, load);
  });
  list.addEventListener("change", function (e) {
    var sel = e.target.closest("[data-status]"); if (!sel) return;
    var o = all.filter(function (x) { return x.id === +sel.closest(".sm-opp").getAttribute("data-id"); })[0];
    SM.post("opportunities/" + o.id + "/status", { status: sel.value }).then(function () { SM.toast("Status updated to " + sel.options[sel.selectedIndex].text + ".", "success"); load(); }).catch(function (err) { SM.fail(err); load(); });
  });

  /* ---------- one save list: what the student saved on the public site can be copied in one step (listings already added are skipped by the server) */
  function savedIds() { try { var v = JSON.parse(localStorage.getItem("cs_saved")); return Array.isArray(v) ? v.filter(function (x) { return typeof x === "number"; }) : []; } catch (e) { return []; } }
  (function showSaved() { var b = document.querySelector("[data-import-saved]"), n = savedIds().length; if (b && n) { b.hidden = false; b.querySelector("[data-saved-n]").textContent = String(n); } })();
  function importSaved(btn) {
    var ids = savedIds(), made = 0, had = 0, failed = 0;
    if (!ids.length) return;
    btn.disabled = true;
    ids.reduce(function (chain, id) {
      return chain.then(function () { return SM.post("opportunities/import", { listing_id: id }).then(function (r) { if (r.created) made++; else had++; }, function () { failed++; }); });
    }, Promise.resolve()).then(function () {
      btn.disabled = false;
      SM.toast("Imported " + made + (had ? ", " + had + " already in your workspace" : "") + (failed ? ", " + failed + " could not be imported (closed or removed)" : "") + ".");
      load();
    });
  }

  /* ---------- optional import from the public Scholar Career listings */
  function importDialog() {
    SM.dialog('<h2 id="sm-dialog-title">Import from Scholar Career</h2><p class="sm-muted sm-small">Search the listings and copy one into your workspace. Only what the listing states is copied; you can edit everything afterwards. Adding your own opportunity by hand always works too.</p>' +
      '<input class="sm-input" type="search" data-q placeholder="Search listings by title or organization" aria-label="Search listings" maxlength="80"><div data-results aria-live="polite"></div>' +
      '<div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Close</button></div>', function (b) {
      var res = b.querySelector("[data-results]"), q = b.querySelector("[data-q]");
      var run = SM.debounce(function () {
        if (q.value.trim().length < 2) { res.innerHTML = ""; return; }
        SM.get("listings/search?q=" + encodeURIComponent(q.value.trim())).then(function (d) {
          res.innerHTML = d.results.length ? '<ul class="sm-list">' + d.results.map(function (r) {
            return '<li class="sm-row"><div><b>' + SM.esc(r.title) + "</b><small>" + SM.esc([r.organization, r.country, r.deadline_date ? "Deadline " + SM.date(r.deadline_date) : ""].filter(Boolean).join(" · ")) + '</small></div><button class="btn btn-primary btn-sm" type="button" data-imp="' + r.id + '">Import</button></li>';
          }).join("") + "</ul>" : '<p class="sm-muted">No listing matches that search.</p>';
        }).catch(function (e) { res.innerHTML = '<p class="sm-error">' + SM.esc(e.message) + "</p>"; });
      }, 300);
      q.addEventListener("input", run);
      res.addEventListener("click", function (e) {
        var btn = e.target.closest("[data-imp]"); if (!btn) return;
        btn.disabled = true;
        SM.post("opportunities/import", { listing_id: +btn.getAttribute("data-imp") }).then(function (r) { if (!r.created) SM.toast("This listing is already in your workspace. Opening it."); window.location = B + "/opportunities/" + r.id; }).catch(function (err) { btn.disabled = false; SM.fail(err); });
      });
    });
  }

  if (SM.qs("new") === "1") { SM.get("opportunities").then(function (d) { window.SM_STATUSES = d.statuses; window.SM_CATEGORIES = d.categories; add(); }); }
  load();
})();
