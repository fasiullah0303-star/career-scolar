"""Data access for Scholar Manager. Every function takes the owner's user id and puts it in the WHERE clause, so a row that belongs to someone
else simply does not exist for the caller (the API answers 404, never 403, so ids cannot be probed)."""
import json
import math
from datetime import date

from .dbx import get_db
from ..matcher.validators import validate_profile
from ..utils import iso_utc
from . import config as K
from . import documents as D
from . import eligibility as E
from .validators import today

MAX_OPPORTUNITIES = 200
MAX_REQUIREMENTS = 40
MAX_REQ_DOCS = 20
MAX_TASKS = 80
MAX_REMINDERS = 300


# ---------------------------------------------------------------- activity (the timeline)

EVENT_LABEL = {"opportunity_added": "Opportunity added", "opportunity_imported": "Imported from Scholar Career listings", "opportunity_updated": "Details updated",
               "eligibility_checked": "Eligibility checked", "document_attached": "Document attached", "document_removed": "Document detached",
               "document_uploaded": "Document uploaded", "task_completed": "Task completed", "task_reopened": "Task reopened", "task_added": "Task added",
               "status_changed": "Status changed", "reminder_created": "Reminder created", "marked_ready": "Marked ready to apply", "submitted": "Application submitted",
               "interview": "Interview recorded", "decision": "Final decision recorded", "withdrawn": "Application withdrawn", "requirements_complete": "Requirement list marked complete"}


def log(user_id, opp_id, event, summary, meta=None, commit=True):
    db = get_db()
    db.execute("INSERT INTO mgr_activity (user_id, opportunity_id, event, summary, meta_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
               (user_id, opp_id, event, summary[:300], json.dumps(meta or {}), iso_utc()))
    if commit:
        db.commit()


def activity(user_id, opp_id=None, limit=100, before_id=None):
    sql, args = "SELECT a.*, o.title AS opportunity_title FROM mgr_activity a LEFT JOIN mgr_opportunities o ON o.id = a.opportunity_id AND o.user_id = a.user_id WHERE a.user_id = ?", [user_id]
    if opp_id is not None:
        sql += " AND a.opportunity_id = ?"
        args.append(opp_id)
    if before_id:
        sql += " AND a.id < ?"
        args.append(before_id)
    rows = get_db().execute(sql + " ORDER BY a.id DESC LIMIT ?", args + [max(1, min(limit, 200))]).fetchall()
    return [{"id": r["id"], "opportunity_id": r["opportunity_id"], "opportunity_title": r["opportunity_title"], "event": r["event"],
             "label": EVENT_LABEL.get(r["event"], r["event"].replace("_", " ").title()), "summary": r["summary"], "created_at": r["created_at"]} for r in rows]


# ---------------------------------------------------------------- profile and preferences

def get_profile(user_id):
    row = get_db().execute("SELECT profile_json FROM mgr_profiles WHERE user_id = ?", (user_id,)).fetchone()
    try:
        raw = json.loads(row["profile_json"]) if row else {}
    except ValueError:
        raw = {}
    profile, _errors = validate_profile(raw)   # always re-validated: only whitelisted, typed values are ever used
    return profile


def profile_gaps(profile):
    """What a requirement check would still need from the profile (plain sentences)."""
    labels = (("nationality", "Nationality"), ("completed", "Highest completed qualification"), ("desired_degree", "Degree you want"),
              ("grade", "Your grade"), ("subjects", "Subject"), ("age_range", "Age range"))
    return [lab for key, lab in labels if not profile.get(key)]


def save_profile(user_id, raw):
    """Store the cleaned profile. Partial profiles are fine here (the Matcher needs a complete one; the Manager only needs what a requirement asks for)."""
    profile, errors = validate_profile(raw)
    db = get_db()
    db.execute("INSERT INTO mgr_profiles (user_id, profile_json, updated_at) VALUES (?, ?, ?) "
               "ON CONFLICT(user_id) DO UPDATE SET profile_json = excluded.profile_json, updated_at = excluded.updated_at",
               (user_id, json.dumps(profile), iso_utc()))
    db.commit()
    return profile, errors


