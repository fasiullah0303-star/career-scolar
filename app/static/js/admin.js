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
