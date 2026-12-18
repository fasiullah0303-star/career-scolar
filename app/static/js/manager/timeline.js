/* Application Timeline: what changed and when, from the activity records. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), sel = document.querySelector("[data-opp]"), loaded = false;
  function load() {
    SM.get("activity" + (sel.value ? "?opportunity_id=" + sel.value : "")).then(function (r) {
      if (!loaded) { loaded = true; r.opportunities.forEach(function (o) { sel.add(new Option(o.title, o.id)); }); }
      SM.render(root, r.events.length ? '<section class="sm-card"><ol class="sm-timeline">' + r.events.map(function (e) {
        return "<li><b>" + SM.esc(e.label) + "</b> " + (e.opportunity_id && !sel.value ? '<a href="/scholar-manager/opportunities/' + e.opportunity_id + '#timeline">' + SM.esc(e.opportunity_title || "") + "</a>" : "") + "<span class=\"sm-muted\"> " + SM.esc(e.summary) + "</span><time>" + SM.dateTime(e.created_at) + "</time></li>";
      }).join("") + "</ol></section>" : SM.empty("clock", "No activity yet", "Adding opportunities, changing statuses, completing tasks and uploading documents are recorded here."));
    }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); });
  }
  SM.reload = load; sel.addEventListener("change", load); load();
})();
