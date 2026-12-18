"""Scholar Manager local mode: a login-free workspace that lives in the visitor's own browser.

How it works (for testing now, and a clean seam for accounts and cloud sync later)
  * The browser keeps the workspace in IndexedDB: the rows of the mgr_* tables as JSON, and each uploaded file as a Blob.
  * Every action is ONE stateless call to POST /scholar-manager/api/local with {method, path, body, ws} (ws = the workspace rows).
  * The server loads those rows into a throw-away in-memory SQLite copy of the Manager schema, runs the existing Manager code on it
    (eligibility, readiness, checklist, validation, quotas: nothing is re-implemented), dumps the tables that changed, returns them and
    drops the copy. Nothing is written to the site database or to disk; document bytes are validated in memory and never stored.
  * Cloud sync or accounts can later replace the browser store (static/js/manager/local-store.js) with a server store behind the same calls.
Never log the request body or the workspace: it is personal data."""
import io
import json
import re
import sqlite3
from pathlib import Path

from flask import current_app, g, jsonify, request
from werkzeug.exceptions import HTTPException

from ..db import MIGRATIONS_DIR

LOCAL_UID = 1
LOCAL_MAX_BODY = 12 * 1024 * 1024
MAX_ROWS = 20000
# Calls that must never run in local mode: they need accounts, a file on the server, or are the transport itself.
DENIED = {"manager_api.local_call", "manager_api.account_export", "manager_api.account_delete", "manager_api.documents_file"}
_SCHEMA = None


def _schema():
    global _SCHEMA
    if _SCHEMA is None:
        sql = "\n".join((Path(MIGRATIONS_DIR) / name).read_text(encoding="utf-8") for name in ("019_scholar_manager.sql", "020_manager_ux.sql"))
        _SCHEMA = "CREATE TABLE opportunities (id INTEGER PRIMARY KEY);\n" + sql      # stub parent for source_opportunity_id
    return _SCHEMA