def get_prefs(user_id):
    r = get_db().execute("SELECT * FROM mgr_preferences WHERE user_id = ?", (user_id,)).fetchone()
    return {"email_reminders": bool(r["email_reminders"]) if r else False, "deadline_lead": r["deadline_lead"] if r else 7, "timezone": r["timezone"] if r else "UTC"}


def save_prefs(user_id, raw):
    from .validators import is_int, tz_ok
    cur = get_prefs(user_id)
    errors = {}
    er = raw.get("email_reminders", cur["email_reminders"])
    if not isinstance(er, bool):
        errors["email_reminders"] = "Choose on or off."
    lead = raw.get("deadline_lead", cur["deadline_lead"])
    if not is_int(lead) or not 1 <= lead <= 60:
        errors["deadline_lead"] = "Choose between 1 and 60 days."
    tz = str(raw.get("timezone", cur["timezone"]))[:60]
    if not tz_ok(tz):
        errors["timezone"] = "Unknown time zone."
    if errors:
        return cur, errors
    db = get_db()
    db.execute("INSERT INTO mgr_preferences (user_id, email_reminders, deadline_lead, timezone, updated_at) VALUES (?, ?, ?, ?, ?) "
               "ON CONFLICT(user_id) DO UPDATE SET email_reminders = excluded.email_reminders, deadline_lead = excluded.deadline_lead, "
               "timezone = excluded.timezone, updated_at = excluded.updated_at", (user_id, int(er), lead, tz, iso_utc()))
    db.commit()
    return get_prefs(user_id), {}


# ---------------------------------------------------------------- opportunities

SORTS = {"deadline": "CASE WHEN deadline_utc IS NULL THEN 1 ELSE 0 END, deadline_utc ASC, id DESC",
         "status": "CASE status WHEN 'in_progress' THEN 0 WHEN 'ready_to_apply' THEN 1 WHEN 'not_started' THEN 2 WHEN 'planning' THEN 3 WHEN 'submitted' THEN 4 "
                   "WHEN 'under_review' THEN 5 WHEN 'interview' THEN 6 WHEN 'accepted' THEN 7 WHEN 'rejected' THEN 8 ELSE 9 END, deadline_utc ASC, id DESC",
         "created": "created_at DESC, id DESC", "title": "title COLLATE NOCASE ASC, id ASC"}


# An opportunity row carries its optional texts (description, source_url, requirements_text) from the details table, empty when there are none.
OPP_SELECT = ("SELECT o.*, COALESCE(d.description, '') AS description, COALESCE(d.source_url, '') AS source_url, COALESCE(d.requirements_text, '') AS requirements_text "
              "FROM mgr_opportunities o LEFT JOIN mgr_opportunity_details d ON d.opportunity_id = o.id")
DETAIL_COLS = ("description", "source_url", "requirements_text")


def save_details(opp_id, f):
    cols = {k: f[k] for k in DETAIL_COLS if k in f}
    if not cols:
        return
    db = get_db()
    db.execute("INSERT OR IGNORE INTO mgr_opportunity_details (opportunity_id, updated_at) VALUES (?, ?)", (opp_id, iso_utc()))
    db.execute(f"UPDATE mgr_opportunity_details SET {', '.join(c + ' = ?' for c in cols)}, updated_at = ? WHERE opportunity_id = ?", list(cols.values()) + [iso_utc(), opp_id])


def opp_row(user_id, opp_id):
    if not isinstance(opp_id, int) or isinstance(opp_id, bool):
        return None
    return get_db().execute(OPP_SELECT + " WHERE o.id = ? AND o.user_id = ?", (opp_id, user_id)).fetchone()


def count_opportunities(user_id):
    return get_db().execute("SELECT COUNT(*) FROM mgr_opportunities WHERE user_id = ?", (user_id,)).fetchone()[0]


