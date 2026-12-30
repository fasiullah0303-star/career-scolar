/* Scholar Manager colour mode, applied before the page paints; same cs_theme key as the rest of Scholar Career.
   Three modes: light, blue (the default, saved as "dark") and jet black. Black is the dark theme with data-black on top,
   so every dark style still applies and only the backgrounds change. */
(function () {
  var saved = null;
  try { saved = localStorage.getItem("cs_theme"); } catch (e) { /* storage unavailable */ }
  document.documentElement.setAttribute("data-theme", saved === "light" ? "light" : "dark");
  if (saved === "black") document.documentElement.setAttribute("data-black", "");
})();
