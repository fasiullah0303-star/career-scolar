"""Phase 5: per-field upload validation, Upload on missing rows, full backup and restore, timeline upcoming steps, menu entries."""
import itertools
import pathlib
import re

import pytest

from tests.test_manager_api import API, PDF, alice, app  # noqa: F401  (fixtures)

ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = ROOT / "app" / "static" / "js" / "manager"


@pytest.mark.parametrize("title_ok,cat_ok,file_ok", list(itertools.product([True, False], repeat=3)))
def test_upload_reports_exactly_the_bad_fields(alice, title_ok, cat_ok, file_ok):  # noqa: F811
    r = alice.upload(title="My CV" if title_ok else "", category="cv" if cat_ok else "nonsense",
                     content=PDF if file_ok else b"MZ\x90\x00 not a pdf", name="cv.pdf")
    bad = {k for k, ok in (("title", title_ok), ("category", cat_ok), ("file", file_ok)) if not ok}
    if not bad:
        assert r.status_code == 201
        return
    assert r.status_code == 400
    assert set(r.get_json()["fields"]) == bad


def test_missing_file_is_a_file_error(alice):  # noqa: F811
    r = alice.c.post(f"{API}/documents", data={"title": "x", "category": "cv"}, headers=alice.h(), content_type="multipart/form-data")
    assert r.status_code == 400 and "file" in r.get_json()["fields"]


def test_missing_document_rows_have_an_upload_button():
    js = (JS / "opportunity.js").read_text()
    assert "data-rdupload" in js and "uploadFor" in js and 'patch("required-documents/"' in js.replace(" ", "") or "required-documents/" in js


def test_backup_module_is_complete_and_safe():
    js = (JS / "backup.js").read_text()
    for needle in ("scholar-manager-backup", "allBlobs", "replaceAll", "check", "restore", "due"):
        assert needle in js
    assert "eval(" not in js and "innerHTML" not in js
    store = (JS / "local-store.js").read_text()
    assert "allBlobs" in store and "replaceAll" in store


def test_settings_and_overview_wire_backup(app):  # noqa: F811
    s = (JS / "settings.js").read_text()
    for needle in ("data-backup", "data-restore-open", "data-restore-file", "SM.confirm"):
        assert needle in s
    o = (JS / "overview.js").read_text()
    assert "SMBackup.due" in o and "persist" in o
    for tpl, own in (("settings", "settings.js"), ("overview", "overview.js")):
        html = (ROOT / "app" / "templates" / "manager" / (tpl + ".html")).read_text()
        assert html.index("js/manager/backup.js") < html.index("js/manager/" + own)


def test_timeline_shows_upcoming_steps():
    js = (JS / "timeline.js").read_text()
    assert "Upcoming steps" in js and "tasks?status=open" in js and "reminders?status=pending" in js


def test_locked_checklist_steps_explain_themselves():
    js = (JS / "checklist.js").read_text()
    assert "Ticks by itself" in js and "title=" in js


def test_palette_has_manager_entries(app):  # noqa: F811
    html = app.test_client().get("/", base_url="https://localhost").get_data(as_text=True)
    for pid in ("pal-manager", "pal-vault", "pal-compare", "pal-alerts"):
        assert re.search(r'id="%s"' % pid, html)
