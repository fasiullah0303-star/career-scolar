/* Back button: goes to the page the visitor came from on this site; with no earlier page here (a shared link, a new tab) it goes to the fallback. */
(function () {
  "use strict";
  document.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest("[data-back]") : null;
    if (!b) return;
    e.preventDefault();
    var same = false;
    try { same = !!document.referrer && new URL(document.referrer).origin === location.origin; } catch (x) { same = false; }
    if (same && history.length > 1) history.back();
    else location.href = b.getAttribute("data-back-fallback") || "/";
  });
})();
