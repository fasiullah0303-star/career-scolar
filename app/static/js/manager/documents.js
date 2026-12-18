/* Documents Vault: private files, versions, expiry, and where each one is used. */
(function () {
  "use strict";
  var root = document.querySelector("[data-sm-root]"), chips = document.querySelector("[data-chips]"), usageEl = document.querySelector("[data-usage]");
  var cats = document.querySelector("template[data-sm-cats]").innerHTML, CATS = [], docs = [], filter = "";
  var ICON = { "application/pdf": "PDF", "image/png": "IMG", "image/jpeg": "IMG" };
  var F = "/scholar-manager/api/documents/";

  function card(d) {
    var flag = d.expired ? SM.badge("Expired", "red") : d.expiring_soon ? SM.badge("Expires soon", "amber") : "";
    return '<article class="sm-card sm-doc" data-id="' + d.id + '"><div class="sm-doc-ico" aria-hidden="true">' + (ICON[d.mime] || "DOC") + "</div><h3>" + SM.esc(d.title) + "</h3><div class=\"sm-chips\">" + SM.badge(d.category_label) + " " + flag + "</div>" +
      (d.description ? '<p class="sm-muted sm-small">' + SM.esc(d.description) + "</p>" : "") +
      '<small class="sm-muted">' + SM.esc(d.file_name || "") + " · " + SM.size(d.size_bytes || 0) + " · version " + d.version_no + (d.expiry_date ? " · expires " + SM.date(d.expiry_date) : "") + (d.used_in ? " · used in " + d.used_in + " application" + (d.used_in > 1 ? "s" : "") : " · not used yet") + "</small>" +
      '<div class="sm-actions">' + (SM.local ? (d.previewable ? '<button class="btn btn-ghost btn-sm" type="button" data-open="inline">Preview</button>' : "") + '<button class="btn btn-ghost btn-sm" type="button" data-open="save">Download</button>' :
        (d.previewable ? '<a class="btn btn-ghost btn-sm" href="' + F + d.id + '/file?inline=1" target="_blank" rel="noopener">Preview</a>' : "") + '<a class="btn btn-ghost btn-sm" href="' + F + d.id + '/file" download>Download</a>') +
      '<button class="btn btn-ghost btn-sm" type="button" data-edit>Rename</button><button class="btn btn-ghost btn-sm" type="button" data-ver>New version' + (d.versions > 1 ? " (" + d.versions + ")" : "") + '</button><button class="sm-iconbtn danger" type="button" data-del aria-label="Delete ' + SM.esc(d.title) + '">' + SM.icon("trash") + "</button></div></article>";
  }
  function draw() {
    chips.innerHTML = [["", "All"]].concat(CATS).map(function (c) { return '<button class="sm-chip" type="button" aria-pressed="' + (filter === c[0]) + '" data-cat="' + SM.esc(c[0]) + '">' + SM.esc(c[1]) + "</button>"; }).join("");
    var rows = docs.filter(function (d) { return !filter || d.category === filter; });
    SM.render(root, rows.length ? '<div class="sm-docs">' + rows.map(card).join("") + "</div>" :
      SM.empty("file", filter ? "Nothing in this category" : "Your vault is empty", "Upload your CV, transcripts, passport and other documents once, then reuse them across applications. Files are private to you.", '<button class="btn btn-primary" type="button" data-upload>Upload document</button>'));
  }
  function apply(r) { if (r.documents) docs = r.documents; if (r.usage) usageEl.textContent = SM.size(r.usage.bytes) + " of " + SM.size(r.usage.max_bytes) + " used · " + r.usage.files + " files"; draw(); }
  function load() { SM.render(root, SM.skeleton(3)); SM.get("documents").then(function (r) { CATS = r.categories; apply(r); }).catch(function (e) { SM.render(root, SM.errorBox(e.message)); }); }
  SM.reload = load;

  function upload() {
    SM.dialog('<h2 id="sm-dialog-title">Upload a document</h2><form class="sm-form" novalidate><label for="u-file">File <span class="sm-opt">(PDF, PNG, JPG or Word .docx, up to 5 MB)</span></label><input id="u-file" name="file" type="file" accept=".pdf,.png,.jpg,.jpeg,.docx" required>' +
      '<label for="u-title">Name</label><input id="u-title" name="title" maxlength="120" required><label for="u-cat">Category</label><select id="u-cat" name="category">' + cats + '</select>' +
      '<label for="u-desc">Description <span class="sm-opt">(optional)</span></label><input id="u-desc" name="description" maxlength="300"><label for="u-exp">Expiry date <span class="sm-opt">(optional, e.g. passport)</span></label><input id="u-exp" name="expiry_date" type="date">' +
      '<div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">Upload</button></div></form>', function (b) {
      var f = b.querySelector("form");
      f.file.addEventListener("change", function () { if (!f.title.value && f.file.files[0]) f.title.value = f.file.files[0].name.replace(/\.[^.]+$/, "").slice(0, 120); });
      SM.submit(f, function () {
        var fd = new FormData(); ["title", "category", "description", "expiry_date"].forEach(function (k) { fd.append(k, f[k].value); }); if (f.file.files[0]) fd.append("file", f.file.files[0]);
        return SM.api("POST", "documents", fd);
      }, function (r) { SM.closeDialog(); SM.toast("Document uploaded.", "success"); apply(r); });
    });
  }
  function find(el) { var a = el.closest("[data-id]"); return a && docs.filter(function (d) { return d.id === +a.getAttribute("data-id"); })[0]; }
  document.addEventListener("click", function (e) {
    var c = e.target.closest("[data-cat]"); if (c) { filter = c.getAttribute("data-cat"); return draw(); }
    if (e.target.closest("[data-upload]")) return upload();
    var op = e.target.closest("[data-open]"); if (op) { var od = find(op); if (od) SM.openFile(od.id, op.getAttribute("data-open") === "inline"); return; }
    var d = find(e.target); if (!d) return;
    if (e.target.closest("[data-edit]")) SM.dialog('<h2 id="sm-dialog-title">Edit document</h2><form class="sm-form" novalidate><label for="e-title">Name</label><input id="e-title" name="title" maxlength="120" value="' + SM.esc(d.title) + '"><label for="e-cat">Category</label><select id="e-cat" name="category">' + cats + '</select><label for="e-desc">Description</label><input id="e-desc" name="description" maxlength="300" value="' + SM.esc(d.description || "") + '"><label for="e-exp">Expiry date</label><input id="e-exp" name="expiry_date" type="date" value="' + SM.esc(d.expiry_date || "") + '"><div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">Save</button></div></form>', function (b) {
      var f = b.querySelector("form"); f.category.value = d.category;
      SM.submit(f, function (x) { return SM.patch("documents/" + d.id, { title: x.title, category: x.category, description: x.description, expiry_date: x.expiry_date }); }, function (r) { SM.closeDialog(); SM.toast("Saved.", "success"); apply(r); });
    });
    if (e.target.closest("[data-ver]")) SM.dialog('<h2 id="sm-dialog-title">New version of "' + SM.esc(d.title) + '"</h2><p class="sm-muted sm-small">Applications keep using this document and see the newest version. Older versions stay available.</p><form class="sm-form" novalidate><input name="file" type="file" aria-label="File" accept=".pdf,.png,.jpg,.jpeg,.docx" required><div class="sm-dialog-foot"><button class="btn btn-ghost" type="button" data-close>Cancel</button><button class="btn btn-primary" type="submit">Upload</button></div></form>', function (b) {
      var f = b.querySelector("form");
      SM.submit(f, function () { var fd = new FormData(); if (f.file.files[0]) fd.append("file", f.file.files[0]); return SM.api("POST", "documents/" + d.id + "/versions", fd); }, function (r) { SM.closeDialog(); SM.toast("New version uploaded.", "success"); apply(r); });
    });
    if (e.target.closest("[data-del]")) SM.confirm({ title: "Delete this document?", text: "\"" + d.title + "\" and all its versions will be deleted for good." + (d.used_in ? " It is attached to " + d.used_in + " application(s), which will show it as missing again." : ""), ok: "Delete", danger: true }).then(function (y) {
      if (y) SM.del("documents/" + d.id + "?confirm=yes").then(function () { SM.toast("Document deleted.", "success"); load(); }).catch(SM.fail);
    });
  });
  load();
})();
