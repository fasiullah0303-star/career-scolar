/* Scholar Manager backup: one file with everything (records, uploaded documents, and the profile / saved list / reminders kept by the site).
   Export and import run in the browser; nothing is sent anywhere. Needs local-store.js and core.js. */
(function () {
  "use strict";
  var FORMAT = "scholar-manager-backup", VERSION = 1, MAX_BYTES = 200 * 1024 * 1024, MAX_FILE = 6 * 1024 * 1024;
  var LS_KEYS = ["cs_profile", "cs_saved", "cs_reminders", "cs_apps", "cs_recent", "cs_compare", "sm_onboard", "sm_notify"];
  var MIMES = { "application/pdf": 1, "image/png": 1, "image/jpeg": 1, "application/vnd.openxmlformats-officedocument.wordprocessingml.document": 1 };
  var LAST = "sm_last_backup";

  function toB64(blob) {
    return new Promise(function (resolve, reject) {
      var r = new FileReader();
      r.onload = function () { var s = String(r.result), i = s.indexOf(","); resolve(i >= 0 ? s.slice(i + 1) : ""); };
      r.onerror = function () { reject(new Error("A file could not be read.")); };
      r.readAsDataURL(blob);
    });
  }
  function fromB64(b64, mime) {
    var bin = atob(b64), n = bin.length, arr = new Uint8Array(n);
    for (var i = 0; i < n; i++) arr[i] = bin.charCodeAt(i);
    return new Blob([arr], { type: mime });
  }
  function readLocal() {
    var o = {};
    LS_KEYS.forEach(function (k) { try { var v = localStorage.getItem(k); if (v !== null) o[k] = v; } catch (e) { /* storage unavailable */ } });
    return o;
  }

  /* Build the backup object. */
  function build() {
    return Promise.all([SMStore.workspace(), SMStore.allBlobs()]).then(function (r) {
      return Promise.all(r[1].map(function (f) { return toB64(f.blob).then(function (b64) { return { id: f.id, mime: f.blob.type || "application/octet-stream", data: b64 }; }); })).then(function (files) {
        return { format: FORMAT, version: VERSION, exported_at: new Date().toISOString(), tables: r[0], files: files, local: readLocal() };
      });
    });
  }
  function download(obj) {
    var name = "scholar-manager-backup-" + new Date().toISOString().slice(0, 10) + ".json";
    var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify(obj)], { type: "application/json" })); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    try { localStorage.setItem(LAST, String(Date.now())); } catch (e) { /* storage unavailable */ }
  }

  /* Check a parsed backup. Returns {ok, error, tables, files, local}. Pure: it changes nothing. */
  function check(obj) {
    function no(m) { return { ok: false, error: m }; }
    if (!obj || typeof obj !== "object" || obj.format !== FORMAT) return no("This is not a Scholar Manager backup file.");
    if (obj.version !== VERSION) return no("This backup was made by a different version and cannot be read.");
    if (!obj.tables || typeof obj.tables !== "object" || Array.isArray(obj.tables)) return no("The backup has no records in it.");
    var names = Object.keys(obj.tables);
    for (var i = 0; i < names.length; i++) {
      if (!/^[a-z_]{1,40}$/.test(names[i]) || !Array.isArray(obj.tables[names[i]])) return no("The backup records are damaged.");
    }
    var files = Array.isArray(obj.files) ? obj.files : [];
    var out = [];
    for (var j = 0; j < files.length; j++) {
      var f = files[j];
      var idOk = f && ((typeof f.id === "number" && isFinite(f.id) && f.id >= 0) || (typeof f.id === "string" && /^[\w.-]{1,64}$/.test(f.id)));
      if (!idOk || typeof f.data !== "string" || !MIMES[f.mime]) return no("A document in the backup is damaged or not an allowed type.");
      if (f.data.length > MAX_FILE * 1.4) return no("A document in the backup is too large.");
      out.push(f);
    }
    var local = {};
    if (obj.local && typeof obj.local === "object") LS_KEYS.forEach(function (k) { if (typeof obj.local[k] === "string" && obj.local[k].length < 500000) local[k] = obj.local[k]; });
    return { ok: true, tables: obj.tables, files: out, local: local };
  }

  function restore(checked) {
    var blobs = checked.files.map(function (f) { return { id: f.id, blob: fromB64(f.data, f.mime) }; });
    return SMStore.replaceAll(checked.tables, blobs).then(function () {
      Object.keys(checked.local).forEach(function (k) { try { localStorage.setItem(k, checked.local[k]); } catch (e) { /* storage unavailable */ } });
      return SMStore.persist();
    });
  }

  function readFile(file) {
    return new Promise(function (resolve, reject) {
      if (!file) return reject(new Error("Choose a backup file."));
      if (file.size > MAX_BYTES) return reject(new Error("That file is too large to be a backup."));
      var r = new FileReader();
      r.onload = function () { try { resolve(JSON.parse(String(r.result))); } catch (e) { reject(new Error("That file is not a readable backup.")); } };
      r.onerror = function () { reject(new Error("That file could not be read.")); };
      r.readAsText(file);
    });
  }

  window.SMBackup = { build: build, download: download, check: check, restore: restore, readFile: readFile, LAST: LAST,
    /* true when there is something worth saving and no backup was made in the last `days` days */
    due: function (days) {
      return SMStore.workspace().then(function (ws) {
        var has = (ws.mgr_opportunities || []).length || (ws.mgr_documents || []).length;
        var last = 0; try { last = +localStorage.getItem(LAST) || 0; } catch (e) { last = 0; }
        return !!has && (Date.now() - last > days * 86400000);
      });
    } };
})();
