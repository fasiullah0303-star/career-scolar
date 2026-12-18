/* Optional browser notifications for due reminders and close deadlines.
   Off by default. Permission is requested ONLY when the student clicks "Turn on" (reminders page). If it is denied or unsupported nothing changes:
   the in-app reminders keep working. It runs only while a Scholar Manager page is open, notifies once per item per day, and is not email. */
(function () {
  "use strict";
  var FLAG = "sm_notify", SEEN = "sm_notified";
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* storage blocked: stays off */ } }
  function today() { return window.SM ? SM.today() : new Date().toISOString().slice(0, 10); }
  var N = window.SMNotify = {
    supported: function () { return "Notification" in window; },
    enabled: function () { return N.supported() && Notification.permission === "granted" && get(FLAG) === "on"; },
    enable: function () {
      if (!N.supported()) return Promise.resolve("unsupported");
      return Promise.resolve(Notification.requestPermission()).then(function (p) { if (p === "granted") { set(FLAG, "on"); N.check(); return "on"; } set(FLAG, "off"); return p; }, function () { return "denied"; });
    },
    disable: function () { set(FLAG, "off"); },
    check: function () {
      if (!N.enabled() || !window.SM) return;
      SM.get("reminders?status=pending").then(function (r) {
        var seen = {}; try { seen = JSON.parse(get(SEEN) || "{}"); } catch (e) { seen = {}; }
        var day = today(), fresh = {}; Object.keys(seen).forEach(function (k) { if (seen[k] === day) fresh[k] = day; });
        var items = [];
        (r.reminders || []).forEach(function (x) { if (x.status === "pending" && x.remind_at <= day) items.push(["r" + x.id, x.title, x.overdue ? "This reminder is overdue." : "Reminder for today."]); });
        var d = r.deadlines || {};
        (d.overdue || []).concat(d.soon || []).forEach(function (x) { items.push(["d" + x.opportunity_id, x.title, x.when.charAt(0).toUpperCase() + x.when.slice(1) + "."]); });
        items.slice(0, 5).forEach(function (it) {
          if (fresh[it[0]]) return;
          try { new Notification(it[1], { body: it[2], tag: it[0] }); fresh[it[0]] = day; } catch (e) { /* the browser refused: the page still shows it */ }
        });
        set(SEEN, JSON.stringify(fresh));
      }).catch(function () { /* offline: try again on the next page */ });
    }
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", N.check); else N.check();
})();
