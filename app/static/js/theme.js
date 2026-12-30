/* Day / night theme, applied before the page paints (loaded without defer, tiny on purpose).
   Dark is the default look. A choice made with the dark mode switch is remembered on this device. */
(function () {
  var saved = null;
  try { saved = localStorage.getItem("cs_theme"); } catch (e) { /* storage unavailable */ }
  document.documentElement.setAttribute("data-theme", saved === "light" ? "light" : "dark");
})();
