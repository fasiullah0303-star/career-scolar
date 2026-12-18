/* Settings: account, password, reminder preferences, data export and account deletion. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), S = JSON.parse(document.getElementById("sm-set").textContent);
  function draw(p) {
    SM.render(root, '<div class="sm-grid2"><section class="sm-card"><h2>Account</h2><dl class="sm-dl"><dt>Email</dt><dd>' + SM.esc(S.email) + "</dd><dt>Verified</dt><dd>" + (S.verified ? "Yes" : "No") + "</dd></dl>" +
      (!S.verified && S.email_ready ? '<button class="btn btn-ghost" type="button" data-resend>Send verification email</button>' : "") +
      '<h3>Change password</h3><form class="sm-form" data-pw novalidate><label for="pw-c">Current password</label><input id="pw-c" name="current" type="password" autocomplete="current-password" required><label for="pw-n">New password <span class="sm-opt">(10 characters or more)</span></label><input id="pw-n" name="new" type="password" autocomplete="new-password" minlength="10" required><button class="btn btn-primary" type="submit">Change password</button></form></section>' +
      '<section class="sm-card"><h2>Reminder preferences</h2><form class="sm-form" data-pref novalidate><label for="pf-lead">Warn me about deadlines this many days ahead</label><input id="pf-lead" name="deadline_lead" type="number" min="1" max="60" value="' + p.deadline_lead + '">' +
      '<label class="sm-check"><input type="checkbox" name="email_reminders" ' + (p.email_reminders ? "checked" : "") + (S.email_ready && S.verified ? "" : " disabled") + '> <span>Email me reminders' + (S.email_ready ? (S.verified ? "" : " (verify your email first)") : " (email is not set up on this site)") + '</span></label><button class="btn btn-primary" type="submit">Save preferences</button></form></section></div>' +
      '<section class="sm-card"><h2>Your data</h2><p>Download everything Scholar Manager stores about you (documents can be downloaded one by one from the vault), or delete your account and all of it permanently.</p><div class="sm-actions"><a class="btn btn-ghost" href="/scholar-manager/api/account/export" download="scholar-manager-data.json">Export my data</a><button class="btn btn-ghost sm-danger" type="button" data-delete>Delete my account</button></div></section>');
    var pf = root.querySelector("[data-pref]");
    SM.submit(pf, function (d) { return SM.put("preferences", { deadline_lead: +d.deadline_lead, email_reminders: !!d.email_reminders }); }, function () { SM.toast("Preferences saved.", "success"); });
    var pw = root.querySelector("[data-pw]");
    SM.submit(pw, function (d) { return SM.put("/account/password", { current: d.current, new: d.new }); }, function () { pw.reset(); SM.toast("Password changed.", "success"); });
    var rs = root.querySelector("[data-resend]");
    if (rs) rs.addEventListener("click", function () { SM.post("/account/resend-verification").then(function () { SM.toast("Verification email sent.", "success"); }).catch(SM.fail); });
    root.querySelector("[data-delete]").addEventListener("click", function () {
      SM.dialog('<h2 id="sm-dialog-title">Delete your account?</h2><p>This permanently deletes your opportunities, documents, reminders and profile. It cannot be undone.</p><form class="sm-form" novalidate><label for="del-pw">Type your password to confirm</label><input id="del-pw" name="password" type="password" autocomplete="current-password" required><div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn sm-btn-danger" type="submit">Delete everything</button></div></form>', function (b) {
        SM.submit(b.querySelector("form"), function (d) { return SM.api("DELETE", "account", { password: d.password, confirm: "DELETE" }); }, function () { window.location = "/"; });
      });
    });
  }
  SM.get("preferences").then(function (r) { draw(r.preferences); }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); });
})();
