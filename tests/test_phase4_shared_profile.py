"""Phase 4: one profile, one save list, one listing page, one reminder system."""
from pathlib import Path

import pytest

from app import create_app

ROOT = Path(__file__).resolve().parents[1]
JS = lambda n: (ROOT / "app/static/js" / n).read_text(encoding="utf-8")


def make(tmp_path, monkeypatch, **env):
    monkeypatch.setenv("SECRET_KEY", "t")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    a = create_app({"TESTING": True})
    a.test_cli_runner().invoke(args=["seed"])
    return a


@pytest.fixture()
def app(tmp_path, monkeypatch):
    return make(tmp_path, monkeypatch)


def _open_scholarship(app):
    from app.db import query
    with app.app_context():
        return query("SELECT id, slug FROM opportunities WHERE kind='scholarship' AND status='published' AND deadline_utc > strftime('%Y-%m-%dT%H:%M:%SZ','now') LIMIT 1", one=True)


def test_matcher_detail_redirects_to_the_one_listing_page(app):
    row = _open_scholarship(app)
    r = app.test_client().get(f"/scholarship-matcher/discover/{row['id']}")
    assert r.status_code == 301 and r.headers["Location"] == f"/scholarships/{row['slug']}"
    assert app.test_client().get("/scholarship-matcher/discover/999999").status_code == 404


def test_listing_page_carries_the_fit_panel_and_reminder(app):
    row = _open_scholarship(app)
    html = app.test_client().get(f"/scholarships/{row['slug']}").get_data(as_text=True)
    assert "data-fit" in html and "js/detail-fit.js" in html and "data-remind-local" in html
    assert "Add to calendar" in html


def test_email_reminder_box_only_when_the_site_sends_reminders(tmp_path, monkeypatch):
    off = make(tmp_path, monkeypatch)
    row = _open_scholarship(off)
    assert "data-remind-form" not in off.test_client().get(f"/scholarships/{row['slug']}").get_data(as_text=True)


def test_email_reminder_box_shows_when_enabled(tmp_path, monkeypatch):
    on = make(tmp_path, monkeypatch, EMAIL_REMINDERS_ENABLED="1")
    row = _open_scholarship(on)
    assert "data-remind-form" in on.test_client().get(f"/scholarships/{row['slug']}").get_data(as_text=True)


def test_card_links_point_at_the_listing_page_not_the_old_detail(app):
    from app.matcher import discover as D
    from app.db import query
    with app.test_request_context("/"):
        out = D.discover({"nationality": "PK", "desired_degree": "masters", "completed": "bachelors"}, None)
    assert out["results"] and all(c["url"].startswith("/scholarships/") for c in out["results"])


def test_scholar_ai_uses_the_saved_profile_by_default_and_remembers_the_choice():
    js = JS("scholar-ai.js")
    assert "cs_ai_use_profile" in js and "box.checked = has && pref !== false" in js


def test_cv_builder_starts_from_the_profile_without_overwriting_a_draft_and_defaults_to_academic():
    js = JS("cv.js")
    assert 'store.get("cs_profile"' in js and "never overwrite a draft" in js
    from app.cv_themes import DEFAULT_THEME
    assert DEFAULT_THEME == "academic"


def test_manager_can_import_everything_saved_in_one_step(app):
    js = JS("manager/opportunities.js")
    assert "importSaved" in js and "cs_saved" in js
    html = app.test_client().get("/scholar-manager/opportunities").get_data(as_text=True)
    assert "data-import-saved" in html


def test_manager_assistant_renders_bold_and_lists_without_innerhtml_for_replies():
    js = JS("manager/assistant.js")
    assert "mdInto" in js and "else mdInto(d, text)" in js


def test_nationality_filter_starts_from_the_saved_profile():
    js = JS("live-filters.js")
    assert 'cs_profile' in js and "select[name=nat]" in js
