/* My profile: the shared profile form (run by discover.js) and, under it, the eligibility result for every opportunity. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), B = "/scholar-manager";
  var form = document.querySelector("[data-dc-profile]");

  function results(items) {
    if (!items.length) return SM.empty("shield", "Nothing to check yet", "Add an opportunity and its requirements. Each requirement is then checked against your profile.", '<a class="btn btn-primary" href="' + B + '/opportunities?new=1">Add opportunity</a>');
    return '<div class="sm-list">' + items.map(function (d) {
      var a = d.assessment, o = d.opportunity;
      return '<article class="sm-card sm-elig">' + SM.ring(a.verified, a.total, SM.eligClass(a.overall), "met") + '<div class="grow"><h3><a href="' + B + "/opportunities/" + o.id + '#requirements">' + SM.esc(o.title) + "</a></h3><p>" + SM.badge(a.overall_label, SM.eligClass(a.overall) || "green") + "</p><p>" + SM.esc(a.explanation) + "</p>" +
        (a.recommendations.length ? '<ul class="sm-bullets">' + a.recommendations.slice(0, 3).map(function (x) { return "<li>" + SM.esc(x) + "</li>"; }).join("") + "</ul>" : "") + "</div></article>";
    }).join("") + "</div>";
  }
  function load() {
    SM.get("eligibility").then(function (d) {
      SM.get("profile").then(function (pr) {
        if (SM.offerProfile(pr.profile)) form.dispatchEvent(new CustomEvent("dc-profile-load"));
        SM.render(root, (pr.gaps.length ? '<p class="sm-note amber">Still missing: ' + pr.gaps.map(SM.esc).join(", ") + ". Requirements that depend on these cannot be checked yet.</p>" : "") + '<h2 class="sm-h2">Do I meet the rules?</h2>' + results(d.items) +
          '<details class="sm-card"><summary><b>How is this calculated?</b></summary><p>Each requirement you add is compared with your profile and marked <b>Meets Requirement</b>, <b>Does Not Meet</b> or <b>Needs Confirmation</b>, with the reason. Missing information is never treated as a failure, and an unknown is never treated as a success. The ring shows how many requirements are met out of the total, never a chance of winning. ' +
          "<b>Meets all requirements</b> needs every requirement met from your profile, a list you marked complete and nothing that only you confirmed; <b>Needs confirmation</b> is an estimate: nothing is clearly unmet, but something is unchecked; <b>Does not meet requirements</b> means a stated requirement is clearly not met. Scholar Manager never invents requirements.</p><p class=\"sm-disclaimer\">" + SM.esc(d.disclaimer) + "</p></details>");
      });
    }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); });
  }
  form.addEventListener("dc-profile-saved", function () { SM.resyncProfile(); SM.toast("Profile saved. Eligibility results updated.", "success"); load(); });
  SM.reload = load; load();
})();
