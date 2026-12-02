/* Admin helpers: mobile menu, confirmation for destructive actions, focus the error summary. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");
  document.addEventListener("DOMContentLoaded", function () {
    var e = document.querySelector("[data-focus]");
    if (e) e.focus();

    var btn = document.querySelector("[data-admin-menu]"), side = document.getElementById("admin-side");
    if (btn && side) {
      btn.addEventListener("click", function () {
        var open = side.classList.toggle("open");
        btn.setAttribute("aria-expanded", String(open));
        btn.setAttribute("aria-label", open ? "Close admin menu" : "Open admin menu");
      });
    }

    // Forms marked data-confirm ask before submitting (reject, delete and similar actions).
    Array.prototype.forEach.call(document.querySelectorAll("form[data-confirm]"), function (f) {
      f.addEventListener("submit", function (ev) {
        if (!window.confirm(f.getAttribute("data-confirm"))) ev.preventDefault();
      });
    });
  });
})();

/* Light / dark mode switch in the admin menu (same choice as on the public site). */
(function () {
  document.querySelectorAll("[data-theme-toggle]").forEach(function (b) {
    b.addEventListener("click", function () {
      var dark = document.documentElement.getAttribute("data-theme") !== "dark";
      document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
      try { localStorage.setItem("cs_theme", dark ? "dark" : "light"); } catch (e) { /* storage unavailable */ }
    });
  });
})();

/* "Show password" on the sign-in form, so a mistyped password can be spotted. */
(function () {
  var box = document.querySelector("[data-show-password]"), field = document.getElementById("password");
  if (!box || !field) return;
  box.addEventListener("change", function () { field.type = box.checked ? "text" : "password"; });
})();
