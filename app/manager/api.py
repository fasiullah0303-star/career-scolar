"""JSON API of Scholar Manager: /scholar-manager/api/...

Every route needs a logged-in student (before_request), and every data access goes through service/documents functions that put the owner's user id in
the query. A record that belongs to someone else is answered exactly like one that does not exist (404). All unsafe methods are CSRF-checked by the
app-wide before_request (X-CSRF-Token header)."""
import json

from flask import Blueprint, Response, current_app, jsonify, request, send_file, session
from werkzeug.security import check_password_hash

from ..db import get_db as real_db
from .dbx import get_db, is_local
from .local import LOCAL_MAX_BODY, handle as local_handle
from ..utils import iso_utc
from . import assistant as AS
from . import config as K
from . import documents as D
from . import eligibility as E
from . import extractor as X
from . import importer as IM
from . import insights as I
from . import service as S
from . import workspace as W
from .auth import current_user, uid
from .limits import limited
from .validators import clean_document_meta, clean_opportunity, clean_reminder, clean_task, is_int, text

bp = Blueprint("manager_api", __name__, url_prefix="/scholar-manager/api")

UPLOAD_ENDPOINTS = ("manager_api.documents_create", "manager_api.documents_version")


@bp.before_request
def _guard():
    if request.endpoint == "manager_api.local_call":
        request.max_content_length = LOCAL_MAX_BODY       # the browser's workspace snapshot (and at most one file) travels in this one request
    elif is_local():
        return jsonify(error="Not found.", code="not_found"), 404   # local mode: the only way in is local_call; direct routes would touch the site database
    if not current_user():
        return jsonify(error="Please log in to continue.", code="login_required"), 401
    if request.endpoint in UPLOAD_ENDPOINTS:
        request.max_content_length = D.MAX_FILE + 256 * 1024   # the app-wide limit (512 KB) is for forms; uploads are validated again in documents.py


@bp.after_request
def _no_store(resp):
    resp.headers["Cache-Control"] = "private, no-store"
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    return resp


def body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def bad(message, fields=None, status=400):
    return jsonify(error=message, fields=fields or {}), status


def missing():
    return jsonify(error="Not found.", code="not_found"), 404


def _opp(oid):
    return S.opp_row(uid(), oid)


@bp.post("/local")
def local_call():
    """Local mode transport: one stateless call (see local.py). Not available when accounts are on."""
    if not is_local():
        return missing()
    return local_handle()


# ---------------------------------------------------------------- overview

@bp.get("/overview")
def overview():
    return jsonify(I.overview(uid()))


# ---------------------------------------------------------------- opportunities

@bp.get("/opportunities")
def opportunities_list():
    a = request.args
    sort = a.get("sort") if a.get("sort") in S.SORTS else "deadline"
    rows = S.list_opp_rows(uid(), a.get("q", ""), a.get("status", ""), a.get("category", ""), sort)
    return jsonify(opportunities=W.all_cards(uid(), rows), total=S.count_opportunities(uid()), statuses=K.STATUSES, categories=K.CATEGORIES)


@bp.post("/opportunities")
def opportunities_create():
    b = body()
    fields, errors = clean_opportunity(b)
    if errors:
        return bad("Please fix the highlighted fields.", errors)
    oid = S.create_opportunity(uid(), fields)
    if oid is None:
        return bad(f"You can keep up to {S.MAX_OPPORTUNITIES} opportunities. Delete one you no longer need.")
    cats = b.get("required_documents")
    if isinstance(cats, list):
        for c in dict.fromkeys(cats[:len(K.DOC_CATEGORY_KEYS)]):
            if c in K.DOC_CATEGORY_KEYS:
                S.add_required_doc(uid(), oid, c, K.DOC_LABEL[c])
    return jsonify(id=oid, opportunity=W.opp_public(_opp(oid))), 201


@bp.get("/opportunities/<int:oid>")
def opportunities_get(oid):
    row = _opp(oid)
    return jsonify(W.build(uid(), row)) if row else missing()


@bp.patch("/opportunities/<int:oid>")
def opportunities_update(oid):
    if not _opp(oid):
        return missing()
    fields, errors = clean_opportunity(body(), partial=True)
    if errors:
        return bad("Please fix the highlighted fields.", errors)
    S.update_opportunity(uid(), oid, fields)
    return jsonify(W.build(uid(), _opp(oid)))


