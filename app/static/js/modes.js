/* The Blue / Dark / Light picker ("Dark" is jet black). The choice is kept on this device. */
(function () {
  "use strict";
  var root = document.documentElement, buttons = Array.prototype.slice.call(document.querySelectorAll("[data-mode]"));
  function current() { return root.getAttribute("data-theme") === "light" ? "light" : root.hasAttribute("data-black") ? "black" : "dark"; }
  function mark() { var now = current(); buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-mode") === now)); }); }
  buttons.forEach(function (b) {
    b.addEventListener("click", function () {
      var mode = b.getAttribute("data-mode");
      root.setAttribute("data-theme", mode === "light" ? "light" : "dark");
      if (mode === "black") root.setAttribute("data-black", ""); else root.removeAttribute("data-black");
      try { localStorage.setItem("cs_theme", mode); } catch (e) { /* storage unavailable */ }
      mark();
      show(false);
    });
  });
  var box = document.querySelector("[data-mode-root]"), opener = box && box.querySelector("[data-mode-open]"), pop = box && box.querySelector("[data-mode-pop]");
  function show(open) {
    if (!pop) return;
    var hadFocus = pop.contains(document.activeElement);
    pop.hidden = !open;
    opener.setAttribute("aria-expanded", String(open));
    if (!open && hadFocus) opener.focus();
  }
  if (opener) {
    opener.addEventListener("click", function () { show(pop.hidden); });
    document.addEventListener("click", function (e) { if (!pop.hidden && !box.contains(e.target) && e.target.isConnected && e.isTrusted) show(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !pop.hidden) { e.stopImmediatePropagation(); show(false); opener.focus(); } }, true);
  }
  mark();
})();
