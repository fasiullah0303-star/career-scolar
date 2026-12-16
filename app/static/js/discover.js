/* Discover: the student-first scholarship search. Plain JavaScript, no dependencies.
   Rules: every value from the server or storage is inserted with textContent (never as markup); eligibility is never calculated here
   (the server decides what to show); the profile never goes into a URL. The browser keeps the answers in localStorage (cs_profile). */
(function () {
  "use strict";
  var root = document.querySelector("[data-dc-page]");
  if (!root) return;
  var PAGE = root.getAttribute("data-dc-page"), CSRF = root.getAttribute("data-csrf") || "";
  var PROFILE = "cs_profile", SAVED = "cs_saved";

  function $(s, c) { return (c || document).querySelector(s); }
  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function h(tag, attrs) {
    var el = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "class") el.className = attrs[k]; else if (k === "text") el.textContent = attrs[k];
      else if (attrs[k] !== false && attrs[k] != null) el.setAttribute(k, attrs[k]);
    });
    for (var i = 2; i < arguments.length; i++) { var c = arguments[i]; if (c != null && c !== false) el.appendChild(typeof c === "string" ? document.createTextNode(c) : c); }
    return el;
  }
  function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); return el; }
  function post(body) {
    return fetch("/scholarship-matcher/api/discover", { method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": CSRF }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) throw new Error(j.error || "Something went wrong. Please try again."); return j; }); });
  }
  function profile() { var p = get(PROFILE, {}); return p && typeof p === "object" ? p : {}; }

  /* ---------- saved scholarships (the same list the rest of the matcher uses) ---------- */
  function isSaved(id) { return (get(SAVED, []) || []).indexOf(id) >= 0; }
  function toggleSaved(id) {
    var list = get(SAVED, []) || [], i = list.indexOf(id);
    if (i >= 0) list.splice(i, 1); else list.push(id);
    put(SAVED, list); return i < 0;
  }

  /* ---------- discover page ---------- */
  function card(c) {
    var meta = h("p", { class: "dc-meta" });
    if (c.flag) meta.appendChild(h("img", { class: "flag-img", src: c.flag, alt: "", width: "20", height: "15", loading: "lazy" }));
    meta.appendChild(document.createTextNode(c.country || ""));
    var facts = h("ul", { class: "dc-tags" });
    if (c.funding) facts.appendChild(h("li", { class: "dc-tag dc-tag-funding", text: c.funding }));
    (c.levels || []).forEach(function (l) { facts.appendChild(h("li", { class: "dc-tag", text: l })); });
    var el = h("article", { class: "dc-card" },
      h("p", { class: "dc-org", text: c.organization || "" }),
      h("h3", {}, h("a", { href: c.url, text: c.title })),
      meta, facts,
      c.coverage ? h("p", { class: "dc-cov", text: c.coverage }) : null,
      h("p", { class: "dc-deadline" + (c.soon ? " dc-soon" : ""), text: "Deadline: " + c.deadline }),
      c.why ? h("p", { class: "dc-why", text: c.why }) : null,
      c.note ? h("p", { class: "dc-note", text: c.note }) : null,
      h("div", { class: "dc-actions" },
        h("a", { class: "btn btn-primary", href: c.url, text: "View details" }),
        (function () {
          var b = h("button", { type: "button", class: "btn btn-ghost", "aria-pressed": isSaved(c.id) ? "true" : "false", text: isSaved(c.id) ? "Saved" : "Save" });
          b.addEventListener("click", function () { var on = toggleSaved(c.id); b.textContent = on ? "Saved" : "Save"; b.setAttribute("aria-pressed", on ? "true" : "false"); });
          return b;
        })()));
    return el;
  }

  function initDiscover() {
    var form = $("[data-dc-form]"), err = $("[data-dc-error]"), box = $("[data-dc-results]"), grid = $("[data-dc-grid]"),
        count = $("[data-dc-count]"), more = $("[data-dc-more]"), empty = $("[data-dc-empty]"), fund = $("[data-dc-funding]");
    var state = { page: 1 };
    var p = profile();
    if (p.desired_degree) form.elements.desired_degree.value = p.desired_degree;
    if (p.nationality) form.elements.nationality.value = p.nationality;
    if (p.countries && p.countries[0]) form.elements.country.value = p.countries[0];
    if (p.subjects && p.subjects[0]) form.elements.subject.value = p.subjects[0];

    function showError(m) { err.textContent = m || ""; err.hidden = !m; }
    function filters() {
      var f = {}; if (fund.value) f.funding = fund.value;
      var c = (profile().countries || [])[0]; if (c) f.country = c;
      return f;
    }
    function run(append) {
      var body = { profile: profile(), filters: filters(), page: state.page };
      more.disabled = true;
      return post(body).then(function (j) {
        box.hidden = false;
        if (!append) clear(grid);
        j.results.forEach(function (c) { grid.appendChild(card(c)); });
        count.textContent = j.total === 0 ? "No matches yet" : (j.total + " scholarship" + (j.total === 1 ? "" : "s") + " for you");
        empty.hidden = j.total !== 0; more.hidden = !j.has_more; more.disabled = false;
        if (!append) { count.focus({ preventScroll: true }); box.scrollIntoView({ behavior: "smooth", block: "start" }); }
      }).catch(function (e) { showError(e.message); more.disabled = false; });
    }
    form.addEventListener("submit", function (ev) {
      ev.preventDefault(); showError("");
      var f = form.elements;
      if (!f.desired_degree.value || !f.nationality.value) { showError("Please choose the degree you want and your nationality."); return; }
      var prof = profile();
      // Layer the quick answers over any saved full profile (a saved qualification or grade is never overwritten).
      prof.desired_degree = f.desired_degree.value; prof.nationality = f.nationality.value;
      prof.countries = f.country.value ? [f.country.value] : [];
      prof.subjects = f.subject.value.trim() ? [f.subject.value.trim().slice(0, 60)] : [];
      put(PROFILE, prof); state.page = 1; run(false);
    });
    more.addEventListener("click", function () { state.page += 1; run(true); });
    fund.addEventListener("change", function () { state.page = 1; if (!box.hidden) run(false); });
    if (p.desired_degree && p.nationality) run(false);
  }

  /* ---------- detail page ---------- */
  function initDetail() {
    var id = parseInt(root.getAttribute("data-id"), 10), btn = $("[data-dc-save]"), label = $("[data-dc-save-text]");
    function paint() { var on = isSaved(id); label.textContent = on ? "Saved" : "Save for later"; btn.setAttribute("aria-pressed", on ? "true" : "false"); }
    btn.addEventListener("click", function () { toggleSaved(id); paint(); }); paint();
    var p = profile();
    if (!p.nationality || !p.desired_degree) return;
    post({ profile: p, id: id }).then(function (j) {
      var text = j.blocker ? "Based on your answers: " + j.blocker + " Check the official website before you apply." : j.note;
      if (!text) return;
      $("[data-dc-check-text]").textContent = text; $("[data-dc-check]").hidden = false;
    }).catch(function () {});
  }

  if (PAGE === "discover") initDiscover(); else if (PAGE === "detail") initDetail();
})();