@bp.delete("/opportunities/<int:oid>")
def opportunities_delete(oid):
    if request.args.get("confirm") != "yes":
        return bad("Deleting needs confirmation.")
    return jsonify(ok=True) if S.delete_opportunity(uid(), oid) else missing()


@bp.post("/opportunities/<int:oid>/status")
def opportunities_status(oid):
    if not _opp(oid):
        return missing()
    status = body().get("status")
    if status not in K.STATUS_KEYS:
        return bad("Choose a valid status.", {"status": "Choose a valid status."})
    if not S.set_status(uid(), oid, status):
        return missing()
    return jsonify(W.build(uid(), _opp(oid)))


@bp.get("/listings/search")
def listings_search():
    """Optional import: search the public listings by title. Published listings only; the result is public information."""
    q = text(request.args.get("q"), 80)
    if len(q) < 2:
        return jsonify(results=[])
    if limited("mgr_listing_search", uid(), 60, 10):
        return bad("Too many searches. Please wait a moment.", status=429)
    like = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    rows = real_db().execute("SELECT id, kind, title, organization, country_code, deadline_date FROM opportunities WHERE status = 'published' "
                            "AND (title LIKE ? ESCAPE '\\' OR organization LIKE ? ESCAPE '\\') ORDER BY (deadline_date IS NULL), deadline_date LIMIT 10", (like, like)).fetchall()
    from .. import countries as C
    return jsonify(results=[{"id": r["id"], "kind": r["kind"], "title": r["title"], "organization": r["organization"], "country": C.name(r["country_code"]) or "",
                             "deadline_date": r["deadline_date"]} for r in rows])


@bp.post("/opportunities/import")
def opportunities_import():
    lid = body().get("listing_id")
    oid, created, error = IM.import_listing(uid(), lid)
    if error:
        return bad(error)
    opp = W.opp_public(_opp(oid))
    return jsonify(id=oid, created=created, opportunity=opp, missing=IM.missing_fields(opp)), (201 if created else 200)


# ---------------------------------------------------------------- requirements and eligibility

def _requirement_input(b, kind):
    value, err = E.clean_value(kind, b.get("value"))
    if err:
        return None, None, {"value": err}
    label = text(b.get("label"), 300) or E.default_label(kind, value)
    if not label:
        return None, None, {"label": "Describe the requirement."}
    return value, label, {}


@bp.post("/opportunities/<int:oid>/requirements")
def requirements_add(oid):
    if not _opp(oid):
        return missing()
    b = body()
    kind = b.get("kind")
    if kind not in K.REQUIREMENT_KEYS:
        return bad("Choose a requirement type.", {"kind": "Choose a requirement type."})
    value, label, errors = _requirement_input(b, kind)
    if errors:
        return bad("Please fix the highlighted fields.", errors)
    rid = S.add_requirement(uid(), oid, kind, label, value, "user", b.get("self_confirmed") is True)
    if rid == -1:
        return bad(f"You can add up to {S.MAX_REQUIREMENTS} requirements to one opportunity.")
    return jsonify(id=rid, **{"detail": W.build(uid(), _opp(oid))}), 201


@bp.patch("/requirements/<int:rid>")
def requirements_update(rid):
    row = S.requirement_row(uid(), rid)
    if not row:
        return missing()
    b, fields = body(), {}
    if "value" in b or "label" in b:
        value, label, errors = _requirement_input({"value": b.get("value", json.loads(row["value_json"] or "{}")), "label": b.get("label", row["label"])}, row["kind"])
        if errors:
            return bad("Please fix the highlighted fields.", errors)
        fields.update(label=label, value_json=json.dumps(value))
    if "self_confirmed" in b:
        if not isinstance(b["self_confirmed"], bool):
            return bad("Choose yes or no.")
        fields["self_confirmed"] = int(b["self_confirmed"])
    S.update_requirement(uid(), rid, fields)
    return jsonify(W.build(uid(), _opp(row["opportunity_id"])))


@bp.delete("/requirements/<int:rid>")
def requirements_delete(rid):
    row = S.requirement_row(uid(), rid)
    if not row or not S.delete_requirement(uid(), rid):
        return missing()
    return jsonify(W.build(uid(), _opp(row["opportunity_id"])))


@bp.post("/opportunities/<int:oid>/requirements-complete")
def requirements_complete(oid):
    if not _opp(oid):
        return missing()
    value = body().get("complete")
    if not isinstance(value, bool):
        return bad("Choose yes or no.")
    if not S.set_requirements_complete(uid(), oid, value):
        return missing()
    return jsonify(W.build(uid(), _opp(oid)))


