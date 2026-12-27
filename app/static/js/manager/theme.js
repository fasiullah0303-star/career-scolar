/* Scholar Manager theme, applied before the page paints. Dark is the default, as on the rest of Scholar Career; a choice made with the
   switch is remembered and shared (same cs_theme key). */
(function () {
  var saved = null;
  try { saved = localStorage.getItem("cs_theme"); } catch (e) { /* storage unavailable */ }
  document.documentElement.setAttribute("data-theme", saved === "light" ? "light" : "dark");
})();
