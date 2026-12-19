/* "Add to Scholar Manager": one click on a listing page or a Matcher result copies the listing into the student's own workspace (stored in this browser).
   Nothing is invented: the server copies what the listing states and says which details are still missing. The same listing is never added twice.
   Works only in local mode (the server answers /scholar-manager/csrf with 404 otherwise, and the buttons stay hidden). Needs local-store.js. */
(function () {
  "use strict";
  var B = "/scholar-manager", token = null, ready = null, buttons = [], tracked = {}, busy = {};

  function boot() {
    if (ready) return ready;
    ready = (window.SMStore ? fetch(B + "/csrf", { credentials: "same-origin", headers: { "Accept": "application/json" } }) : Promise.reject())
      .then(function (r) { if (!r.ok) throw new Error("off"); return r.json(); })
      .then(function (j) { token = j.token; return refresh(); })
      .then(function () { return true; }, function () { return false; });
    return ready;
  }
  function refresh() {
    return SMStore.workspace().then(function (ws) {
      tracked = {};
      (ws.mgr_opportunities || []).forEach(function (o) { if (o.source_opportunity_id) tracked[o.source_opportunity_id] = o.id; });
      buttons.forEach(paint);
    }, function () { /* storage unavailable: the buttons still work, they just cannot show "already added" */ });
  }
  function paint(b) {
    var id = +b.getAttribute("data-sm-add"), label = b.querySelector("[data-sm-label]") || b;
    if (tracked[id]) { b.setAttribute("data-sm-oid", tracked[id]); label.textContent = "In Scholar Manager: open"; b.setAttribute("aria-label", "Open this opportunity in Scholar Manager"); b.classList.add("sm-added"); }
    else { b.removeAttribute("data-sm-oid"); label.textContent = "Add to Scholar Manager"; b.setAttribute("aria-label", "Add this opportunity to Scholar Manager"); b.classList.remove("sm-added"); }
  }

  function panel(title, lines, oid, tone) {
    var old = document.querySelector(".sm-add-panel"); if (old) old.remove();
    var p = document.createElement("div"); p.className = "sm-add-panel" + (tone ? " " + tone : ""); p.setAttribute("role", "status"); p.setAttribute("aria-live", "polite");
    var h = document.createElement("strong"); h.textContent = title; p.appendChild(h);
    lines.forEach(function (t) { var d = document.createElement("p"); d.textContent = t; p.appendChild(d); });
    var row = document.createElement("div"); row.className = "sm-add-actions";
    if (oid) { var a = document.createElement("a"); a.className = "btn btn-primary"; a.href = B + "/opportunities/" + oid; a.textContent = "Open in Scholar Manager"; row.appendChild(a); }
    var c = document.createElement("button"); c.type = "button"; c.className = "btn btn-ghost"; c.textContent = "Close"; c.addEventListener("click", function () { p.remove(); }); row.appendChild(c);
    p.appendChild(row);
    var st = document.querySelector("[data-cs-toasts]");        // the same stack the site's short messages use, so nothing overlaps
    if (!st) { st = document.createElement("div"); st.className = "cs-toasts"; st.setAttribute("data-cs-toasts", ""); document.body.appendChild(st); }
    st.appendChild(p);
    var timer, arm = function () { clearTimeout(timer); timer = setTimeout(function () { p.remove(); }, tone ? 8000 : 4000); };
    ["mouseenter", "focusin"].forEach(function (e) { p.addEventListener(e, function () { clearTimeout(timer); }); });
    ["mouseleave", "focusout"].forEach(function (e) { p.addEventListener(e, arm); });
    arm();
    if (oid) p.querySelector("a").focus({ preventScroll: true });
  }

  function add(id) {
    if (busy[id]) return Promise.resolve();                     // one request at a time per listing: a double click cannot create two records
    busy[id] = true;
    return SMStore.serial(function () {
      return SMStore.workspace().then(function (ws) {
        return fetch(B + "/api/local", { method: "POST", credentials: "same-origin", headers: { "Accept": "application/json", "Content-Type": "application/json", "X-CSRF-Token": token },
                                         body: JSON.stringify({ method: "POST", path: "opportunities/import", body: { listing_id: id }, ws: ws }) })
          .then(function (r) { return r.json().catch(function () { return {}; }).then(function (res) { return { ok: r.ok, res: res }; }); }, function () { throw new Error("net"); })
          .then(function (x) {
            if (!x.ok || (x.res.status || 500) >= 400) { var m = (x.res.data && x.res.data.error) || "That could not be added right now. Please try again."; throw new Error(m); }
            var changed = x.res.changed || {};
            return SMStore.apply(changed).then(function () { if (Object.keys(changed).length) SMStore.persist(); return x.res.data; });
          });
      });
    }).then(function (d) {
      tracked[id] = d.id;
      var miss = d.missing || [];
      if (d.created) panel("Added to Scholar Manager", ["Copied from the listing: title, organization, category, country, deadline, description and the requirements it states.",
        miss.length ? "Still missing: " + miss.join(", ") + ". You can add them in Scholar Manager." : "Check every detail on the official website before you rely on it."], d.id);
      else panel("Already in Scholar Manager", ["You added this opportunity before, so no copy was made. Your own changes were kept."], d.id);
      return refresh();
    }, function (e) {
      panel("Not added", [e && e.message === "net" ? "Could not reach the server. Check your connection and try again. Nothing was saved." : (e && e.message) || "Something went wrong."], null, "err");
    }).then(function () { busy[id] = false; });
  }

  function bind(b) {
    if (b.__sm) return; b.__sm = true; buttons.push(b);
    b.addEventListener("click", function (ev) {
      ev.preventDefault();
      var id = +b.getAttribute("data-sm-add"), oid = b.getAttribute("data-sm-oid");
      if (oid) { location.href = B + "/opportunities/" + oid; return; }
      add(id);
    });
    boot().then(function (on) { if (on) { b.hidden = false; paint(b); } });
  }
  /* For cards the page builds itself (the Matcher): returns a button, hidden until local mode is confirmed. */
  window.SMAdd = {
    button: function (id) {
      var b = document.createElement("button"); b.type = "button"; b.className = "btn btn-ghost sm-add-btn"; b.hidden = true; b.setAttribute("data-sm-add", id);
      var s = document.createElement("span"); s.setAttribute("data-sm-label", ""); s.textContent = "Add to Scholar Manager"; b.appendChild(s); bind(b); return b;
    }
  };
  function scan() { [].forEach.call(document.querySelectorAll("[data-sm-add]"), bind); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", scan); else scan();
})();
