/* My profile: the shared profile form (run by discover.js). This script keeps the Manager's copy of the profile in step with it.
   How each rule compares with the profile is shown on the item's own Track screen. */
(function () {
  "use strict";
  var form = document.querySelector("[data-dc-profile]");
  SM.get("profile").then(function (pr) {
    if (SM.offerProfile(pr.profile)) form.dispatchEvent(new CustomEvent("dc-profile-load"));
  }).catch(function (e) { SM.toast(e.message, "error"); });
  form.addEventListener("dc-profile-saved", function () {
    SM.resyncProfile();
    SM.get("profile").then(function () { SM.toast("Profile saved.", "success"); }).catch(function (e) { SM.toast(e.message, "error"); });
  });
})();
