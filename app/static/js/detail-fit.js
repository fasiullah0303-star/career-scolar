/* One listing page: how a scholarship fits the student's profile, and the deadline reminder.
   Reads the same browser storage as Discover (cs_profile, cs_reminders, cs_recent); nothing is stored on the server. */
(function () {
  "use strict";
  function get(k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* storage unavailable */ } }
  function h(tag, text, cls) { var e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; }
  function api(csrf, path, body) {
    return fetch("/scholarship-matcher/api/" + path, { method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) throw new Error(j.error || "Something went wrong. Please try again."); return j; }); });
  }
  function mark(fit) { return fit >= 0.99 ? "\u2713 " : fit <= 0.01 ? "\u2717 " : "~ "; }

  var box = document.querySelector("[data-fit]");
  if (box) {
    var id = parseInt(box.getAttribute("data-id"), 10), csrf = box.getAttribute("data-csrf");
    var recent = get("cs_recent", []); recent = Array.isArray(recent) ? recent.filter(function (x) { return x !== id; }) : []; recent.unshift(id); put("cs_recent", recent.slice(0, 12));
    var p = get("cs_profile", {});
    if (p && p.nationality && p.desired_degree) {
      api(csrf, "discover", { profile: p, id: id }).then(function (j) {
        var note = j.blocker ? "Based on your answers: " + j.blocker + " Check the official website before you apply." : j.note;
        if (note) box.querySelector("[data-fit-note]").textContent = note;
        var m = j.match;
        if (m && m.percent !== null && m.percent !== undefined) {
          box.querySelector("[data-fit-score]").hidden = false;
          box.querySelector("[data-fit-pct]").textContent = m.percent + "%";
          box.querySelector("[data-fit-text]").textContent = " Preference match (" + m.label + "), from " + m.factors + " factor" + (m.factors === 1 ? "" : "s") + " you answered that this listing also states.";
          var brk = box.querySelector("[data-fit-brk]");
          (m.breakdown || []).forEach(function (b) { var li = h("li"); li.appendChild(h("strong", mark(b.fit) + b.label + ": ")); li.appendChild(document.createTextNode(b.text)); brk.appendChild(li); });
          if (m.not_counted && m.not_counted.length) brk.appendChild(h("li", "Not counted: " + m.not_counted.join(", ") + ".", "fit-muted"));
        }
        var el = j.eligibility, ul = box.querySelector("[data-fit-elig]");
        if (el) {
          try { document.dispatchEvent(new CustomEvent("cs-buddy", { detail: { ev: "elig", status: el.status } })); } catch (e) { /* no Buddy on this page */ }
          ul.appendChild(h("li", el.category + ": " + el.label + ". " + el.confirmed + " of " + el.total + " checks confirmed.", "fit-head"));
          (el.checks || []).forEach(function (c) { var li = h("li", "", "fit-" + c.result); li.appendChild(h("strong", (c.result === "pass" ? "\u2713 " : c.result === "fail" ? "\u2717 " : "? ") + c.label + ": ")); li.appendChild(document.createTextNode(c.detail)); ul.appendChild(li); });
        }
        box.hidden = false;
      }).catch(function () { var cta = document.querySelector("[data-fit-cta]"); if (cta) cta.hidden = false; });
    } else {
      var cta = document.querySelector("[data-fit-cta]"); if (cta) cta.hidden = false;
    }
  }

  var rem = document.querySelector("[data-remind]");
  if (rem) {
    var rid = parseInt(rem.getAttribute("data-id"), 10), rcsrf = rem.getAttribute("data-csrf");
    var days = rem.querySelector("[data-remind-days]"), loc = rem.querySelector("[data-remind-local]"), msg = rem.querySelector("[data-remind-msg]");
    function all() { var r = get("cs_reminders", {}); return r && typeof r === "object" && !Array.isArray(r) ? r : {}; }
    var on = !!all()[rid];
    function paint() { loc.setAttribute("aria-pressed", on ? "true" : "false"); loc.textContent = on ? "On this device \u2713 (tap to turn off)" : "Remind me on this device"; }
    paint();
    loc.addEventListener("click", function () {
      on = !on; var r = all(); if (on) r[rid] = parseInt(days.value, 10); else delete r[rid]; put("cs_reminders", r); paint();
      msg.textContent = on ? "Saved. Scholar Career will show a notice on this device when the deadline is close." : "";
    });
    var form = rem.querySelector("[data-remind-form]");
    if (form) form.addEventListener("submit", function (ev) {
      ev.preventDefault(); msg.textContent = "";
      api(rcsrf, "discover/reminder", { id: rid, email: form.elements.email.value, days_before: parseInt(days.value, 10), consent: form.elements.consent.checked })
        .then(function (j) { msg.textContent = j.message; form.reset(); }).catch(function (e) { msg.textContent = e.message; });
    });
  }
})();