def list_opp_rows(user_id, q="", status="", category="", sort="deadline"):
    sql, args = OPP_SELECT + " WHERE o.user_id = ?", [user_id]
    q = (q or "").strip()[:80]
    if q:
        like = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        sql += " AND (title LIKE ? ESCAPE '\\' OR organization LIKE ? ESCAPE '\\' OR notes LIKE ? ESCAPE '\\')"
        args += [like, like, like]
    if status in K.STATUS_KEYS:
        group = K.STATUS_GROUP.get(status, (status,))
        sql += " AND status IN (" + ", ".join("?" * len(group)) + ")"
        args += list(group)
    elif status == "active":
        sql += " AND status IN (" + ", ".join("'%s'" % x for x in K.ACTIVE_STATUSES) + ")"
    if category in K.CATEGORY_KEYS:
        sql += " AND category = ?"
        args.append(category)
    return get_db().execute(sql + " ORDER BY " + SORTS.get(sort, SORTS["deadline"]), args).fetchall()


def create_opportunity(user_id, f, source_id=None):
    if count_opportunities(user_id) >= MAX_OPPORTUNITIES:
        return None
    db, now = get_db(), iso_utc()
    oid = db.execute("INSERT INTO mgr_opportunities (user_id, source_opportunity_id, category, title, organization, country_code, application_url, deadline_date, "
                     "deadline_time, deadline_tz, deadline_utc, notes, status, status_changed_at, created_at, updated_at) "
                     "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                     (user_id, source_id, f.get("category", "scholarship"), f["title"], f.get("organization", ""), f.get("country_code", ""), f.get("application_url", ""),
                      f.get("deadline_date"), f.get("deadline_time", ""), f.get("deadline_tz", ""), f.get("deadline_utc"), f.get("notes", ""),
                      f.get("status", "not_started"), now, now, now)).lastrowid
    save_details(oid, f)
    log(user_id, oid, "opportunity_imported" if source_id else "opportunity_added", f"Added \"{f['title']}\"", commit=False)
    db.commit()
    return oid


def update_opportunity(user_id, opp_id, f):
    row = opp_row(user_id, opp_id)
    if not row:
        return False
    status = f.pop("status", None)
    cols = [k for k in ("category", "title", "organization", "country_code", "application_url", "deadline_date", "deadline_time", "deadline_tz", "deadline_utc", "notes") if k in f]
    db = get_db()
    if cols:
        db.execute(f"UPDATE mgr_opportunities SET {', '.join(c + ' = ?' for c in cols)}, updated_at = ? WHERE id = ? AND user_id = ?",
                   [f[c] for c in cols] + [iso_utc(), opp_id, user_id])
        log(user_id, opp_id, "opportunity_updated", "Updated the opportunity details", commit=False)
    if any(k in f for k in DETAIL_COLS):
        save_details(opp_id, f)
        db.execute("UPDATE mgr_opportunities SET updated_at = ? WHERE id = ? AND user_id = ?", (iso_utc(), opp_id, user_id))
    db.commit()
    if status:
        set_status(user_id, opp_id, status)
    return True


STATUS_EVENT = {"ready_to_apply": "marked_ready", "submitted": "submitted", "interview": "interview", "accepted": "decision", "rejected": "decision", "withdrawn": "withdrawn"}


def set_status(user_id, opp_id, status):
    row = opp_row(user_id, opp_id)
    if not row or status not in K.STATUS_KEYS:
        return False
    if K.canon(row["status"]) == status:
        return True
    db, now = get_db(), iso_utc()
    db.execute("UPDATE mgr_opportunities SET status = ?, status_changed_at = ?, updated_at = ? WHERE id = ? AND user_id = ?", (status, now, now, opp_id, user_id))
    event = STATUS_EVENT.get(status, "status_changed")
    log(user_id, opp_id, event, f"Status changed from {K.STATUS_LABEL[row['status']]} to {K.STATUS_LABEL[status]}", {"from": K.canon(row["status"]), "to": status}, commit=False)
    db.commit()
    return True


