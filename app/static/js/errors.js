/* Error pages: Try Again, and a gentle automatic re-check on the maintenance page. No tracking, no network calls except reloading this page. */
(function () {
  "use strict";
  var retry = document.querySelector("[data-retry]");
  if (retry) retry.addEventListener("click", function () { retry.disabled = true; retry.setAttribute("aria-busy", "true"); location.reload(); });
  var card = document.querySelector("[data-auto-retry]");
  if (!card) return;
  var secs = parseInt(card.getAttribute("data-auto-retry"), 10) || 30, note = card.querySelector("[data-auto-note]"), out = card.querySelector("[data-count]");
  if (!note || !out) return;
  note.hidden = false;
  var left = secs;
  setInterval(function () {
    if (document.hidden) return;                       // don't poll while the tab is in the background
    left -= 1; out.textContent = String(left);
    if (left <= 0) location.reload();
  }, 1000);
})();
