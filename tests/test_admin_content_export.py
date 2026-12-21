"""The admin 'Export content' download: login only, read-only, no personal data."""
import json

from app.db import connect
from tests.test_app import ADMIN_EMAIL, app, client, login  # noqa: F401  (shared fixtures)


def test_export_requires_login(client):
    r = client.get("/admin/export-content")
    assert r.status_code == 302 and "/admin/login" in r.headers["Location"]


def test_export_is_a_json_download_with_public_content_only(app, client):
    conn = connect(app.config["DATABASE"])
    conn.commit()
    before = conn.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0]
    conn.close()
    login(client)
    r = client.get("/admin/export-content")
    assert r.status_code == 200 and r.mimetype == "application/json"
    assert "attachment" in r.headers["Content-Disposition"] and r.headers["Cache-Control"] == "no-store"
    data = json.loads(r.data)
    assert data["format"] == "scholar-career-content-export/1"
    assert len(data["tables"]["opportunities"]) == before > 0
    assert "guides" in data["tables"]
    text = r.get_data(as_text=True)
    assert ADMIN_EMAIL not in text and "password_hash" not in text
    assert set(data["tables"]) <= {"opportunities", "guides", "opportunity_funding", "opportunity_flags", "eligibility_review", "verification_log"}


def test_export_changes_nothing_but_the_audit_log(app, client):
    login(client)
    conn = connect(app.config["DATABASE"])
    n = conn.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0]
    conn.close()
    client.get("/admin/export-content")
    conn = connect(app.config["DATABASE"])
    assert conn.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0] == n
    assert conn.execute("SELECT COUNT(*) FROM audit_log WHERE action='export_content'").fetchone()[0] == 1
    conn.close()
