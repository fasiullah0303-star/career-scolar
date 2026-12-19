/* Live filters: the result list updates as a filter changes, without a full page load.
   Without JavaScript the form still works with the "Show results" button. If anything goes wrong the form is submitted normally. */
(function () {
  "use strict";
  var form = document.querySelector(".filters-col form.drawer");
  var col = document.querySelector(".results-col");
  if (!form || !col || !window.fetch || !window.URLSearchParams) return;
  var timer = null, ctl = null;

  function url() {
    var p = new URLSearchParams();
    new FormData(form).forEach(function (v, k) { if (String(v) !== "") p.append(k, v); });
    var qs = p.toString();
    return location.pathname + (qs ? "?" + qs : "");
  }

  function run() {
    var target = url();
    if (ctl && ctl.abort) ctl.abort();
    ctl = window.AbortController ? new AbortController() : null;
    col.setAttribute("aria-busy", "true");
    fetch(target, { headers: { "X-Requested-With": "live-filters" }, credentials: "same-origin", signal: ctl ? ctl.signal : undefined })
      .then(function (r) { if (!r.ok) throw new Error("status " + r.status); return r.text(); })
      .then(function (html) {
        var doc = new DOMParser().parseFromString(html, "text/html");
        var fresh = doc.querySelector(".results-col");
        if (!fresh) throw new Error("no results column");
        col.innerHTML = fresh.innerHTML;
        col.removeAttribute("aria-busy");
        if (history.replaceState) history.replaceState(null, "", target);
        document.dispatchEvent(new Event("cs:refresh"));      // paint Saved buttons on the new cards
      })
      .catch(function (e) {
        if (e && e.name === "AbortError") return;
        form.submit();                                         // fall back to a normal page load
      });
  }

  function later(ms) { clearTimeout(timer); timer = setTimeout(run, ms); }

  form.addEventListener("change", function () { later(150); });
  form.addEventListener("input", function (e) {
    var t = e.target;
    if (t && t.tagName === "INPUT" && (t.type === "text" || t.type === "search")) later(500);
  });
  form.addEventListener("submit", function (e) { e.preventDefault(); clearTimeout(timer); run(); });
})();