@bp.post("/opportunities/<int:oid>/extract")
def requirements_extract(oid):
    """Reads pasted official text and returns CANDIDATE requirements. Nothing is saved: the student reviews and confirms (extract/confirm)."""
    if not _opp(oid):
        return missing()
    t = X.clean_text(body().get("text"))
    if len(t) < 30:
        return bad("Paste the official requirements text first (at least a couple of sentences).", {"text": "Paste the official requirements text."})
    if limited("mgr_extract", uid(), 20, 60):
        return bad("You have used the extractor many times in the last hour. Please try again later, or add the requirements by hand.", status=429)
    use_ai = body().get("ai") is not False
    return jsonify(**X.extract(t, use_ai), text=t)


@bp.post("/opportunities/<int:oid>/extract/confirm")
def requirements_extract_confirm(oid):
    """Saves ONLY what the student confirmed (after editing). The pasted text is kept as the reference. Nothing is marked as met."""
    row = _opp(oid)
    if not row:
        return missing()
    b = body()
    have = {(r["kind"], r["label"] if r["kind"] == "other" else json.dumps(r["value"], sort_keys=True)) for r in S.list_requirements(uid(), oid)}
    saved, skipped, errors = 0, 0, []
    for item in (b.get("requirements") if isinstance(b.get("requirements"), list) else [])[:X.MAX_ITEMS]:
        if not isinstance(item, dict) or item.get("kind") not in K.REQUIREMENT_KEYS:
            continue
        kind = item["kind"]
        value, err = E.clean_value(kind, item.get("value"))
        if err:
            errors.append(err)
            continue
        label = text(item.get("label"), 300) or E.default_label(kind, value)
        key = (kind, json.dumps(value, sort_keys=True)) if kind != "other" else (kind, label)
        if key in have or not label:
            skipped += 1
            continue
        if S.add_requirement(uid(), oid, kind, label, value, "user") == -1:
            errors.append(f"You can add up to {S.MAX_REQUIREMENTS} requirements to one opportunity.")
            break
        have.add(key)
        saved += 1
    existing = {d["category"] for d in S.list_required_docs(uid(), oid)}
    docs = 0
    for cat in (b.get("documents") if isinstance(b.get("documents"), list) else [])[:len(K.DOC_CATEGORY_KEYS)]:
        if cat in K.DOC_CATEGORY_KEYS and cat not in existing:
            if S.add_required_doc(uid(), oid, cat, K.DOC_LABEL[cat]) not in (None, -1):
                existing.add(cat)
                docs += 1
    source = X.clean_text(b.get("text"))
    if source:
        S.update_opportunity(uid(), oid, {"requirements_text": source})
    return jsonify(saved=saved, skipped=skipped, documents_added=docs, errors=errors, **{"detail": W.build(uid(), _opp(oid))})


@bp.post("/opportunities/<int:oid>/assess")
def assess(oid):
    if not _opp(oid):
        return missing()
    S.run_assessment(uid(), oid)
    return jsonify(W.build(uid(), _opp(oid)))


@bp.get("/eligibility")
def eligibility_all():
    rows = S.list_opp_rows(uid(), sort="deadline")
    profile, vault = S.get_profile(uid()), S.vault_by_category(uid())
    out = [W.build(uid(), r, profile, vault) for r in rows]
    return jsonify(items=out, profile_gaps=S.profile_gaps(profile), method=E.METHOD_VERSION, disclaimer=K.DISCLAIMER)


@bp.get("/profile")
def profile_get():
    p = S.get_profile(uid())
    return jsonify(profile=p, gaps=S.profile_gaps(p))


@bp.put("/profile")
def profile_put():
    p, errors = S.save_profile(uid(), body().get("profile"))
    return jsonify(profile=p, gaps=S.profile_gaps(p), warnings=errors)


@bp.post("/profile/import")
def profile_import():
    """One-time import of the profile the Smart Scholarship Matcher keeps in this browser (the browser sends it; it is validated like any profile)."""
    p, errors = S.save_profile(uid(), body().get("profile"))
    return jsonify(profile=p, gaps=S.profile_gaps(p), warnings=errors)


# ---------------------------------------------------------------- documents

def _doc_or_404(doc_id):
    return D.get(uid(), doc_id)


@bp.get("/documents")
def documents_list():
    cat = request.args.get("category", "")
    return jsonify(documents=D.list_documents(uid(), cat), usage=D.usage(uid()), categories=K.DOC_CATEGORIES)


