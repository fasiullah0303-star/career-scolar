/* Scholar Manager theme, applied before the page paints. Light by default (the reference look); a choice made with the switch is shared with the
   rest of Scholar Career (same cs_theme key). */
(function () {
  var saved = null;
  try { saved = localStorage.getItem("cs_theme"); } catch (e) { /* storage unavailable */ }
  document.documentElement.setAttribute("data-theme", saved === "dark" ? "dark" : "light");
})();
