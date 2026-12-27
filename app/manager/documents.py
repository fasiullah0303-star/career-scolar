"""The Documents Vault: private files per user.

Where files live: MANAGER_STORAGE_DIR (default: a folder next to the database file, so it is on the same persistent volume),
as <user id>/<random key>. The key is random and has no extension; the user's own file name is kept only as metadata. Nothing is
served from /static; a file is only ever returned by an authenticated route that checks the owner (api.py).

What is accepted: PDF, PNG, JPEG and DOCX, up to MAX_FILE bytes each, MAX_FILES files and MAX_TOTAL bytes per user. The type is decided by
the file's own bytes (never by its name or the browser's claim). There is no virus scanner: files are only ever sent back as downloads
or as sandboxed previews, never executed or rendered into a page."""
import hashlib
import io
import os
import re
import secrets
import zipfile
from pathlib import Path

from flask import current_app

from .dbx import get_db, is_local
from ..utils import iso_utc
from . import config as K
from .validators import today

MAX_FILE = 5 * 1024 * 1024
MAX_FILES = 50
MAX_TOTAL = 100 * 1024 * 1024
MAX_PIXELS = 40_000_000
TYPES = {"pdf": "application/pdf", "png": "image/png", "jpg": "image/jpeg",
         "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
PREVIEWABLE = ("application/pdf", "image/png", "image/jpeg")
EXPIRING_SOON_DAYS = 30


class UploadError(Exception):
    pass


# ---------------------------------------------------------------- files on disk

def storage_root():
    root = current_app.config.get("MANAGER_STORAGE_DIR")
    if not root:
        root = os.environ.get("MANAGER_STORAGE_DIR") or str(Path(current_app.config["DATABASE"]).parent / "manager_files")
    return Path(root)


def _path(user_id, key):
    if not re.fullmatch(r"[0-9a-f]{32}", key or ""):
        raise ValueError("bad storage key")
    return storage_root() / str(int(user_id)) / key


def sniff(data):
    """The file type decided from its bytes: 'pdf', 'png', 'jpg', 'docx' or None."""
    if data[:5] == b"%PDF-":
        return "pdf"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:3] == b"\xff\xd8\xff":
        return "jpg"
    if data[:4] == b"PK\x03\x04":
        try:
            names = zipfile.ZipFile(io.BytesIO(data)).namelist()
        except zipfile.BadZipFile:
            return None
        return "docx" if "[Content_Types].xml" in names and "word/document.xml" in names else None
    return None


def validate_upload(storage):
    """(bytes, kind) or raises UploadError. `storage` is a werkzeug FileStorage."""
    if storage is None or not getattr(storage, "filename", ""):
        raise UploadError("Choose a file to upload.")
    data = storage.stream.read(MAX_FILE + 1)
    if not data:
        raise UploadError("That file is empty.")
    if len(data) > MAX_FILE:
        raise UploadError(f"That file is larger than {MAX_FILE // (1024 * 1024)} MB.")
    kind = sniff(data)
    if not kind:
        raise UploadError("Only PDF, PNG, JPEG and Word (.docx) files can be uploaded.")
    ext = os.path.splitext(storage.filename)[1].lower().lstrip(".")
    if ext not in {"pdf": {"pdf"}, "png": {"png"}, "jpg": {"jpg", "jpeg", "jfif"}, "docx": {"docx"}}[kind]:
        raise UploadError("The file name does not match what the file really is. Rename it correctly and try again.")
    if kind in ("png", "jpg"):
        try:
            from PIL import Image
            with Image.open(io.BytesIO(data)) as im:
                if im.width * im.height > MAX_PIXELS:
                    raise UploadError("That image is too large.")
                im.verify()
        except UploadError:
            raise
        except Exception:
            raise UploadError("That image could not be read. It may be damaged.")
    return data, kind