def _form_meta(partial=False):
    return clean_document_meta({k: request.form.get(k) for k in ("title", "category", "description", "expiry_date") if k in request.form}, partial)


@bp.post("/documents")
def documents_create():
    if limited("mgr_upload", uid(), 30, 60):
        return bad("You have uploaded many files in the last hour. Please try again later.", status=429)
    meta, errors = _form_meta()
    problem = D.file_problem(request.files.get("file"))
    if problem:
        errors = {**(errors or {}), "file": problem}          # every wrong field is reported at once, not one per attempt
    if errors:
        return bad("Please fix the highlighted fields.", errors)
    try:
        doc_id = D.create(uid(), meta, request.files.get("file"))
    except D.UploadError as e:
        return bad(str(e), {"file": str(e)})
    S.log(uid(), None, "document_uploaded", f"Uploaded \"{meta['title']}\"")
    return jsonify(id=doc_id, documents=D.list_documents(uid()), usage=D.usage(uid())), 201


@bp.post("/documents/<int:doc_id>/versions")
def documents_version(doc_id):
    if not _doc_or_404(doc_id):
        return missing()
    if limited("mgr_upload", uid(), 30, 60):
        return bad("You have uploaded many files in the last hour. Please try again later.", status=429)
    try:
        n = D.add_version(uid(), doc_id, request.files.get("file"))
    except D.UploadError as e:
        return bad(str(e), {"file": str(e)})
    S.log(uid(), None, "document_uploaded", f"Uploaded version {n} of \"{_doc_or_404(doc_id)['title']}\"")
    return jsonify(documents=D.list_documents(uid()), versions=D.versions_of(uid(), doc_id), usage=D.usage(uid())), 201


@bp.get("/documents/<int:doc_id>/versions")
def documents_versions(doc_id):
    return jsonify(versions=D.versions_of(uid(), doc_id)) if _doc_or_404(doc_id) else missing()


@bp.patch("/documents/<int:doc_id>")
def documents_update(doc_id):
    if not _doc_or_404(doc_id):
        return missing()
    meta, errors = clean_document_meta(body(), partial=True)
    if errors:
        return bad("Please fix the highlighted fields.", errors)
    D.update(uid(), doc_id, meta)
    return jsonify(documents=D.list_documents(uid()))


@bp.delete("/documents/<int:doc_id>")
def documents_delete(doc_id):
    if request.args.get("confirm") != "yes":
        return bad("Deleting needs confirmation.")
    return jsonify(ok=True, usage=D.usage(uid())) if D.delete(uid(), doc_id) else missing()


@bp.get("/documents/<int:doc_id>/file")
def documents_file(doc_id):
    """The only way to read a file: owner check, then the file with download-safe headers. Previews (PDF and images) only when asked for."""
    ver = D.version(uid(), doc_id, request.args.get("version", type=int))
    path = D.file_path(uid(), ver) if ver else None
    if not path:
        return missing()
    inline = request.args.get("inline") == "1" and ver["mime"] in D.PREVIEWABLE
    resp = send_file(path, mimetype=ver["mime"], as_attachment=not inline, download_name=ver["original_name"], conditional=False, max_age=0)
    resp.headers["Content-Security-Policy"] = "default-src 'none'; img-src data:; style-src 'unsafe-inline'"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    return resp


# ---------------------------------------------------------------- required documents of an opportunity

@bp.post("/opportunities/<int:oid>/required-documents")
def reqdocs_add(oid):
    if not _opp(oid):
        return missing()
    b = body()
    cat = b.get("category")
    if cat not in K.DOC_CATEGORY_KEYS:
        return bad("Choose a document category.", {"category": "Choose a document category."})
    rid = S.add_required_doc(uid(), oid, cat, text(b.get("label"), 120), b.get("required") is not False)
    if rid is None:
        return missing()
    if rid == -1:
        return bad(f"You can list up to {S.MAX_REQ_DOCS} required documents per opportunity.")
    return jsonify(W.build(uid(), _opp(oid))), 201


