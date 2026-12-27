/* Scholar Manager: shared helpers. Everything a page needs: API calls with CSRF, safe HTML building, dialogs, toasts, progress painting.
   No inline styles are ever written into HTML (the site CSP forbids them): widths are applied here, after rendering, from data-pct attributes. */
(function () {
  "use strict";
  var SM = window.SM = {};
  var csrf = document.body.getAttribute("data-csrf") || "";
  var API = "/scholar-manager/api";
  SM.API = API;

  /* ---------- text and dates */
  var ENT = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
  SM.esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return ENT[c]; }); };
  SM.date = function (iso) {
    if (!iso) return "";
    var d = new Date(iso.length === 10 ? iso + "T00:00:00" : iso);
    return isNaN(d) ? "" : d.toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });
  };
  SM.dateTime = function (iso) {
    var d = new Date(iso);
    return isNaN(d) ? "" : d.toLocaleString(undefined, { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
  };
  SM.left = function (days) {
    if (days == null) return "";
    if (days < 0) return Math.abs(days) + (days === -1 ? " day" : " days") + " ago";
    if (days === 0) return "today";
    return "in " + days + (days === 1 ? " day" : " days");
  };
  SM.size = function (b) { if (!b) return "0 KB"; return b > 1048576 ? (b / 1048576).toFixed(1).replace(/\.0$/, "") + " MB" : Math.max(1, Math.round(b / 1024)) + " KB"; };
  SM.today = function () { var d = new Date(); return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); };

  /* ---------- one checklist step: plain heading, the listing's own wording in full, and a button that goes to the place where it is done */
  function stepText(t) {
    var key = t.auto_key || "", org = t.organization ? " (" + t.organization + ")" : "";
    if (key.indexOf("req:") === 0) {
      var full = t.detail || t.title.replace(/^Verify: /, ""), cut = full.indexOf(":");
      if (cut > 0 && cut < 60) return { head: "Check: " + full.slice(0, cut).replace(/ \(as listed\)/, ""), body: full.slice(cut + 1).replace(/^[\s\-\u2022]+/, "") };
      return { head: "Check this rule", body: full };
    }
    if (key === "form" || key === "submit" || key === "review_final") return { head: t.title + org, body: "" };
    return { head: t.title, body: "" };
  }
  /* A rule written as "- one - two" is shown as separate points. A copy that was cut short says so and links to the full rules. */
  function stepBody(text, url) {
    if (!text) return "";
    var parts = text.split(/(?:^|\s)[-\u2022]\s+/).filter(function (p) { return p.trim(); });
    var html = parts.length > 1 ? '<ul class="sm-step-body">' + parts.map(function (p) { return "<li>" + SM.esc(p.trim()) + "</li>"; }).join("") + "</ul>" : '<p class="sm-step-body">' + SM.esc(text) + "</p>";
    if (/(\.\.\.|\u2026)$/.test(text) && /^https?:\/\//i.test(url || "")) html += '<p class="sm-step-body"><a href="' + SM.esc(url) + '" target="_blank" rel="noopener noreferrer">Read all the rules on the official page</a></p>';
    return html;
  }
  function stepButton(t) {
    var key = t.auto_key || "", page = "/scholar-manager/opportunities/" + t.opportunity_id, to = null, label = "";
    if (key === "eligibility") { to = page + "#requirements"; label = "Check eligibility"; }
    else if (key.indexOf("req:") === 0) { to = page + "#requirements:" + key.slice(4); label = "Check this rule"; }
    else if (key.indexOf("doc:") === 0) { to = page + "#documents:" + key.slice(4); label = "Add document"; }
    else if (key === "review_final") { to = page + "#overview"; label = "Check everything"; }
    else if (key === "form" || key === "submit") {
      if (/^https?:\/\//i.test(t.application_url || "")) {
        return '<a class="btn btn-primary sm-step-btn" href="' + SM.esc(t.application_url) + '" target="_blank" rel="noopener noreferrer">' + (key === "form" ? "Open application form" : "Submit on official site") + " " + SM.icon("external") + "</a>";
      }
      to = page + "#overview"; label = "Add the official link";
    }
    return to ? '<a class="btn btn-primary sm-step-btn" href="' + to + '">' + label + "</a>" : "";
  }
  SM.ruleBody = stepBody;
  /* How much of one item is done, from what the student can actually tick: each rule, each needed document, and applying. */
  SM.applied = function (status) { return ["submitted", "under_review", "interview", "accepted", "rejected"].indexOf(status) >= 0; };
  SM.percent = function (rulesMet, rules, docsReady, docs, status) {
    var total = rules + docs + 1, done = rulesMet + docsReady + (SM.applied(status) ? 1 : 0);
    return { done: done, total: total, pct: Math.round(done * 100 / total) };
  };
  SM.step = function (t, boxAttr) {
    var auto = t.auto && !t.manual, x = stepText(t), done = t.status === "done";
    var small = (auto ? "Ticks by itself when you finish it" : "") + (t.due_date ? (auto ? " \u00b7 " : "") + "Due " + SM.date(t.due_date) : "") + (t.overdue ? " \u00b7 Overdue" : "");
    return '<li class="sm-task" data-tid="' + t.id + '"><label class="sm-check"><input type="checkbox" ' + (boxAttr || "") + (auto ? ' title="This step ticks by itself when you add the matching document or requirement, or mark it submitted." disabled' : "") +
      (done ? " checked" : "") + '> <span class="' + (done ? "sm-done" : "") + '">' + SM.esc(x.head) + "</span></label>" +
      stepBody(x.body, t.application_url) + (small ? "<small>" + small + "</small>" : "") +
      '<div class="sm-step-act">' + stepButton(t) + (!t.auto ? '<button class="sm-iconbtn danger" type="button" data-tdel aria-label="Delete task">' + SM.icon("trash") + "</button>" : "") + "</div></li>";
  };

  /* ---------- icons, badges, rings */
  SM.icon = function (name, cls) { return '<svg class="icon ' + (cls || "") + '" aria-hidden="true" focusable="false"><use href="#i-' + name + '"/></svg>'; };
  SM.badge = function (text, cls) { return '<span class="sm-badge ' + (cls || "") + '">' + SM.esc(text) + "</span>"; };
  var STATUS_CLS = { planning: "gray", not_started: "gray", in_progress: "", ready_to_apply: "green", submitted: "blue", under_review: "blue", interview: "amber", accepted: "green", rejected: "red", withdrawn: "gray" };
  var READY_CLS = { ready_to_apply: "green", submitted: "green", requirements_incomplete: "red", documents_incomplete: "amber", needs_review: "amber", not_started: "gray" };
  var ELIG_CLS = { confirmed: "green", estimated: "", not_eligible: "red", unknown: "gray" };
  SM.statusBadge = function (o) { return SM.badge(o.status_label, STATUS_CLS[o.status]); };
  SM.readyBadge = function (label, state) { return SM.badge(label, READY_CLS[state] || "gray"); };
  SM.eligBadge = function (e) { return SM.badge(e.overall_label, ELIG_CLS[e.overall]); };
  /* The single status system. Eligibility and checklist progress are shown separately: changing the status never changes eligibility. */
  var STATUS_HELP = [["Not Started", "You saved it but have not begun."], ["Preparing", "You are gathering requirements, documents and tasks."], ["Ready to Apply", "You decided it is ready. Apply on the official website yourself."],
    ["Applied", "You applied on the official website."], ["Interview", "You were invited to an interview or the next round."], ["Accepted", "You received an offer or acceptance."],
    ["Rejected", "The application was not successful."], ["Withdrawn", "You decided not to continue."]];
  SM.statusHelp = function () {
    SM.dialog('<h2 id="sm-dialog-title">What do the statuses mean?</h2><p class="sm-muted sm-small">You choose the status yourself. Scholar Manager never changes it for you, and it never changes your eligibility result. Eligibility (are you allowed to apply?) and Checklist progress (how much is prepared?) are shown separately.</p><dl class="sm-defs">' +
      STATUS_HELP.map(function (x) { return "<dt>" + SM.esc(x[0]) + "</dt><dd>" + SM.esc(x[1]) + "</dd>"; }).join("") + '</dl><div class="sm-dialog-foot"><button class="btn btn-primary" type="button" data-close>Got it</button></div>');
  };
  /* One requirement: three words only. Missing information is "Needs Confirmation", never a failure. */
  SM.RESULT = { pass: "Meets Requirement", fail: "Does Not Meet", unknown: "Needs Confirmation" };
  SM.eligClass = function (overall) { return { confirmed: "", estimated: "blue", not_eligible: "red", unknown: "gray" }[overall] || "gray"; };
  /* A ring showing "verified of total". The arc is the share of requirements verified: the numbers shown beside it are the real counts. */
  SM.ring = function (done, total, cls, label, small) {
    var C = 282.74, frac = total ? done / total : 0;
    return '<div class="sm-ring ' + (small ? "sm " : "") + (cls || "") + '" role="img" aria-label="' + done + " of " + total + " " + SM.esc(label || "") + '"><svg viewBox="0 0 100 100" aria-hidden="true">' +
      '<circle class="bg" cx="50" cy="50" r="45"/><circle class="fg" cx="50" cy="50" r="45" stroke-dasharray="' + (C * frac).toFixed(1) + " " + C + '"/></svg>' +
      "<div><b>" + done + "/" + total + "</b>" + (small ? "" : "<small>" + SM.esc(label || "") + "</small>") + "</div></div>";
  };
  SM.bar = function (done, total, cls) {
    var pct = total ? Math.round(done / total * 100) : 0;
    return '<div class="sm-bar ' + (cls || "") + '" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + pct + '"><i data-pct="' + pct + '"></i></div>';
  };
  SM.paint = function (root) {
    (root || document).querySelectorAll("[data-pct]").forEach(function (el) { el.style.width = el.getAttribute("data-pct") + "%"; });
  };
  SM.render = function (el, html) { el.innerHTML = html; SM.paint(el); return el; };
  SM.empty = function (icon, title, text, action) {
    return '<div class="sm-empty">' + SM.icon(icon) + "<h3>" + SM.esc(title) + "</h3><p>" + SM.esc(text) + "</p>" + (action || "") + "</div>";
  };
  SM.skeleton = function (n) { var s = ""; for (var i = 0; i < (n || 3); i++) s += '<div class="sm-skel" aria-hidden="true"></div>'; return '<div class="sm-list" role="status" aria-label="Loading">' + s + "</div>"; };
  SM.errorBox = function (msg) {
    return '<div class="sm-empty" role="alert">' + SM.icon("alert") + "<h3>That did not load</h3><p>" + SM.esc(msg) + '</p><button class="btn btn-primary btn-sm" type="button" data-sm-retry>Try again</button></div>';
  };

  /* ---------- API */
  SM.local = document.body.getAttribute("data-sm-mode") === "local";
  function fail(data, status) {
    var e = new Error(data.error || (status === 413 ? "That file is too large." : "Something went wrong. Please try again."));
    e.fields = data.fields || {}; e.status = status; return e;
  }
  /* Local mode (no accounts): the workspace lives in this browser (local-store.js). Each action is one stateless call; the server works on the copy
     we send, returns the tables that changed and keeps nothing. Uploaded files stay here as Blobs. */
  function localApi(method, path, body) {
    if (path.charAt(0) === "/") return Promise.reject(new Error("That is not available without an account."));
    return SMStore.serial(function () {
      return SMStore.workspace().then(function (ws) {
        var env = { method: method, path: path, ws: ws }, file = null, opts = { method: "POST", credentials: "same-origin", headers: { "Accept": "application/json", "X-CSRF-Token": csrf } };
        if (body instanceof FormData) {
          var fields = {}; body.forEach(function (v, k) { if (k === "file") file = v; else fields[k] = v; });
          env.body = fields; var fd = new FormData(); fd.append("envelope", JSON.stringify(env)); if (file) fd.append("file", file); opts.body = fd;
        } else { if (body !== undefined) env.body = body; opts.headers["Content-Type"] = "application/json"; opts.body = JSON.stringify(env); }
        var before = {}; (ws.mgr_document_versions || []).forEach(function (v) { before[v.id] = true; });
        return fetch(API + "/local", opts).then(function (r) {
          return r.json().catch(function () { return {}; }).then(function (res) {
            if (!r.ok) throw fail(res, r.status === 413 ? 413 : r.status);
            if (res.status >= 400) throw fail(res.data || {}, res.status);
            var changed = res.changed || {};
            return SMStore.apply(changed).then(function () {
              var vers = changed.mgr_document_versions;
              if (!vers) return;
              var put = Promise.resolve();
              if (file) vers.forEach(function (v) { if (!before[v.id]) put = put.then(function () { return SMStore.putBlob(v.id, file); }); });
              return put.then(function () { return SMStore.pruneBlobs(vers.map(function (v) { return v.id; })); });
            }).then(function () { if (Object.keys(changed).length) SMStore.persist(); return res.data; });
          });
        }, function () { throw new Error("Could not reach the server. Scholar Manager needs an internet connection to check eligibility and validate files."); });
      });
    });
  }
  /* One profile for the whole site. The profile saved in Discover / the Matcher ("cs_profile" in this browser) is the one Scholar Manager uses:
     on the first call of a page it is copied into the workspace whenever it changed since the last copy, and a profile saved here is written back,
     so the student never fills it in twice. "cs_profile_sm" remembers the last text that was copied, so edits made here are not overwritten. */
  var profileSynced = null;
  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* storage blocked: the two copies simply stay separate */ } }
  function syncProfile() {
    if (profileSynced) return profileSynced;
    var raw = lsGet("cs_profile"), prof = null;
    try { prof = raw ? JSON.parse(raw) : null; } catch (e) { prof = null; }
    if (!prof || typeof prof !== "object" || !Object.keys(prof).length || raw === lsGet("cs_profile_sm")) return (profileSynced = Promise.resolve());
    profileSynced = localApi("POST", "profile/import", { profile: prof }).then(function () { lsSet("cs_profile_sm", raw); }, function () { /* keep working with the profile already here */ });
    return profileSynced;
  }
  /* The shared profile form saved a new "cs_profile": copy it across again on the next call. */
  SM.resyncProfile = function () { profileSynced = null; };
  /* A profile that exists only in the workspace (entered here before the two screens became one) is handed to the form. */
  SM.offerProfile = function (p) {
    if (lsGet("cs_profile") || !p || !(p.nationality || p.completed || p.desired_degree)) return false;
    shareProfile(p);
    return true;
  };
  function shareProfile(saved) {
    if (!saved || typeof saved !== "object") return;
    var cur = {}; try { cur = JSON.parse(lsGet("cs_profile") || "{}") || {}; } catch (e) { cur = {}; }
    var merged = Object.assign({}, cur, saved), text = JSON.stringify(merged);
    lsSet("cs_profile", text); lsSet("cs_profile_sm", text);
  }
  SM.api = function (method, path, body) {
    if (SM.local) {
      var inner = path !== "profile/import" && path !== "local";
      var run = inner ? syncProfile().then(function () { return localApi(method, path, body); }) : localApi(method, path, body);
      if (method === "PUT" && path === "profile") return run.then(function (d) { shareProfile(d && d.profile); return d; });
      return run;
    }
    var opts = { method: method, credentials: "same-origin", headers: { "Accept": "application/json", "X-CSRF-Token": csrf } };
    if (body instanceof FormData) opts.body = body;
    else if (body !== undefined) { opts.headers["Content-Type"] = "application/json"; opts.body = JSON.stringify(body); }
    return fetch(path.charAt(0) === "/" ? path : API + "/" + path, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (data) {
        if (r.status === 401) { window.location = "/account/login?next=" + encodeURIComponent(location.pathname + location.search); throw new Error("Please log in."); }
        if (!r.ok) throw fail(data, r.status);
        return data;
      });
    }, function () { throw new Error("Could not reach the server. Check your connection and try again."); });
  };
  /* A stored file (local mode): open it in a tab or save it. The blob never touches the server. */
  SM.openFile = function (docId, inline) {
    var w = inline ? window.open("", "_blank") : null;
    return SMStore.workspace().then(function (ws) {
      var d = (ws.mgr_documents || []).filter(function (x) { return x.id === docId; })[0];
      var v = d && (ws.mgr_document_versions || []).filter(function (x) { return x.id === d.current_version_id; })[0];
      if (!v) throw new Error("That file was not found in this browser.");
      return SMStore.getBlob(v.id).then(function (b) {
        if (!b) throw new Error("That file is no longer stored in this browser (browser data may have been cleared). Upload it again.");
        var url = URL.createObjectURL(new Blob([b], { type: v.mime }));
        if (inline && w) { w.location = url; } else { var a = document.createElement("a"); a.href = url; a.download = v.original_name; document.body.appendChild(a); a.click(); a.remove(); }
        setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
      });
    }).catch(function (e) { if (w) w.close(); SM.fail(e); });
  };
  SM.get = function (p) { return SM.api("GET", p); };
  SM.post = function (p, b) { return SM.api("POST", p, b === undefined ? {} : b); };
  SM.patch = function (p, b) { return SM.api("PATCH", p, b); };
  SM.put = function (p, b) { return SM.api("PUT", p, b); };
  SM.del = function (p) { return SM.api("DELETE", p); };

  /* ---------- toasts */
  SM.toast = function (msg, type) {
    var box = document.querySelector("[data-sm-toasts]");
    var t = document.createElement("div");
    t.className = "sm-toast " + (type || "");
    var m = document.createElement("span"); m.textContent = msg; t.appendChild(m);
    var x = document.createElement("button"); x.type = "button"; x.className = "sm-toast-x"; x.setAttribute("aria-label", "Close message"); x.textContent = "\u00d7"; t.appendChild(x);
    x.addEventListener("click", function () { t.remove(); });
    box.appendChild(t);
    setTimeout(function () { t.remove(); }, type === "error" ? 7000 : 4000);
  };
  SM.fail = function (e) { SM.toast(e && e.message ? e.message : "Something went wrong.", "error"); };

  /* ---------- dialogs */
  var dlg = document.querySelector("[data-sm-dialog]"), dbody = document.querySelector("[data-sm-dialog-body]"), lastFocus = null;
  dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener("close", function () { dbody.innerHTML = ""; if (lastFocus && lastFocus.focus) lastFocus.focus(); });
  SM.dialog = function (html, mount) {
    lastFocus = document.activeElement;
    dbody.innerHTML = html;
    SM.paint(dbody);
    dbody.querySelectorAll("[data-close]").forEach(function (b) { b.addEventListener("click", function () { dlg.close(); }); });
    if (!dlg.open) dlg.showModal();
    var first = dbody.querySelector("input:not([type=hidden]), select, textarea, button");
    if (first) first.focus();
    if (mount) mount(dbody);
    return dbody;
  };
  SM.closeDialog = function () { if (dlg.open) dlg.close(); };
  SM.confirm = function (o) {
    return new Promise(function (resolve) {
      var done = false;
      SM.dialog('<h2 id="sm-dialog-title">' + SM.esc(o.title) + "</h2><p>" + SM.esc(o.text || "") + '</p><div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button>' +
        '<button class="btn ' + (o.danger ? "sm-btn-danger" : "btn-primary") + '" type="button" data-ok>' + SM.esc(o.ok || "Confirm") + "</button></div>", function (b) {
        b.querySelector("[data-ok]").addEventListener("click", function () { done = true; resolve(true); dlg.close(); });
        dlg.addEventListener("close", function once() { dlg.removeEventListener("close", once); if (!done) resolve(false); });
      });
    });
  };

  /* ---------- forms */
  SM.formData = function (form) {
    var o = {};
    new FormData(form).forEach(function (v, k) { o[k] = v; });
    form.querySelectorAll("input[type=checkbox]").forEach(function (c) { o[c.name] = c.checked; });
    return o;
  };
  SM.showErrors = function (form, fields) {
    form.querySelectorAll(".sm-error[data-err]").forEach(function (n) { n.remove(); });
    form.querySelectorAll("[aria-invalid]").forEach(function (n) { n.removeAttribute("aria-invalid"); });
    var firstBad = null;
    Object.keys(fields || {}).forEach(function (k) {
      var inp = form.querySelector('[name="' + k + '"]');
      var p = document.createElement("p");
      p.className = "sm-error"; p.setAttribute("data-err", ""); p.textContent = fields[k];
      if (inp) { inp.setAttribute("aria-invalid", "true"); inp.insertAdjacentElement("afterend", p); firstBad = firstBad || inp; }
      else form.insertAdjacentElement("afterbegin", p);
    });
    if (firstBad) firstBad.focus();
  };
  /* Submit a form to the API with a busy state and inline field errors. `send(data, form)` returns a promise. */
  SM.submit = function (form, send, done) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var btn = form.querySelector("[type=submit]");
      if (btn) { btn.disabled = true; btn.setAttribute("aria-busy", "true"); }
      send(SM.formData(form), form).then(function (r) { done(r); }).catch(function (err) {
        if (err.fields && Object.keys(err.fields).length) SM.showErrors(form, err.fields);
        else SM.fail(err);
      }).then(function () { if (btn) { btn.disabled = false; btn.removeAttribute("aria-busy"); } });
    });
  };
  SM.opts = function (pairs, sel, blank) {
    return (blank ? '<option value="">' + SM.esc(blank) + "</option>" : "") + pairs.map(function (p) {
      return '<option value="' + SM.esc(p[0]) + '"' + (String(p[0]) === String(sel) ? " selected" : "") + ">" + SM.esc(p[1]) + "</option>";
    }).join("");
  };
  SM.qs = function (k) { return new URLSearchParams(location.search).get(k) || ""; };
  SM.debounce = function (fn, ms) { var t; return function () { var a = arguments, s = this; clearTimeout(t); t = setTimeout(function () { fn.apply(s, a); }, ms); }; };

  /* ---------- shell: mobile menu, theme switch */
  var side = document.getElementById("sm-side"), scrim = document.querySelector("[data-sm-scrim]"), menu = document.querySelector("[data-sm-menu]");
  function setMenu(open) {
    if (!side) return;
    side.setAttribute("data-open", open); scrim.setAttribute("data-open", open); menu.setAttribute("aria-expanded", open);
  }
  if (menu) { menu.addEventListener("click", function () { setMenu(side.getAttribute("data-open") !== "true"); }); scrim.addEventListener("click", function () { setMenu(false); }); }
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") setMenu(false); });
  var tb = document.querySelector("[data-sm-theme]");
  function themeLabel() { if (tb) tb.setAttribute("aria-checked", String(document.documentElement.getAttribute("data-theme") === "dark")); }
  if (tb) {
    themeLabel();
    tb.addEventListener("click", function () {
      var dark = document.documentElement.getAttribute("data-theme") !== "dark";
      document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
      try { localStorage.setItem("cs_theme", dark ? "dark" : "light"); } catch (e) { /* ignore */ }
      themeLabel();
    });
  }
  document.addEventListener("click", function (e) { var r = e.target.closest("[data-sm-retry]"); if (r && SM.reload) SM.reload(); });
})();