def _tables(db):
    return [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name LIKE 'mgr\\_%' ESCAPE '\\' ORDER BY name")]


def allow_source(db, listing_id):
    """An imported opportunity points at a public listing id. The throw-away copy has no listings table, only a stub that must know the id."""
    if is_local_db(db):
        db.execute("INSERT OR IGNORE INTO opportunities (id) VALUES (?)", (int(listing_id),))


def is_local_db(db):
    return g.get("mgr_local_db") is db


def _open(ws):
    """An in-memory Manager database filled from the browser's rows. Raises ValueError when the data cannot be read."""
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = OFF")           # rows come from one consistent dump, so load order and circular references (tasks <-> required docs) do not matter
    db.executescript(_schema())
    db.execute("INSERT INTO users (id, email, password_hash, display_name, created_at) VALUES (?, 'local@this-device', '!', '', '1970-01-01T00:00:00Z')", (LOCAL_UID,))
    if not isinstance(ws, dict):
        raise ValueError("workspace")
    names = _tables(db)
    cols = {t: [r[1] for r in db.execute(f"PRAGMA table_info({t})")] for t in names}
    total = 0
    # parents first only for readability
    order = ["mgr_profiles", "mgr_preferences", "mgr_opportunities", "mgr_documents", "mgr_document_versions", "mgr_requirements", "mgr_assessments",
             "mgr_required_documents", "mgr_tasks", "mgr_reminders", "mgr_activity"]
    order += [t for t in names if t not in order]
    for t in order:
        rows = ws.get(t) or []
        if not isinstance(rows, list):
            raise ValueError(t)
        total += len(rows)
        if total > MAX_ROWS:
            raise ValueError("too many rows")
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(t)
            use = [c for c in row if c in cols[t]]
            vals = []
            for c in use:
                v = row[c]
                if isinstance(v, bool):
                    v = int(v)
                if v is not None and not isinstance(v, (int, float, str)):
                    raise ValueError(t)
                vals.append(v)
            if "user_id" in cols[t]:
                if "user_id" in use:
                    vals[use.index("user_id")] = LOCAL_UID
                else:
                    use.append("user_id"); vals.append(LOCAL_UID)
            db.execute(f"INSERT INTO {t} ({', '.join(use)}) VALUES ({', '.join('?' * len(use))})", vals)
    for (sid,) in db.execute("SELECT DISTINCT source_opportunity_id FROM mgr_opportunities WHERE source_opportunity_id IS NOT NULL").fetchall():
        db.execute("INSERT OR IGNORE INTO opportunities (id) VALUES (?)", (sid,))
    db.commit()
    db.execute("PRAGMA foreign_keys = ON")            # on again for the call itself, so deletes cascade exactly as on the site database
    return db


def _dump(db):
    out = {}
    for t in _tables(db):
        out[t] = [dict(r) for r in db.execute(f"SELECT * FROM {t} ORDER BY " + {"mgr_profiles": "user_id", "mgr_preferences": "user_id", "mgr_opportunity_details": "opportunity_id"}.get(t, "id"))]
    return out


def _fingerprint(snapshot):
    return {t: json.dumps(rows, sort_keys=True, default=str) for t, rows in snapshot.items()}


def _fail(status, message):
    return jsonify(status=status, data={"error": message, "fields": {}}, changed={}), 200


def handle():
    """Run one Manager call against the workspace the browser sent. The HTTP status of the call travels inside the JSON (`status`)."""
    file = None
    if request.mimetype == "multipart/form-data":
        try:
            env = json.loads(request.form.get("envelope") or "{}")
        except ValueError:
            return _fail(400, "That request could not be read.")
        file = request.files.get("file")
    else:
        env = request.get_json(silent=True)
    if not isinstance(env, dict):
        return _fail(400, "That request could not be read.")
    method, path, body = str(env.get("method") or "").upper(), str(env.get("path") or ""), env.get("body")
    if method not in ("GET", "POST", "PUT", "PATCH", "DELETE") or path.startswith("/") or ".." in path or "\\" in path or len(path) > 300:
        return _fail(400, "That request could not be read.")
    route, _, query = path.partition("?")
    try:
        endpoint, args = current_app.url_map.bind("local").match("/scholar-manager/api/" + route, method=method)
    except HTTPException:
        return _fail(404, "Not found.")
    if not endpoint.startswith("manager_api.") or endpoint in DENIED:
        return _fail(404, "Not found.")
    try:
        db = _open(env.get("ws") or {})
    except (ValueError, sqlite3.Error):
        return _fail(400, "Your saved workspace could not be read. Export or reset it in Settings.")
    before = _fingerprint(_dump(db))
    g.mgr_local_db = db
    kwargs = {"query_string": query}
    if file is not None:
        fields = {k: ("" if v is None else str(v)) for k, v in (body or {}).items()} if isinstance(body, dict) else {}
        kwargs.update(data={**fields, "file": (io.BytesIO(file.stream.read()), file.filename or "")}, content_type="multipart/form-data")
    elif body is not None:
        kwargs["json"] = body
    try:
        with current_app.test_request_context("/scholar-manager/api/" + route, method=method, **kwargs):
            if file is not None:
                request.max_content_length = LOCAL_MAX_BODY       # the file's own size limit (5 MB) is enforced by documents.validate_upload, with a friendly message
            try:
                rv = current_app.make_response(current_app.view_functions[endpoint](**args))
            except HTTPException as e:
                return _fail(e.code or 500, e.description or "Something went wrong.")
            status = rv.status_code
            data = rv.get_json(silent=True) or {}
        after = _dump(db)
    except Exception:
        current_app.logger.exception("local manager call failed (%s %s)", method, route)      # path only: the workspace is personal data and is never logged
        db.close()
        g.pop("mgr_local_db", None)
        return _fail(500, "Something went wrong. Please try again.")
    fp = _fingerprint(after)
    changed = {t: after[t] for t in after if fp[t] != before.get(t)}
    db.close()
    g.pop("mgr_local_db", None)
    resp = jsonify(status=status, data=data, changed=changed)
    resp.headers["Cache-Control"] = "private, no-store"
    return resp
