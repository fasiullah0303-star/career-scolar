/* Depth that follows the pointer: cards lean a few degrees towards it, and the home scene turns with it.
   Only with a real mouse and when motion is welcome. Values are set through the CSSOM, so the CSP stays strict. */
(function () {
  "use strict";
  if (!window.matchMedia || !matchMedia("(hover: hover) and (pointer: fine)").matches || matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var CARDS = ".opp, .cat, .dl-card, .tool-btn, .country-grid a, .guide-row, .similar-card, .sm-stat, .cvx-list .sec-row, .theme-card, .sum";
  var card = null, scene = document.querySelector("[data-scene]"), frame = 0, last = null;

  function rest() {
    if (!card) return;
    card.style.removeProperty("--rx");
    card.style.removeProperty("--ry");
    card = null;
  }
  function paint() {
    frame = 0;
    var e = last, over = e.target.closest ? e.target.closest(CARDS) : null;
    if (over !== card) rest();
    if (over) {
      var r = over.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      var max = r.width > 420 ? 3 : 7;                         // a wide card needs less lean to read as depth
      card = over;
      card.style.setProperty("--rx", (-y * max).toFixed(2) + "deg");
      card.style.setProperty("--ry", (x * max).toFixed(2) + "deg");
    }
    if (scene) {
      var s = scene.getBoundingClientRect();
      if (s.bottom > 0 && s.top < innerHeight) {
        var mx = Math.max(-1, Math.min(1, (e.clientX - s.left - s.width / 2) / (innerWidth / 2)));
        var my = Math.max(-1, Math.min(1, (e.clientY - s.top - s.height / 2) / (innerHeight / 2)));
        scene.style.setProperty("--mx", mx.toFixed(3));
        scene.style.setProperty("--my", my.toFixed(3));
      }
    }
  }
  document.addEventListener("pointermove", function (e) { last = e; if (!frame) frame = requestAnimationFrame(paint); }, { passive: true });
  document.documentElement.addEventListener("pointerleave", rest);
})();
