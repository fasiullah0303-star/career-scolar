/* Eligibility Check: your profile (the facts requirements are checked against) and the result for every opportunity. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), B = "/scholar-manager";
  var countries = document.querySelector("template[data-sm-countries]").innerHTML, degrees = document.querySelector("template[data-sm-degrees]").innerHTML;
  var COMPLETED = [["none", "No qualification yet"], ["school", "School (Matric / Grade 9-10)"], ["intermediate", "Intermediate (Grade 11-12 / A-levels)"], ["bachelors", "Bachelor's degree"], ["masters", "Master's degree"], ["phd", "PhD"]];
  var SCALES = [["percentage", "Percentage"], ["cgpa4", "CGPA out of 4"], ["cgpa5", "CGPA out of 5"], ["cgpa10", "CGPA out of 10"]];
  var AGES = [["", "Prefer not to say"], ["under18", "Under 18"], ["18-24", "18 to 24"], ["25-34", "25 to 34"], ["35plus", "35 or older"]];
  var state = null;

  function sel(name, label, options, val, blank) { return '<div><label for="p-' + name + '">' + label + '</label><select id="p-' + name + '" name="' + name + '">' + (blank ? '<option value="">' + blank + "</option>" : "") + options + "</select></div>"; }
  function profileCard(p, gaps) {
    return '<section class="sm-card"><div class="sm-card-head"><h2>' + SM.icon("users") + ' Your profile</h2></div>' +
      (gaps.length ? '<p class="sm-note amber">Still missing: ' + gaps.map(SM.esc).join(", ") + ". Requirements that depend on these cannot be checked yet.</p>" : "") +
      '<form class="sm-form" data-pform novalidate><div class="sm-row2">' + sel("nationality", "Nationality", countries, p.nationality, "Choose…") + sel("residence", "Country of residence", countries, p.residence, "Choose…") + "</div>" +
      '<div class="sm-row2">' + sel("completed", "Highest completed qualification", SM.opts(COMPLETED, p.completed), p.completed) + sel("desired_degree", "Degree you want to study", degrees, p.desired_degree, "Choose…") + "</div>" +
      '<div class="sm-row2">' + sel("grading_scale", "Grading system", SM.opts(SCALES, p.grading_scale, "Choose…")) + '<div><label for="p-grade">Your grade</label><input id="p-grade" name="grade" inputmode="decimal" value="' + SM.esc(p.grade == null ? "" : p.grade) + '"></div></div>' +
      '<div class="sm-row2">' + sel("age_range", "Age range", SM.opts(AGES, p.age_range)) + '<div><label for="p-subjects">Subjects or degree fields</label><input id="p-subjects" name="subjects" placeholder="e.g. Computer Science" value="' + SM.esc((p.subjects || []).join(", ")) + '"></div></div>' +
      '<div class="sm-row2"><div><label for="p-ielts">IELTS score <span class="sm-opt">(if you have one)</span></label><input id="p-ielts" name="ielts_score" inputmode="decimal" value="' + SM.esc(p.ielts_score == null ? "" : p.ielts_score) + '"></div><div><label for="p-toefl">TOEFL score <span class="sm-opt">(if you have one)</span></label><input id="p-toefl" name="toefl_score" inputmode="numeric" value="' + SM.esc(p.toefl_score == null ? "" : p.toefl_score) + '"></div></div>' +
      '<label class="sm-check"><input type="checkbox" name="research_experience" ' + (p.research_experience ? "checked" : "") + '> <span>I have research experience</span></label><label class="sm-check"><input type="checkbox" name="work_experience" ' + (p.work_experience ? "checked" : "") + '> <span>I have work experience</span></label>' +
      '<div class="sm-actions"><button class="btn btn-primary" type="submit">Save profile</button><button class="btn btn-ghost" type="button" data-import title="Copies the profile you saved in the Smart Scholarship Matcher on this device">Import from Smart Scholarship Matcher</button></div></form></section>';
  }
  function fill(p) {
    var f = root.querySelector("[data-pform]");
    ["nationality", "residence", "desired_degree"].forEach(function (k) { if (p[k]) f[k].value = p[k]; });
    SM.submit(f, function (d) {
      var prof = Object.assign({}, state.profile, d, { subjects: (d.subjects || "").split(",").map(function (s) { return s.trim(); }).filter(Boolean),
        ielts_status: d.ielts_score ? "have" : "none", toefl_status: d.toefl_score ? "have" : "none" });
      return SM.put("profile", { profile: prof });
    }, function () { SM.toast("Profile saved. Eligibility results updated.", "success"); load(); });
    f.querySelector("[data-import]").addEventListener("click", function () {
      var raw; try { raw = JSON.parse(localStorage.getItem("cs_profile") || "null"); } catch (e) { raw = null; }
      if (!raw) return SM.toast("No Matcher profile was found on this device. Fill in the form instead.", "error");
      SM.post("profile/import", { profile: raw }).then(function () { SM.toast("Imported from the Smart Scholarship Matcher.", "success"); load(); }).catch(SM.fail);
    });
  }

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
        state = { profile: pr.profile };
        SM.render(root, profileCard(pr.profile, pr.gaps) + '<h2 class="sm-h2">Results by opportunity</h2>' + results(d.items) +
          '<details class="sm-card"><summary><b>How is this calculated?</b></summary><p>Each requirement you add is compared with your profile and marked <b>Meets Requirement</b>, <b>Does Not Meet</b> or <b>Needs Confirmation</b>, with the reason. Missing information is never treated as a failure, and an unknown is never treated as a success. The ring shows how many requirements are met out of the total, never a chance of winning. ' +
          "<b>Meets all requirements</b> needs every requirement met from your profile, a list you marked complete and nothing that only you confirmed; <b>Needs confirmation</b> is an estimate: nothing is clearly unmet, but something is unchecked; <b>Does not meet requirements</b> means a stated requirement is clearly not met. Scholar Manager never invents requirements.</p><p class=\"sm-disclaimer\">" + SM.esc(d.disclaimer) + "</p></details>");
        fill(pr.profile);
      });
    }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); });
  }
  SM.reload = load; load();
})();
