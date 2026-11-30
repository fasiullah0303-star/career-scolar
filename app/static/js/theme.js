/* Apply the saved colour theme before the page paints (loaded without defer, tiny on purpose). */
(function () {
  try {
    var t = localStorage.getItem("cs_theme");
    if (t === "dark" || t === "light") document.documentElement.setAttribute("data-theme", t);
  } catch (e) { /* storage unavailable: keep the light theme */ }
})();
