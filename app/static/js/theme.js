/* Day / night theme, applied before the page paints (loaded without defer, tiny on purpose).
   A choice made with the sun/moon button is remembered on this device. Without one, the site
   follows the device's own light or dark setting, which many phones switch automatically at night. */
(function () {
  var root = document.documentElement, saved = null, mq = null;
  try { saved = localStorage.getItem("cs_theme"); } catch (e) { /* storage unavailable */ }
  try { mq = window.matchMedia("(prefers-color-scheme: dark)"); } catch (e) {}
  function apply() {
    var t = saved === "dark" || saved === "light" ? saved : (mq && mq.matches ? "dark" : "light");
    root.setAttribute("data-theme", t);
  }
  apply();
  if (mq && mq.addEventListener) {
    mq.addEventListener("change", function () {
      try { saved = localStorage.getItem("cs_theme"); } catch (e) {}
      if (saved !== "dark" && saved !== "light") apply();
    });
  }
})();
