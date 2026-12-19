"""A Back button on every page: the public top bar (not the home page) and every Scholar Manager page."""
import pytest

from app import create_app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "t")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    a = create_app({"TESTING": True})
    a.test_cli_runner().invoke(args=["seed"])
    return a.test_client()


@pytest.mark.parametrize("path", ["/scholarships", "/jobs", "/internships", "/about", "/countries", "/scholarship-matcher", "/cv-builder"])
def test_public_pages_have_a_back_button(client, path):
    html = client.get(path).get_data(as_text=True)
    assert "data-back " in html and "js/back.js" in html


def test_home_page_has_no_back_button(client):
    assert "data-back " not in client.get("/").get_data(as_text=True)


@pytest.mark.parametrize("path", ["", "opportunities", "eligibility", "documents", "checklist", "reminders", "timeline", "assistant", "settings"])
def test_every_manager_page_has_a_back_button(client, path):
    r = client.get(f"/scholar-manager/{path}".rstrip("/"))
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "data-back " in html and "js/back.js" in html


def test_back_script_only_follows_history_on_this_site_and_has_a_fallback():
    from pathlib import Path
    js = Path("app/static/js/back.js").read_text()
    assert "location.origin" in js and "history.back()" in js and "data-back-fallback" in js and "innerHTML" not in js