def delete_opportunity(user_id, opp_id):
    """Removes the opportunity and, through ON DELETE CASCADE, its requirements, tasks, reminders, assessments and history. Vault documents stay."""
    if not opp_row(user_id, opp_id):
        return False
    db = get_db()
    db.execute("DELETE FROM mgr_opportunities WHERE id = ? AND user_id = ?", (opp_id, user_id))
    db.commit()
    return True


def set_requirements_complete(user_id, opp_id, value):
    row = opp_row(user_id, opp_id)
    if not row:
        return False
    db = get_db()
    db.execute("UPDATE mgr_opportunities SET requirements_complete = ?, updated_at = ? WHERE id = ? AND user_id = ?", (1 if value else 0, iso_utc(), opp_id, user_id))
    if value and not row["requirements_complete"]:
        log(user_id, opp_id, "requirements_complete", "Marked the requirement list as complete", commit=False)
    db.commit()
    return True


# ---------------------------------------------------------------- requirements

def list_requirements(user_id, opp_id):
    out = []
    for r in get_db().execute("SELECT * FROM mgr_requirements WHERE opportunity_id = ? AND user_id = ? ORDER BY position, id", (opp_id, user_id)):
        try:
            value = json.loads(r["value_json"])
        except ValueError:
            value = {}
        out.append({"id": r["id"], "kind": r["kind"], "kind_label": K.KIND_LABEL[r["kind"]], "label": r["label"], "value": value, "source": r["source"],
                    "self_confirmed": bool(r["self_confirmed"])})
    return out