def file_problem(storage):
    """The plain-language problem with an uploaded file, or "" when it is acceptable. Leaves the stream ready to be read again."""
    try:
        validate_upload(storage)
    except UploadError as e:
        return str(e)
    finally:
        try:
            storage.stream.seek(0)
        except Exception:
            pass
    return ""


def safe_name(name, kind):
    """A display name made of safe characters only, ending with the true extension."""
    base = os.path.splitext(os.path.basename((name or "").replace("\\", "/")))[0]
    base = re.sub(r"[^\w .()-]", "", base, flags=re.U).strip(" .") or "document"
    return f"{base[:80]}.{kind}"


def _write(user_id, data):
    key = secrets.token_hex(16)
    if is_local():
        return key              # local mode: the file stays in the visitor's browser (IndexedDB); the server keeps nothing
    path = _path(user_id, key)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(path.parent, 0o700)
    except OSError:
        pass
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)
    return key


def _remove_file(user_id, key):
    if is_local():
        return
    try:
        _path(user_id, key).unlink()
    except (OSError, ValueError):
        pass


def usage(user_id):
    row = get_db().execute("SELECT COUNT(*) AS n, COALESCE(SUM(size_bytes), 0) AS b FROM mgr_document_versions WHERE user_id = ?", (user_id,)).fetchone()
    return {"files": row["n"], "bytes": row["b"], "max_files": MAX_FILES, "max_bytes": MAX_TOTAL}


def _check_quota(user_id, size):
    u = usage(user_id)
    if u["files"] >= MAX_FILES:
        raise UploadError(f"You can keep up to {MAX_FILES} files. Delete one you no longer need.")
    if u["bytes"] + size > MAX_TOTAL:
        raise UploadError(f"Your vault is full ({MAX_TOTAL // (1024 * 1024)} MB). Delete a file you no longer need.")


# ---------------------------------------------------------------- documents and versions

