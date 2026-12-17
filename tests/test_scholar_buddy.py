"""Scholar Buddy: the floating companion. It only links to the existing Scholar AI page; it has no AI backend of its own."""
import re
from pathlib import Path

import pytest

from app import create_app

ROOT = Path(__file__).resolve().parents[1]
JS = (ROOT / "app/static/js/scholar-buddy.js").read_text(encoding="utf-8")
CSS = (ROOT / "app/static/css/scholar-buddy.css").read_text(encoding="utf-8")
TPL = (ROOT / "app/templates/_buddy.html").read_text(encoding="utf-8")


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    return app.test_client()


def test_buddy_is_on_public_pages_and_links_to_scholar_ai(client):
    for path in ("/", "/scholarship-matcher", "/scholarship-matcher/discover", "/scholarships", "/jobs"):
        html = client.get(path).get_data(as_text=True)
        assert "data-sb" in html and 'href="/scholarship-matcher/assistant"' in html, path
        assert "css/scholar-buddy.css" in html and "js/scholar-buddy.js" in html, path


def test_scholar_ai_page_has_no_second_buddy(client):
    html = client.get("/scholarship-matcher/assistant").get_data(as_text=True)
    assert "data-sb" not in html and "scholar-buddy" not in html and "data-ai" in html


def test_buddy_has_no_ai_backend_and_no_unsafe_patterns():
    assert not re.search(r"fetch\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource", JS), "the buddy must not call any service"
    assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(|new Function", JS)
    assert "http://" not in JS and "https://" not in JS and "groq" not in JS.lower() and "openrouter" not in JS.lower()
    assert "textContent" in JS


def test_buddy_storage_and_accessibility():
    keys = set(re.findall(r'localStorage\.(?:get|set|remove)Item\(\s*(\w+|"[^"]+")', JS))
    assert 'KEY = "cs_buddy"' in JS and 'SEEN = "cs_buddy_seen"' in JS and "cs_profile" not in JS
    assert "prefers-reduced-motion" in JS and "prefers-reduced-motion" in CSS
    assert "aria-label" in TPL and "data-sb-min" in TPL and "data-sb-restore" in TPL
    assert "style=" not in TPL, "inline styles are blocked by the site's content security policy"
    assert "touch-action: none" in CSS and "@media print" in CSS
    assert all(c in (CSS + TPL).lower() for c in ("#080f24", "#2563eb", "#22d3ee", "#8b5cf6", "#f8fafc"))
    assert not re.search(r"#(?:ff|f[0-9a-f]|e[0-9a-f])[0-9a-f]{4}\b|#d8ad48|#1456d9", (CSS + TPL).lower().replace("#f8fafc", ""))


def test_cookie_banner_stays_above_the_buddy():
    z = lambda text, sel: int(re.search(re.escape(sel) + r"[^}]*z-index:\s*(\d+)", text).group(1))
    site = (ROOT / "app/static/css/site.css").read_text(encoding="utf-8")
    assert z(site, ".cookie-bar {") > z(CSS, ".sb {")


def test_buddy_is_removed_by_delete_my_data():
    assert '"cs_buddy"' in (ROOT / "app/static/js/discover.js").read_text(encoding="utf-8")
