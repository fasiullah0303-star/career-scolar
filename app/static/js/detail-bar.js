/* Phone-only helper on listing pages: whenever the main "Apply" button is not on the screen (further down, or already scrolled past), a slim
   bar keeps Apply and Save within reach. It never replaces the real button and does nothing on wide screens (the CSS hides the bar there).
   No data is read or stored. */
(function () {
  "use strict";
  var bar = document.querySelector("[data-apply-bar]");
  var main = document.querySelector(".ap-actions .btn-block");
  if (!bar || !main) return;
  var queued = false;
  function update() {
    queued = false;
    var r = main.getBoundingClientRect(), gone = r.bottom < 0 || r.top > window.innerHeight;     // off screen, above or below
    if (bar.hidden === gone) {
      bar.hidden = !gone;
      document.documentElement.classList.toggle("has-apply-bar", gone);
    }
  }
  function schedule() { if (!queued) { queued = true; window.requestAnimationFrame(update); } }
  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", schedule);
  update();
})();
