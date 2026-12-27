"""The Smart Checklist: tasks generated from an opportunity's real requirements and required documents.

Generated tasks have an auto_key:
  eligibility        "Review eligibility"        done once an eligibility assessment has been run
  req:<id>           "Verify: <requirement>"     one per requirement that is not yet met; done when the requirement is GREEN
  doc:<id>           "Prepare <document>"        one per required document; done when a current, reviewed document is attached
  form, review_final manual tasks the user ticks
  submit             "Submit on the official website"   done when the status shows the application was sent
The system owns the done state of the generated ones (tick-by-hand is refused for them) so progress always reflects real records.
The user's own tasks (auto_key NULL) are fully theirs. Progress is done / total of the task rows."""
from .dbx import get_db
from ..utils import iso_utc
from . import config as K
from . import service as S

DOC_VERBS = {"cv": "Prepare CV", "sop": "Prepare Statement of Purpose", "transcript": "Collect academic transcripts", "degree": "Collect degree certificate",
             "recommendation": "Obtain recommendation letter", "passport": "Prepare passport copy", "language_certificate": "Obtain language test certificate"}


def _title_for_doc(d):
    verb = DOC_VERBS.get(d["category"])
    return verb if verb and d["label"] == K.DOC_LABEL[d["category"]] else f"Prepare {d['label']}"


def desired(opp, assessment, req_docs, has_assessment):
    """[(auto_key, title, done, position)]: done is True/False for system-owned tasks and None for manual ones."""
    out = [("eligibility", "Review eligibility requirements", bool(has_assessment), 0)]
    for i, x in enumerate(assessment["results"]):
        if x["result"] != "pass":
            out.append((f"req:{x['id']}", f"Verify: {x['label']}"[:160], False, 10 + i))
    for i, d in enumerate(req_docs):
        out.append((f"doc:{d['id']}", _title_for_doc(d)[:160], d["status"] in ("uploaded", "have"), 100 + i))
    out += [("form", "Complete the application form", None, 900), ("review_final", "Review the final application", None, 910),
            ("submit", "Submit on the official website", opp["status"] in K.SENT_STATUSES, 920)]
    return out


def sync(user_id, opp, assessment, req_docs):
    """Create missing generated tasks, refresh the done state of system-owned ones, remove ones whose source is gone. Idempotent."""
    db, now = get_db(), iso_utc()
    opp_id = opp["id"]
    has_assessment = bool(S.last_assessment(user_id, opp_id))
    want = desired(opp, assessment, req_docs, has_assessment)
    have = {r["auto_key"]: r for r in db.execute("SELECT * FROM mgr_tasks WHERE opportunity_id = ? AND user_id = ? AND auto_key IS NOT NULL", (opp_id, user_id))}
    wanted_keys = {k for k, _t, _d, _p in want}
    changed = False
    for key, title, done, pos in want:
        row = have.get(key)
        if row is None:
            if db.execute("SELECT COUNT(*) FROM mgr_tasks WHERE opportunity_id = ? AND user_id = ?", (opp_id, user_id)).fetchone()[0] >= S.MAX_TASKS:
                continue
            doc_id = int(key[4:]) if key.startswith("doc:") else None
            db.execute("INSERT INTO mgr_tasks (opportunity_id, user_id, title, auto_key, required_doc_id, status, completed_at, position, created_at, updated_at) "
                       "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (opp_id, user_id, title, key, doc_id, "done" if done else "open", now if done else None, pos, now, now))
            changed = True
            continue
        updates = {}
        if row["title"] != title:
            updates["title"] = title
        if done is not None and (row["status"] == "done") != done:
            updates.update(status="done" if done else "open", completed_at=now if done else None)
            S.log(user_id, opp_id, "task_completed" if done else "task_reopened",
                  ("Completed" if done else "Reopened") + f" \"{title}\" (detected from your records)", commit=False)
        if updates:
            db.execute(f"UPDATE mgr_tasks SET {', '.join(c + ' = ?' for c in updates)}, updated_at = ? WHERE id = ? AND user_id = ?", list(updates.values()) + [now, row["id"], user_id])
            changed = True
    for key, row in have.items():
        if key not in wanted_keys and (key.startswith("doc:") or key.startswith("req:") or key == "eligibility"):
            db.execute("DELETE FROM mgr_tasks WHERE id = ? AND user_id = ?", (row["id"], user_id))
            changed = True
    if changed:
        db.commit()


def progress(tasks):
    total = len(tasks)
    done = sum(1 for t in tasks if t["status"] == "done")
    return {"done": done, "total": total, "open": total - done, "overdue": sum(1 for t in tasks if t["overdue"])}