@bp.patch("/required-documents/<int:rid>")
def reqdocs_update(rid):
    row = S.req_doc_row(uid(), rid)
    if not row:
        return missing()
    b = body()
    if "document_id" in b:
        d = b["document_id"]
        if d is not None and not is_int(d):
            return bad("Choose a document.")
        if not S.attach_document(uid(), rid, d):
            return missing()   # a document id that is not the caller's own looks exactly like one that does not exist
    if "review_state" in b and not S.set_review_state(uid(), rid, b["review_state"]):
        return bad("Choose a valid review state.")
    if "required" in b and isinstance(b["required"], bool):
        db = get_db()
        db.execute("UPDATE mgr_required_documents SET required = ?, updated_at = ? WHERE id = ? AND user_id = ?", (int(b["required"]), iso_utc(), rid, uid()))
        db.commit()
    return jsonify(W.build(uid(), _opp(row["opportunity_id"])))


@bp.delete("/required-documents/<int:rid>")
def reqdocs_delete(rid):
    row = S.req_doc_row(uid(), rid)
    if not row or not S.delete_required_doc(uid(), rid):
        return missing()
    return jsonify(W.build(uid(), _opp(row["opportunity_id"])))


# ---------------------------------------------------------------- checklist

@bp.get("/tasks")
def tasks_list():
    rows = S.list_opp_rows(uid(), sort="deadline")
    profile, vault = S.get_profile(uid()), S.vault_by_category(uid())
    for r in rows:                                   # bring every generated checklist up to date before listing
        W.build(uid(), r, profile, vault)
    oid = request.args.get("opportunity_id", type=int)
    return jsonify(tasks=S.list_tasks(uid(), oid, request.args.get("status")), opportunities=[{"id": r["id"], "title": r["title"]} for r in rows])


@bp.post("/opportunities/<int:oid>/tasks")
def tasks_add(oid):
    if not _opp(oid):
        return missing()
    fields, errors = clean_task(body())
    if errors:
        return bad("Please fix the highlighted fields.", errors)
    tid = S.add_task(uid(), oid, fields)
    if tid is None:
        return missing()
    if tid == -1:
        return bad(f"You can have up to {S.MAX_TASKS} tasks per opportunity.")
    return jsonify(W.build(uid(), _opp(oid))), 201


@bp.patch("/tasks/<int:tid>")
def tasks_update(tid):
    row = S.task_row(uid(), tid)
    if not row:
        return missing()
    fields, errors = clean_task(body(), partial=True)
    if errors:
        return bad("Please fix the highlighted fields.", errors)
    S.update_task(uid(), tid, fields)
    return jsonify(W.build(uid(), _opp(row["opportunity_id"])))


@bp.post("/tasks/<int:tid>/done")
def tasks_done(tid):
    row = S.task_row(uid(), tid)
    if not row:
        return missing()
    done = body().get("done")
    if not isinstance(done, bool):
        return bad("Choose done or open.")
    ok, msg = S.set_task_done(uid(), tid, done)
    if not ok:
        return bad(msg)
    return jsonify(W.build(uid(), _opp(row["opportunity_id"])))


@bp.delete("/tasks/<int:tid>")
def tasks_delete(tid):
    row = S.task_row(uid(), tid)
    if not row:
        return missing()
    if not S.delete_task(uid(), tid):
        return bad("Generated tasks follow your requirements and documents, so they cannot be deleted. Delete the requirement or document row instead.")
    return jsonify(W.build(uid(), _opp(row["opportunity_id"])))


# ---------------------------------------------------------------- reminders and preferences

@bp.get("/reminders")
def reminders_list():
    status = request.args.get("status")
    prefs = S.get_prefs(uid())
    cards = W.all_cards(uid(), S.list_opp_rows(uid(), sort="deadline"))
    from . import mail
    return jsonify(reminders=S.list_reminders(uid(), status, request.args.get("opportunity_id", type=int)), alerts=I.alerts(cards, prefs["deadline_lead"]),
                   deadlines=I.deadline_groups(cards, prefs["deadline_lead"]), preferences=prefs, email_available=mail.available(), kinds=K.REMINDER_KINDS, opportunities=[{"id": c["id"], "title": c["title"]} for c in cards])


@bp.post("/reminders")
def reminders_add():
    fields, errors = clean_reminder(body())
    if errors:
        return bad("Please fix the highlighted fields.", errors)
    rid = S.add_reminder(uid(), fields)
    if rid is None:
        return missing()
    if rid == -1:
        return bad(f"You can keep up to {S.MAX_REMINDERS} reminders. Delete old ones first.")
    if rid == -2:
        return bad("You already have this reminder (same title, date and type), so a second one was not created.", {"title": "This reminder already exists."}, 409)
    return jsonify(id=rid, reminders=S.list_reminders(uid(), "pending")), 201


