"""Read-only export of the PUBLIC content (same data as scripts/export_content.py) for the admin download button.

Only the tables below are read, with SELECT only. Tables with personal data (admin_users, subscribers, messages,
reports, manager_*, mgr_*, sessions) are never touched, and columns that identify a person are dropped."""
import json

from .db import query

TABLES = ("opportunities", "guides", "opportunity_funding", "opportunity_flags", "eligibility_review", "verification_log")
PERSONAL = {"admin_email", "reviewed_by", "email", "password_hash"}


def build():
    existing = {r["name"] for r in query("SELECT name FROM sqlite_master WHERE type='table'")}
    out = {"format": "scholar-career-content-export/1", "tables": {}}
    for t in TABLES:
        if t in existing:
            rows = query(f"SELECT * FROM {t}")
            out["tables"][t] = [{k: r[k] for k in r.keys() if k not in PERSONAL} for r in rows]
    return out


def to_json(data):
    return json.dumps(data, ensure_ascii=False, indent=1)
