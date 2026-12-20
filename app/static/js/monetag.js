/* Monetag ad formats. Nothing here runs until the visitor allows advertising in the cookie banner:
   /static/js/site.js (consent()) calls window.csMonetag.load() only then. Which formats a page gets is set by the
   page itself in <body data-adnet="...">:
     full  : guides and list pages  -> Push, In-Page Push, Vignette
     light : home and hub pages     -> Push, In-Page Push
     none  : everything else (listing details with the Apply buttons, search, tools, legal and contact pages)
   Vignette is also rate-limited here, per visitor and per device. The limit is ours, not a Monetag setting: the browser
   remembers when it was last started and does not start it again too soon. If the browser cannot remember (storage
   blocked), Vignette is not started at all.
   OnClick (pop-under, zone 12533123) is deliberately NOT loaded: the owner switched it off. To bring it back, add the zone
   to ZONES and call it from load() like Vignette, with a limit such as everyHours: 24, and add al5sm.com and 255md.com to
   the Content-Security-Policy in app/security.py. */
(function () {
  "use strict";
  var HOUR = 3600000;
  var ZONES = {
    push:     { src: "https://5gvci.com/act/files/tag.min.js?z=12532599", cfasync: true },    // Push notifications
    inpage:   { src: "https://nap5k.com/tag.min.js", zone: "12533756" },                      // In-Page Push (banner)
    vignette: { src: "https://n6wxm.com/vignette.min.js", zone: "12533595", everyHours: 6 }   // Vignette banner
  };
  var loaded = false;

  // true when this format may start now (and records that it did); false when it started too recently or storage is unavailable
  function due(name, hours) {
    try {
      var key = "cs_ad_" + name, now = Date.now(), last = parseInt(window.localStorage.getItem(key), 10);
      if (last && now - last >= 0 && now - last < hours * HOUR) return false;
      window.localStorage.setItem(key, String(now));
      return window.localStorage.getItem(key) === String(now);
    } catch (e) { return false; }
  }
  function add(z) {
    var s = document.createElement("script");
    s.src = z.src; s.async = true;
    if (z.zone) s.setAttribute("data-zone", z.zone);
    if (z.cfasync) s.setAttribute("data-cfasync", "false");
    (document.body || document.documentElement).appendChild(s);
  }
  function load() {
    var level = document.body && document.body.getAttribute("data-adnet");
    if (loaded || (level !== "full" && level !== "light")) return;
    loaded = true;
    add(ZONES.push);
    add(ZONES.inpage);
    if (level === "full") {
      if (due("vignette", ZONES.vignette.everyHours)) add(ZONES.vignette);
    }
  }
  window.csMonetag = { load: load };
}());
