/* Scholar Manager local mode: the workspace lives in this browser (IndexedDB). Nothing personal is stored on the server.
   Layout: store "tables" = one record per table ({name, rows}); store "blobs" = uploaded files, keyed by document-version id.
   This file is the ONLY place that knows where data is kept. Accounts or cloud sync can later swap it for a server-backed store with the same functions. */
(function () {
  "use strict";
  var DB_NAME = "scholar-manager-local", VERSION = 1, db = null, mem = { tables: {}, blobs: {} }, memoryOnly = false, queue = Promise.resolve();

  function open() {
    if (db || memoryOnly) return Promise.resolve(db);
    return new Promise(function (resolve) {
      var req;
      try { req = indexedDB.open(DB_NAME, VERSION); } catch (e) { memoryOnly = true; return resolve(null); }
      req.onupgradeneeded = function () {
        var d = req.result;
        if (!d.objectStoreNames.contains("tables")) d.createObjectStore("tables", { keyPath: "name" });
        if (!d.objectStoreNames.contains("blobs")) d.createObjectStore("blobs");
      };
      req.onsuccess = function () { db = req.result; db.onversionchange = function () { db.close(); db = null; }; resolve(db); };
      req.onerror = req.onblocked = function () { memoryOnly = true; resolve(null); };   // e.g. some private-browsing modes: keep working, but only until the tab closes
    });
  }
  function tx(stores, mode, fn) {
    return open().then(function (d) {
      if (!d) return fn(null);
      return new Promise(function (resolve, reject) {
        var t = d.transaction(stores, mode), out;
        out = fn(t);
        t.oncomplete = function () { resolve(out && out.result !== undefined ? out.result : out); };
        t.onerror = t.onabort = function () { reject(t.error || new Error("Browser storage failed.")); };
      });
    });
  }
  function all(store) {
    return open().then(function (d) {
      if (!d) return store === "tables" ? Object.keys(mem.tables).map(function (k) { return { name: k, rows: mem.tables[k] }; }) : [];
      return new Promise(function (resolve, reject) {
        var r = d.transaction(store, "readonly").objectStore(store).getAll();
        r.onsuccess = function () { resolve(r.result); }; r.onerror = function () { reject(r.error); };
      });
    });
  }

  var Store = window.SMStore = {
    /* Every table's rows, as {table: rows}. */
    workspace: function () { return all("tables").then(function (list) { var ws = {}; list.forEach(function (t) { ws[t.name] = t.rows; }); return ws; }); },
    /* Replace the given tables ({table: rows}) in one transaction. */
    apply: function (changed) {
      var names = Object.keys(changed || {});
      if (!names.length) return Promise.resolve();
      return open().then(function (d) {
        if (!d) { names.forEach(function (n) { mem.tables[n] = changed[n]; }); return; }
        return tx(["tables"], "readwrite", function (t) { names.forEach(function (n) { t.objectStore("tables").put({ name: n, rows: changed[n] }); }); });
      });
    },
    putBlob: function (id, blob) {
      return open().then(function (d) {
        if (!d) { mem.blobs[id] = blob; return; }
        return tx(["blobs"], "readwrite", function (t) { t.objectStore("blobs").put(blob, id); });
      });
    },
    getBlob: function (id) {
      return open().then(function (d) {
        if (!d) return mem.blobs[id] || null;
        return new Promise(function (resolve, reject) {
          var r = d.transaction("blobs", "readonly").objectStore("blobs").get(id);
          r.onsuccess = function () { resolve(r.result || null); }; r.onerror = function () { reject(r.error); };
        });
      });
    },
    /* Remove stored files whose version no longer exists (a document or version was deleted). */
    pruneBlobs: function (liveIds) {
      var keep = {}; liveIds.forEach(function (i) { keep[i] = true; });
      return open().then(function (d) {
        if (!d) { Object.keys(mem.blobs).forEach(function (k) { if (!keep[k]) delete mem.blobs[k]; }); return; }
        return new Promise(function (resolve, reject) {
          var t = d.transaction("blobs", "readwrite"), cur = t.objectStore("blobs").openKeyCursor();
          cur.onsuccess = function () { var c = cur.result; if (c) { if (!keep[c.key]) t.objectStore("blobs").delete(c.key); c.continue(); } };
          t.oncomplete = resolve; t.onerror = t.onabort = function () { reject(t.error); };
        });
      });
    },
    /* Erase everything this tool keeps in this browser. */
    clear: function () {
      mem = { tables: {}, blobs: {} };
      return open().then(function (d) { if (d) return tx(["tables", "blobs"], "readwrite", function (t) { t.objectStore("tables").clear(); t.objectStore("blobs").clear(); }); });
    },
    /* Every stored file as [{id, blob}] (used by the full backup). */
    allBlobs: function () {
      return open().then(function (d) {
        if (!d) return Object.keys(mem.blobs).map(function (k) { return { id: k, blob: mem.blobs[k] }; });
        return new Promise(function (resolve, reject) {
          var out = [], t = d.transaction("blobs", "readonly"), cur = t.objectStore("blobs").openCursor();
          cur.onsuccess = function () { var c = cur.result; if (c) { out.push({ id: c.key, blob: c.value }); c.continue(); } };
          t.oncomplete = function () { resolve(out); }; t.onerror = t.onabort = function () { reject(t.error); };
        });
      });
    },
    /* Replace the whole workspace with a backup's tables and files. Everything is checked first; nothing is changed if anything is wrong. */
    replaceAll: function (tables, files) {
      return Store.clear().then(function () { return Store.apply(tables); }).then(function () {
        return files.reduce(function (p, f) { return p.then(function () { return Store.putBlob(f.id, f.blob); }); }, Promise.resolve());
      });
    },
    /* Ask the browser not to evict this data when space is low (best effort; some browsers decide on their own). */
    persist: function () {
      if (navigator.storage && navigator.storage.persist) return navigator.storage.persist().catch(function () { return false; });
      return Promise.resolve(false);
    },
    persisted: function () { return navigator.storage && navigator.storage.persisted ? navigator.storage.persisted().catch(function () { return false; }) : Promise.resolve(false); },
    isMemoryOnly: function () { return open().then(function () { return memoryOnly; }); },
    /* Run read-modify-write steps one after another so two quick actions in one tab never overwrite each other. */
    serial: function (fn) { var p = queue.then(fn, fn); queue = p.catch(function () {}); return p; }
  };
})();
