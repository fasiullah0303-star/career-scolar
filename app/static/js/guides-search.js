/* Resources: filter the guides on this page as you type. Nothing leaves the browser. */
(function () {
  "use strict";
  var input = document.querySelector("[data-guide-search]"); if (!input) return;
  var items = [].slice.call(document.querySelectorAll("[data-guide-item]")), count = document.querySelector("[data-guide-count]");
  function run() {
    var q = input.value.trim().toLowerCase(), shown = 0;
    items.forEach(function (li) { var ok = !q || li.textContent.toLowerCase().indexOf(q) !== -1; li.hidden = !ok; if (ok) shown++; });
    count.textContent = q ? (shown ? shown + " of " + items.length + " guides match." : "No guide matches \u201c" + input.value.trim() + "\u201d. Try a shorter word.") : "";
  }
  input.addEventListener("input", run);
})();