@bp.patch("/reminders/<int:rid>")
def reminders_update(rid):
    if not S.reminder_row(uid(), rid):
        return missing()
    b = body()
    fields, errors = clean_reminder(b, partial=True)
    if "status" in b:
        if b["status"] not in ("pending", "done", "dismissed"):
            errors["status"] = "Choose a valid status."
        fields["status"] = b["status"]
    if errors:
        return bad("Please fix the highlighted fields.", errors)
    if not S.update_reminder(uid(), rid, fields):
        return missing()
    return jsonify(reminders=S.list_reminders(uid(), request.args.get("status") or "pending"))


@bp.delete("/reminders/<int:rid>")
def reminders_delete(rid):
    return jsonify(ok=True) if S.delete_reminder(uid(), rid) else missing()


@bp.get("/preferences")
def prefs_get():
    from . import mail
    return jsonify(preferences=S.get_prefs(uid()), email_available=mail.available(), email_verified=bool(current_user()["email_verified_at"]))


@bp.put("/preferences")
def prefs_put():
    prefs, errors = S.save_prefs(uid(), body())
    if errors:
        return bad("Please fix the highlighted fields.", errors)
    return jsonify(preferences=prefs)


# ---------------------------------------------------------------- timeline

@bp.get("/activity")
def activity_list():
    oid = request.args.get("opportunity_id", type=int)
    if oid is not None and not _opp(oid):
        return missing()
    items = S.activity(uid(), oid, request.args.get("limit", 100, type=int), request.args.get("before", type=int))
    return jsonify(events=items, opportunities=[{"id": r["id"], "title": r["title"]} for r in S.list_opp_rows(uid())])


# ---------------------------------------------------------------- assistant

@bp.get("/assistant/insights")
def assistant_insights():
    ov = I.overview(uid())
    return jsonify(summary=ov["summary"], next_actions=ov["next_actions"], alerts=ov["alerts"], ai=AS.ai_available(), can=AS.CAPABILITIES, cannot=AS.CANNOT)


@bp.post("/assistant/chat")
def assistant_chat():
    if limited("mgr_assistant", uid(), 40, 60):
        return bad("You have asked many questions in the last hour. Please try again later.", status=429)
    messages, err = AS.parse_messages(body().get("messages"))
    if err:
        return bad(err)
    result, status = AS.reply(uid(), messages)
    return jsonify(**result), status


# ---------------------------------------------------------------- the account: export and delete

@bp.get("/account/export")
def account_export():
    """Everything Scholar Manager holds about the user, as JSON (document files are not included: download them from the vault)."""
    u, db = uid(), get_db()
    tables = {"opportunities": "mgr_opportunities", "requirements": "mgr_requirements", "assessments": "mgr_assessments", "documents": "mgr_documents",
              "document_versions": "mgr_document_versions", "required_documents": "mgr_required_documents", "tasks": "mgr_tasks", "reminders": "mgr_reminders",
              "activity": "mgr_activity"}
    data = {"exported_at": iso_utc(), "account": {"email": current_user()["email"], "name": current_user()["display_name"]}, "profile": S.get_profile(u),
            "preferences": S.get_prefs(u)}
    for key, table in tables.items():
        rows = [dict(r) for r in db.execute(f"SELECT * FROM {table} WHERE user_id = ?", (u,))]
        if key == "document_versions":
            for r in rows:
                r.pop("storage_key", None)
        data[key] = rows
    data["opportunity_details"] = [dict(r) for r in db.execute("SELECT d.* FROM mgr_opportunity_details d JOIN mgr_opportunities o ON o.id = d.opportunity_id WHERE o.user_id = ?", (u,))]
    resp = Response(json.dumps(data, indent=2, default=str), mimetype="application/json")
    resp.headers["Content-Disposition"] = "attachment; filename=scholar-manager-export.json"
    return resp


@bp.delete("/account")
def account_delete():
    b = body()
    row = get_db().execute("SELECT password_hash FROM users WHERE id = ?", (uid(),)).fetchone()
    if limited("mgr_account_delete", uid(), 5, 60):
        return bad("Too many attempts. Please try again later.", status=429)
    if b.get("confirm") != "DELETE" or not check_password_hash(row["password_hash"], str(b.get("password") or "")[:200]):
        return bad("Type DELETE and your current password to confirm.")
    user_id = uid()
    D.purge_user_files(user_id)
    db = get_db()
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    session.clear()
    return jsonify(ok=True)
