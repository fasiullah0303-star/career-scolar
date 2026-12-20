#!/usr/bin/env python3
"""Read-only export of the PUBLIC content: listings, guides, and the per-listing funding/eligibility notes.

It opens the database in SQLite read-only mode (it cannot write), and it never reads the tables that hold personal data
(admin_users, subscribers, messages, reports, manager_*, mgr_*, sessions) and drops any column that holds an admin's email or id. The output is one JSON file you can share.

    python scripts/export_content.py /path/to/career_scholar.db content-export.json
"""
import json
import sqlite3
import sys
from pathlib import Path

# Only these tables are ever read. Nothing else in the database is touched.
TABLES = ("opportunities", "guides", "opportunity_funding", "opportunity_flags", "eligibility_review", "verification_log")
# Columns that identify a person (an admin's email or id) are never exported, even from the tables above.
PERSONAL = {"admin_email", "reviewed_by", "email", "password_hash"}


def main(db_path, out_path):
    uri = Path(db_path).resolve().as_uri() + "?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row
    existing = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    out = {"format": "scholar-career-content-export/1", "tables": {}}
    for t in TABLES:
        if t not in existing:
            continue
        rows = con.execute(f"SELECT * FROM {t}").fetchall()
        out["tables"][t] = [{k: r[k] for k in r.keys() if k not in PERSONAL} for r in rows]
    con.close()
    Path(out_path).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for t, rows in out["tables"].items():
        print(f"{t}: {len(rows)} rows")
    print(f"Written to {out_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