def _add_version(db, user_id, doc_id, data, kind, original_name):
    import hashlib
    _check_quota(user_id, len(data))
    key = _write(user_id, data)
    try:
        n = db.execute("SELECT COALESCE(MAX(version_no), 0) + 1 FROM mgr_document_versions WHERE document_id = ? AND user_id = ?", (doc_id, user_id)).fetchone()[0]
        vid = db.execute("INSERT INTO mgr_document_versions (document_id, user_id, version_no, storage_key, original_name, mime, size_bytes, sha256, uploaded_at) "
                         "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                         (doc_id, user_id, n, key, safe_name(original_name, kind), TYPES[kind], len(data), hashlib.sha256(data).hexdigest(), iso_utc())).lastrowid
        db.execute("UPDATE mgr_documents SET current_version_id = ?, updated_at = ? WHERE id = ? AND user_id = ?", (vid, iso_utc(), doc_id, user_id))
    except Exception:
        _remove_file(user_id, key)
        raise
    return vid, n, key


def duplicate_of(user_id, data):
    """The vault document that already holds exactly this file (same SHA-256), or None. One document can be reused for every opportunity, so a second copy is never needed."""
    row = get_db().execute("SELECT d.id, d.title FROM mgr_document_versions v JOIN mgr_documents d ON d.id = v.document_id AND d.user_id = v.user_id "
                           "WHERE v.user_id = ? AND v.sha256 = ? LIMIT 1", (user_id, hashlib.sha256(data).hexdigest())).fetchone()
    return row


def create(user_id, meta, storage):
    """Create a vault document with its first file. Returns the new document id."""
    data, kind = validate_upload(storage)
    same = duplicate_of(user_id, data)
    if same:
        raise UploadError(f"You already uploaded this exact file as \"{same['title']}\" (Documents). Reuse that document for every opportunity instead of uploading it again.")
    db = get_db()
    now = iso_utc()
    doc_id = db.execute("INSERT INTO mgr_documents (user_id, category, title, description, expiry_date, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (user_id, meta["category"], meta["title"], meta.get("description", ""), meta.get("expiry_date"), now, now)).lastrowid
    try:
        _vid, _n, key = _add_version(db, user_id, doc_id, data, kind, storage.filename)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return doc_id


def add_version(user_id, doc_id, storage):
    """Upload a new version of an existing document. Rows that use the document are flagged for review."""
    if not get(user_id, doc_id):
        return None
    data, kind = validate_upload(storage)
    same = duplicate_of(user_id, data)
    if same and same["id"] == doc_id:
        raise UploadError("This exact file is already the latest version of this document.")
    db = get_db()
    try:
        vid, n, _key = _add_version(db, user_id, doc_id, data, kind, storage.filename)
        db.execute("UPDATE mgr_required_documents SET review_state = 'needs_review', updated_at = ? WHERE document_id = ? AND user_id = ?", (iso_utc(), doc_id, user_id))
        db.commit()
    except Exception:
        db.rollback()
        raise
    return n


def get(user_id, doc_id):
    if not isinstance(doc_id, int):
        return None
    return get_db().execute("SELECT * FROM mgr_documents WHERE id = ? AND user_id = ?", (doc_id, user_id)).fetchone()


def update(user_id, doc_id, fields):
    if not get(user_id, doc_id):
        return False
    cols = [k for k in ("title", "category", "description", "expiry_date") if k in fields]
    if cols:
        db = get_db()
        db.execute(f"UPDATE mgr_documents SET {', '.join(c + ' = ?' for c in cols)}, updated_at = ? WHERE id = ? AND user_id = ?",
                   [fields[c] for c in cols] + [iso_utc(), doc_id, user_id])
        if "expiry_date" in cols:
            db.execute("UPDATE mgr_required_documents SET review_state = 'needs_review', updated_at = ? WHERE document_id = ? AND user_id = ? AND review_state = 'ok'",
                       (iso_utc(), doc_id, user_id))
        db.commit()
    return True


def delete(user_id, doc_id):
    """Remove the document, every version and every file. Requirements that used it become unattached again."""
    if not get(user_id, doc_id):
        return False
    db = get_db()
    keys = [r["storage_key"] for r in db.execute("SELECT storage_key FROM mgr_document_versions WHERE document_id = ? AND user_id = ?", (doc_id, user_id))]
    db.execute("UPDATE mgr_required_documents SET document_id = NULL, review_state = 'pending', updated_at = ? WHERE document_id = ? AND user_id = ?", (iso_utc(), doc_id, user_id))
    db.execute("DELETE FROM mgr_documents WHERE id = ? AND user_id = ?", (doc_id, user_id))
    db.commit()
    for k in keys:
        _remove_file(user_id, k)
    return True


def version(user_id, doc_id, version_id=None):
    """A version row of a document the user owns (the current one by default), or None."""
    db = get_db()
    if version_id is None:
        return db.execute("SELECT v.* FROM mgr_document_versions v JOIN mgr_documents d ON d.current_version_id = v.id AND d.user_id = v.user_id "
                          "WHERE d.id = ? AND d.user_id = ?", (doc_id, user_id)).fetchone()
    return db.execute("SELECT * FROM mgr_document_versions WHERE id = ? AND document_id = ? AND user_id = ?", (version_id, doc_id, user_id)).fetchone()


def file_path(user_id, ver):
    p = _path(user_id, ver["storage_key"])
    return p if p.is_file() else None


def purge_user_files(user_id):
    """Delete every file of a user (account deletion). The rows go with the user through ON DELETE CASCADE."""
    import shutil
    shutil.rmtree(storage_root() / str(int(user_id)), ignore_errors=True)


def sweep_orphans(dry_run=True):
    """Files on disk that no row refers to (left by a crash between writing a file and saving its row). Returns the paths."""
    root = storage_root()
    if not root.is_dir():
        return []
    known = {r[0] for r in get_db().execute("SELECT storage_key FROM mgr_document_versions")}
    found = []
    for user_dir in root.iterdir():
        if user_dir.is_dir():
            for f in user_dir.iterdir():
                if f.is_file() and f.name not in known:
                    found.append(f)
                    if not dry_run:
                        f.unlink()
    return found


# ---------------------------------------------------------------- state of a document and of a required document

def doc_flags(doc, day=None):
    """expired / expiring soon, from the expiry date."""
    day = day or today()
    exp = doc["expiry_date"]
    if not exp:
        return {"expired": False, "expiring_soon": False}
    from datetime import date, timedelta
    d = date.fromisoformat(day)
    return {"expired": exp < day, "expiring_soon": day <= exp <= (d + timedelta(days=EXPIRING_SOON_DAYS)).isoformat()}


def list_documents(user_id, category=None):
    db = get_db()
    sql = ("SELECT d.*, v.version_no, v.mime, v.size_bytes, v.original_name, v.uploaded_at, "
           "(SELECT COUNT(*) FROM mgr_document_versions x WHERE x.document_id = d.id) AS versions, "
           "(SELECT COUNT(*) FROM mgr_required_documents r WHERE r.document_id = d.id) AS used_in "
           "FROM mgr_documents d LEFT JOIN mgr_document_versions v ON v.id = d.current_version_id WHERE d.user_id = ?")
    args = [user_id]
    if category in K.DOC_CATEGORY_KEYS:
        sql += " AND d.category = ?"
        args.append(category)
    out = []
    for r in db.execute(sql + " ORDER BY d.updated_at DESC, d.id DESC", args):
        out.append(public(r))
    return out


def public(r):
    """A document row as the API returns it. No storage key and no path."""
    flags = doc_flags(r)
    return {"id": r["id"], "category": r["category"], "category_label": K.DOC_LABEL[r["category"]], "title": r["title"], "description": r["description"],
            "expiry_date": r["expiry_date"], **flags, "created_at": r["created_at"], "updated_at": r["updated_at"], "version_no": r["version_no"],
            "mime": r["mime"], "size_bytes": r["size_bytes"], "file_name": r["original_name"], "uploaded_at": r["uploaded_at"],
            "versions": r["versions"], "used_in": r["used_in"], "previewable": r["mime"] in PREVIEWABLE}


def versions_of(user_id, doc_id):
    rows = get_db().execute("SELECT id, version_no, original_name, mime, size_bytes, uploaded_at FROM mgr_document_versions WHERE document_id = ? AND user_id = ? "
                            "ORDER BY version_no DESC", (doc_id, user_id)).fetchall()
    return [dict(r) for r in rows]


def required_status(row, doc, has_vault_match):
    """The state of one required document: missing | available | uploaded | needs_review | expired.
    missing: no vault document of that category. available: such a document is in the vault but not attached. uploaded: attached and fine."""
    if not row["document_id"] or doc is None:
        if row["review_state"] == "ok":
            return "have"                      # the student ticked "I have it" without attaching a file
        return "available" if has_vault_match else "missing"
    if doc_flags(doc)["expired"]:
        return "expired"
    if row["review_state"] == "needs_review":
        return "needs_review"
    return "uploaded"


# Wording never claims a document satisfies the requirement: only that a file is attached (the student decides whether it is the right one).
STATUS_LABEL = {"missing": "Missing", "available": "In your vault, not attached", "uploaded": "Attached by you", "have": "You ticked: I have it", "needs_review": "Check this document", "expired": "Expired"}


def backup_files(dest_dir, stamp):
    """Archive every uploaded Manager file next to the database backup (same time stamp). Returns the archive path, or None when there are no files.
    Files are immutable (new versions get new keys), so a plain archive is consistent; the database backup says which keys are live."""
    import tarfile
    root = Path(storage_root())
    if not root.is_dir() or not any(p.is_file() for p in root.rglob("*")):
        return None
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, f"manager_files-{stamp}.tar.gz")
    tmp = dest + ".part"
    with tarfile.open(tmp, "w:gz") as tar:
        tar.add(str(root), arcname="manager_files")
    os.replace(tmp, dest)
    os.chmod(dest, 0o600)
    return dest
