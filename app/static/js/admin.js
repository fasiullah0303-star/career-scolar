/* Admin helpers: focus the error summary after a failed save. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");
  document.addEventListener("DOMContentLoaded", function () {
    var e = document.querySelector("[data-focus]");
    if (e) e.focus();
  });
})();
