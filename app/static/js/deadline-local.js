/* Shows a deadline with an exact time in the visitor's own time zone, next to the official time and the UTC time the page already states.
   Display only: nothing is stored or sent. */
(function () {
  "use strict";
  [].forEach.call(document.querySelectorAll("[data-local-deadline]"), function (el) {
    var d = new Date(el.getAttribute("data-local-deadline"));
    if (isNaN(d.getTime())) return;
    try {
      el.textContent = "In your time: " + d.toLocaleString(undefined, { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", timeZoneName: "short" }) + ".";
      el.hidden = false;
    } catch (e) { /* unsupported: the UTC line is enough */ }
  });
})();