def add_requirement(user_id, opp_id, kind, label, value, source="user", self_confirmed=False):
    if not opp_row(user_id, opp_id):
        return None
    db = get_db()
    n = db.execute("SELECT COUNT(*) FROM mgr_requirements WHERE opportunity_id = ? AND user_id = ?", (opp_id, user_id)).fetchone()[0]
    if n >= MAX_REQUIREMENTS:
        return -1
    now = iso_utc()
    rid = db.execute("INSERT INTO mgr_requirements (opportunity_id, user_id, kind, label, value_json, source, self_confirmed, position, created_at, updated_at) "
                     "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (opp_id, user_id, kind, label, json.dumps(value), source, int(self_confirmed), n, now, now)).lastrowid
    # A new requirement means the list is no longer known to be complete.
    db.execute("UPDATE mgr_opportunities SET requirements_complete = 0, updated_at = ? WHERE id = ? AND user_id = ?", (now, opp_id, user_id))
    db.commit()
    return rid


def update_requirement(user_id, req_id, fields):
    db = get_db()
    row = db.execute("SELECT * FROM mgr_requirements WHERE id = ? AND user_id = ?", (req_id, user_id)).fetchone() if isinstance(req_id, int) else None
    if not row:
        return False
    cols = {k: v for k, v in fields.items() if k in ("label", "value_json", "self_confirmed")}
    if cols:
        db.execute(f"UPDATE mgr_requirements SET {', '.join(c + ' = ?' for c in cols)}, updated_at = ? WHERE id = ? AND user_id = ?", list(cols.values()) + [iso_utc(), req_id, user_id])
        if "value_json" in cols:
            db.execute("UPDATE mgr_opportunities SET requirements_complete = 0 WHERE id = ? AND user_id = ?", (row["opportunity_id"], user_id))
        db.commit()
    return True


def delete_requirement(user_id, req_id):
    db = get_db()
    row = db.execute("SELECT * FROM mgr_requirements WHERE id = ? AND user_id = ?", (req_id, user_id)).fetchone() if isinstance(req_id, int) else None
    if not row:
        return False
    db.execute("DELETE FROM mgr_requirements WHERE id = ? AND user_id = ?", (req_id, user_id))
    db.commit()
    return True


def requirement_row(user_id, req_id):
    return get_db().execute("SELECT * FROM mgr_requirements WHERE id = ? AND user_id = ?", (req_id, user_id)).fetchone() if isinstance(req_id, int) else None


# ---------------------------------------------------------------- required documents

def vault_by_category(user_id):
    out = {}
    for r in get_db().execute("SELECT id, category, title FROM mgr_documents WHERE user_id = ? ORDER BY updated_at DESC", (user_id,)):
        out.setdefault(r["category"], []).append({"id": r["id"], "title": r["title"]})
    return out


def list_required_docs(user_id, opp_id, vault=None):
    vault = vault if vault is not None else vault_by_category(user_id)
    db = get_db()
    out = []
    for r in db.execute("SELECT * FROM mgr_required_documents WHERE opportunity_id = ? AND user_id = ? ORDER BY position, id", (opp_id, user_id)):
        doc = db.execute("SELECT * FROM mgr_documents WHERE id = ? AND user_id = ?", (r["document_id"], user_id)).fetchone() if r["document_id"] else None
        status = D.required_status(r, doc, bool(vault.get(r["category"])))
        out.append({"id": r["id"], "category": r["category"], "category_label": K.DOC_LABEL[r["category"]], "label": r["label"], "required": bool(r["required"]),
                    "document_id": r["document_id"], "document_title": doc["title"] if doc else "", "review_state": r["review_state"],
                    "status": status, "status_label": D.STATUS_LABEL[status],
                    "suggestions": [] if doc else vault.get(r["category"], [])[:5]})
    return out


def add_required_doc(user_id, opp_id, category, label, required=True):
    if not opp_row(user_id, opp_id) or category not in K.DOC_CATEGORY_KEYS:
        return None
    db = get_db()
    n = db.execute("SELECT COUNT(*) FROM mgr_required_documents WHERE opportunity_id = ? AND user_id = ?", (opp_id, user_id)).fetchone()[0]
    if n >= MAX_REQ_DOCS:
        return -1
    now = iso_utc()
    rid = db.execute("INSERT INTO mgr_required_documents (opportunity_id, user_id, category, label, required, position, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                     (opp_id, user_id, category, (label or K.DOC_LABEL[category])[:120], int(required), n, now, now)).lastrowid
    db.commit()
    return rid


def req_doc_row(user_id, rid):
    return get_db().execute("SELECT * FROM mgr_required_documents WHERE id = ? AND user_id = ?", (rid, user_id)).fetchone() if isinstance(rid, int) and not isinstance(rid, bool) else None


def attach_document(user_id, rid, doc_id):
    """Point a required-document row at one of the user's own vault documents (or detach with doc_id=None)."""
    row = req_doc_row(user_id, rid)
    if not row:
        return False
    db = get_db()
    if doc_id is None:
        db.execute("UPDATE mgr_required_documents SET document_id = NULL, review_state = 'pending', updated_at = ? WHERE id = ? AND user_id = ?", (iso_utc(), rid, user_id))
        log(user_id, row["opportunity_id"], "document_removed", f"Detached the document from \"{row['label']}\"", commit=False)
    else:
        doc = D.get(user_id, doc_id)
        if not doc:
            return False
        db.execute("UPDATE mgr_required_documents SET document_id = ?, review_state = 'pending', updated_at = ? WHERE id = ? AND user_id = ?", (doc_id, iso_utc(), rid, user_id))
        log(user_id, row["opportunity_id"], "document_attached", f"Attached \"{doc['title']}\" to \"{row['label']}\"", commit=False)
    db.commit()
    return True


def set_review_state(user_id, rid, state):
    row = req_doc_row(user_id, rid)
    if not row or state not in ("pending", "ok", "needs_review"):
        return False
    db = get_db()
    db.execute("UPDATE mgr_required_documents SET review_state = ?, updated_at = ? WHERE id = ? AND user_id = ?", (state, iso_utc(), rid, user_id))
    db.commit()
    return True


def delete_required_doc(user_id, rid):
    if not req_doc_row(user_id, rid):
        return False
    db = get_db()
    db.execute("DELETE FROM mgr_required_documents WHERE id = ? AND user_id = ?", (rid, user_id))
    db.commit()
    return True


# ---------------------------------------------------------------- tasks

def list_tasks(user_id, opp_id=None, status=None):
    sql, args = "SELECT t.*, o.title AS opportunity_title, o.organization AS organization, o.application_url AS application_url FROM mgr_tasks t JOIN mgr_opportunities o ON o.id = t.opportunity_id AND o.user_id = t.user_id WHERE t.user_id = ?", [user_id]
    if opp_id is not None:
        sql += " AND t.opportunity_id = ?"
        args.append(opp_id)
    if status in ("open", "done"):
        sql += " AND t.status = ?"
        args.append(status)
    day = today()
    out = []
    # The full wording of each rule, so a "Verify" step shows all of it (the stored task title is cut at 160 characters).
    labels = {r["id"]: r["label"] for r in get_db().execute("SELECT id, label FROM mgr_requirements WHERE user_id = ?", (user_id,))}
    for r in get_db().execute(sql + " ORDER BY t.status = 'done', CASE WHEN t.due_date IS NULL THEN 1 ELSE 0 END, t.due_date, t.position, t.id", args):
        key = r["auto_key"] or ""
        rid = int(key[4:]) if key.startswith("req:") else None
        out.append({"id": r["id"], "opportunity_id": r["opportunity_id"], "opportunity_title": r["opportunity_title"], "title": r["title"], "notes": r["notes"],
                    "detail": labels.get(rid, ""), "organization": r["organization"], "application_url": r["application_url"],
                    "auto": r["auto_key"] is not None, "auto_key": r["auto_key"], "status": r["status"], "due_date": r["due_date"], "completed_at": r["completed_at"],
                    "overdue": r["status"] == "open" and bool(r["due_date"]) and r["due_date"] < day,
                    "manual": r["auto_key"] is None or r["auto_key"] in ("form", "review_final")})
    return out


def task_row(user_id, tid):
    return get_db().execute("SELECT * FROM mgr_tasks WHERE id = ? AND user_id = ?", (tid, user_id)).fetchone() if isinstance(tid, int) and not isinstance(tid, bool) else None


def add_task(user_id, opp_id, fields):
    if not opp_row(user_id, opp_id):
        return None
    db = get_db()
    if db.execute("SELECT COUNT(*) FROM mgr_tasks WHERE opportunity_id = ? AND user_id = ?", (opp_id, user_id)).fetchone()[0] >= MAX_TASKS:
        return -1
    now = iso_utc()
    n = db.execute("SELECT COALESCE(MAX(position), 0) + 1 FROM mgr_tasks WHERE opportunity_id = ? AND user_id = ?", (opp_id, user_id)).fetchone()[0]
    tid = db.execute("INSERT INTO mgr_tasks (opportunity_id, user_id, title, notes, due_date, position, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                     (opp_id, user_id, fields["title"], fields.get("notes", ""), fields.get("due_date"), n, now, now)).lastrowid
    log(user_id, opp_id, "task_added", f"Added the task \"{fields['title']}\"", commit=False)
    db.commit()
    return tid


def update_task(user_id, tid, fields):
    row = task_row(user_id, tid)
    if not row:
        return False
    if row["auto_key"] is not None:
        fields = {k: v for k, v in fields.items() if k in ("due_date", "notes")}   # a generated task keeps its title (it follows the requirement)
    cols = [k for k in ("title", "notes", "due_date") if k in fields]
    if cols:
        db = get_db()
        db.execute(f"UPDATE mgr_tasks SET {', '.join(c + ' = ?' for c in cols)}, updated_at = ? WHERE id = ? AND user_id = ?", [fields[c] for c in cols] + [iso_utc(), tid, user_id])
        db.commit()
    return True


def set_task_done(user_id, tid, done):
    """(ok, message). Tasks the system completes by itself (a document, a requirement, the submission) cannot be ticked by hand."""
    row = task_row(user_id, tid)
    if not row:
        return False, "not_found"
    if row["auto_key"] is not None and row["auto_key"] not in ("form", "review_final"):
        return False, "This task completes by itself when the matching document, requirement or submission is in place."
    status = "done" if done else "open"
    if row["status"] == status:
        return True, ""
    db = get_db()
    db.execute("UPDATE mgr_tasks SET status = ?, completed_at = ?, updated_at = ? WHERE id = ? AND user_id = ?", (status, iso_utc() if done else None, iso_utc(), tid, user_id))
    log(user_id, row["opportunity_id"], "task_completed" if done else "task_reopened", ("Completed" if done else "Reopened") + f" \"{row['title']}\"", commit=False)
    db.commit()
    return True, ""


def delete_task(user_id, tid):
    row = task_row(user_id, tid)
    if not row or row["auto_key"] is not None:
        return False
    db = get_db()
    db.execute("DELETE FROM mgr_tasks WHERE id = ? AND user_id = ?", (tid, user_id))
    db.commit()
    return True


# ---------------------------------------------------------------- reminders

def list_reminders(user_id, status=None, opp_id=None):
    sql, args = ("SELECT r.*, o.title AS opportunity_title FROM mgr_reminders r LEFT JOIN mgr_opportunities o ON o.id = r.opportunity_id AND o.user_id = r.user_id "
                 "WHERE r.user_id = ?"), [user_id]
    if status in ("pending", "done", "dismissed"):
        sql += " AND r.status = ?"
        args.append(status)
    if opp_id is not None:
        sql += " AND r.opportunity_id = ?"
        args.append(opp_id)
    day = today()
    order = "r.remind_at ASC, r.id" if status == "pending" else "r.remind_at DESC, r.id DESC"
    out = []
    for r in get_db().execute(sql + " ORDER BY " + order + " LIMIT 300", args):
        out.append({"id": r["id"], "opportunity_id": r["opportunity_id"], "opportunity_title": r["opportunity_title"] or "", "kind": r["kind"],
                    "kind_label": dict(K.REMINDER_KINDS)[r["kind"]], "title": r["title"], "notes": r["notes"], "remind_at": r["remind_at"], "priority": r["priority"],
                    "status": r["status"], "due": r["status"] == "pending" and r["remind_at"] <= day, "overdue": r["status"] == "pending" and r["remind_at"] < day})
    return out


def reminder_row(user_id, rid):
    return get_db().execute("SELECT * FROM mgr_reminders WHERE id = ? AND user_id = ?", (rid, user_id)).fetchone() if isinstance(rid, int) and not isinstance(rid, bool) else None


def add_reminder(user_id, f):
    db = get_db()
    opp = f.get("opportunity_id")
    if opp is not None and not opp_row(user_id, opp):
        return None
    if db.execute("SELECT COUNT(*) FROM mgr_reminders WHERE user_id = ?", (user_id,)).fetchone()[0] >= MAX_REMINDERS:
        return -1
    same = db.execute("SELECT id FROM mgr_reminders WHERE user_id = ? AND status = 'pending' AND remind_at = ? AND kind = ? AND lower(title) = lower(?) AND COALESCE(opportunity_id, 0) = ?",
                      (user_id, f["remind_at"], f["kind"], f["title"], opp or 0)).fetchone()
    if same:
        return -2                                                         # the same reminder already exists: never create a second one
    now = iso_utc()
    rid = db.execute("INSERT INTO mgr_reminders (user_id, opportunity_id, kind, title, notes, remind_at, priority, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                     (user_id, opp, f["kind"], f["title"], f.get("notes", ""), f["remind_at"], f["priority"], now, now)).lastrowid
    if opp is not None:
        log(user_id, opp, "reminder_created", f"Set a reminder: \"{f['title']}\" for {f['remind_at']}", commit=False)
    db.commit()
    return rid


def update_reminder(user_id, rid, f):
    row = reminder_row(user_id, rid)
    if not row:
        return False
    if "opportunity_id" in f:
        if f["opportunity_id"] is not None and not opp_row(user_id, f["opportunity_id"]):
            return False
    cols = [k for k in ("title", "kind", "notes", "remind_at", "priority", "opportunity_id") if k in f]
    db = get_db()
    if cols:
        extra = ", email_sent_at = NULL" if "remind_at" in cols else ""
        db.execute(f"UPDATE mgr_reminders SET {', '.join(c + ' = ?' for c in cols)}{extra}, updated_at = ? WHERE id = ? AND user_id = ?", [f[c] for c in cols] + [iso_utc(), rid, user_id])
    if f.get("status") in ("pending", "done", "dismissed"):
        db.execute("UPDATE mgr_reminders SET status = ?, updated_at = ? WHERE id = ? AND user_id = ?", (f["status"], iso_utc(), rid, user_id))
    db.commit()
    return True


def delete_reminder(user_id, rid):
    if not reminder_row(user_id, rid):
        return False
    db = get_db()
    db.execute("DELETE FROM mgr_reminders WHERE id = ? AND user_id = ?", (rid, user_id))
    db.commit()
    return True


# ---------------------------------------------------------------- assessments

def docs_for_assessment(user_id):
    return {cat: [d["title"] for d in docs] for cat, docs in vault_by_category(user_id).items()}


def live_assessment(user_id, opp_id, profile=None, requirements=None, row=None):
    row = row or opp_row(user_id, opp_id)
    profile = profile if profile is not None else get_profile(user_id)
    requirements = requirements if requirements is not None else list_requirements(user_id, opp_id)
    return E.assess(requirements, profile, bool(row["requirements_complete"]), docs_for_assessment(user_id))


def run_assessment(user_id, opp_id):
    """Compute and store a snapshot (the user pressed "Run assessment"). Returns the result."""
    row = opp_row(user_id, opp_id)
    if not row:
        return None
    result = live_assessment(user_id, opp_id, row=row)
    db = get_db()
    db.execute("INSERT INTO mgr_assessments (opportunity_id, user_id, method_version, input_hash, overall, verified_count, total_count, details_json, created_at) "
               "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (opp_id, user_id, result["method_version"], result["input_hash"], result["overall"], result["verified"], result["total"],
                                                      json.dumps(result["results"]), iso_utc()))
    log(user_id, opp_id, "eligibility_checked", f"Eligibility checked: {result['overall_label']} ({result['verified']} of {result['total']} requirements verified)", commit=False)
    db.commit()
    return result


def last_assessment(user_id, opp_id):
    r = get_db().execute("SELECT * FROM mgr_assessments WHERE opportunity_id = ? AND user_id = ? ORDER BY id DESC LIMIT 1", (opp_id, user_id)).fetchone()
    return {"id": r["id"], "created_at": r["created_at"], "overall": r["overall"], "verified": r["verified_count"], "total": r["total_count"], "input_hash": r["input_hash"]} if r else None


# ---------------------------------------------------------------- deadlines

def days_left(row):
    """Same rule as the public pages (a date-only deadline runs to the end of that day anywhere on Earth); negative when overdue."""
    if not row["deadline_date"]:
        return None
    from ..utils import deadline_to_utc, days_until
    try:
        left = days_until(deadline_to_utc(row["deadline_date"], row["deadline_time"] or "", row["deadline_tz"] or ""))
    except Exception:
        return (date.fromisoformat(row["deadline_date"]) - date.today()).days
    if left is None:
        return None
    return int(left) if left >= 0 else math.floor(left)


def deadline_human(row):
    if not row["deadline_date"]:
        return ""
    d = date.fromisoformat(row["deadline_date"])
    # A time without a zone is read as UTC (see validators); say so instead of letting the student assume local time.
    return f"{d.day} {d.strftime('%b %Y')}" + (f", {row['deadline_time']} {row['deadline_tz'] or 'UTC'}" if row["deadline_time"] else "")
