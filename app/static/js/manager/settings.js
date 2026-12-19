/* Settings: account, password, reminder preferences, data export and account deletion. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), S = JSON.parse(document.getElementById("sm-set").textContent);
  function drawLocal(p) {
    SM.render(root, '<div class="sm-grid2"><section class="sm-card"><h2>Where your data is</h2><p>This testing version has no accounts. Your profile, opportunities, documents, reminders and checklist are saved <b>in this browser on this device</b> and stay after you refresh or restart the browser. The server does not store them.</p>' +
      '<p class="sm-small sm-muted">If you clear this site\'s browser data, use private browsing, or switch device or browser, your workspace will not be there. There is no recovery in this version.</p><p class="sm-small" data-persist>Checking browser storage...</p></section>' +
      '<section class="sm-card"><h2>Reminder preferences</h2><form class="sm-form" data-pref novalidate><label for="pf-lead">Warn me about deadlines this many days ahead</label><input id="pf-lead" name="deadline_lead" type="number" min="1" max="60" value="' + p.deadline_lead + '"><button class="btn btn-primary" type="submit">Save preferences</button></form></section>' +
      '<section class="sm-card"><h2>Your data</h2><p>Everything here is stored only in this browser. Download a full backup (records and documents) now and then, restore it on this or another device, or erase everything this tool keeps in this browser.</p><div class="sm-actions"><button class="btn btn-primary" type="button" data-backup>Download full backup (records and documents)</button><button class="btn btn-ghost" type="button" data-restore-open>Restore from a backup</button><input type="file" accept=".json,application/json" data-restore-file hidden aria-label="Choose a backup file"><button class="btn btn-ghost" type="button" data-export>Download records only</button><button class="btn btn-ghost sm-danger" type="button" data-delete>Erase data on this device</button></div></section></div>');
    SM.submit(root.querySelector("[data-pref]"), function (d) { return SM.put("preferences", { deadline_lead: +d.deadline_lead, email_reminders: false }); }, function () { SM.toast("Preferences saved.", "success"); });
    Promise.all([SMStore.persisted(), SMStore.isMemoryOnly()]).then(function (r) {
      root.querySelector("[data-persist]").textContent = r[1] ? "Your browser is blocking local storage, so this workspace will be lost when you close the tab." : r[0] ? "Browser storage: protected (the browser will not clear it automatically)." : "Browser storage: standard (the browser may clear it if the device runs low on space).";
    });
    var rf = root.querySelector("[data-restore-file]");
    root.querySelector("[data-backup]").addEventListener("click", function (e) {
      var b = e.currentTarget; b.disabled = true;
      SMBackup.build().then(function (o) { SMBackup.download(o); SM.toast("Backup downloaded. Keep the file somewhere safe (for example your email or cloud drive).", "success"); }).catch(SM.fail).then(function () { b.disabled = false; });
    });
    root.querySelector("[data-restore-open]").addEventListener("click", function () { rf.value = ""; rf.click(); });
    rf.addEventListener("change", function () {
      SMBackup.readFile(rf.files[0]).then(function (obj) {
        var c = SMBackup.check(obj);
        if (!c.ok) throw new Error(c.error);
        return SM.confirm({ title: "Replace this workspace with the backup?", text: "Everything now in this browser (records, documents, profile and saved list) is replaced by the backup's " + (obj.tables.mgr_opportunities || []).length + " opportunities and " + c.files.length + " documents. This cannot be undone.", ok: "Restore backup", danger: true }).then(function (ok) {
          if (ok === false) return;
          return SMBackup.restore(c).then(function () { SM.toast("Backup restored.", "success"); window.location = "/scholar-manager"; });
        });
      }).catch(function (e) { SM.toast(e.message || "That backup could not be restored.", "error"); });
    });
    root.querySelector("[data-export]").addEventListener("click", function () {
      SMStore.workspace().then(function (ws) {
        var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify(ws, null, 2)], { type: "application/json" })); a.download = "scholar-manager-records.json"; document.body.appendChild(a); a.click(); a.remove();
      });
    });
    root.querySelector("[data-delete]").addEventListener("click", function () {
      SM.confirm({ title: "Erase data on this device?", text: "This permanently deletes your opportunities, documents, reminders and profile from this browser. It cannot be undone.", ok: "Erase everything", danger: true }).then(function (ok) {
        if (ok === false) return;
        SMStore.clear().then(function () {
          ["sm_onboard", "sm_notify", "sm_notified"].forEach(function (k) { try { localStorage.removeItem(k); } catch (e) { /* nothing to clear */ } });   // the guide and notification choices are part of the data on this device
          window.location = "/scholar-manager";
        });
      });
    });
  }
  function draw(p) {
    if (S.local) return drawLocal(p);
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
