"""Scholar Manager pages: they render for a signed-in student, are private, and follow the site's strict CSP rules (no inline scripts or styles)."""
import re
from pathlib import Path

import pytest

from tests.test_manager_api import Client, app  # noqa: F401  (the fixture and the HTTPS client that keeps the CSRF token)

PAGES = ["", "/opportunities", "/eligibility", "/documents", "/checklist", "/reminders", "/timeline", "/assistant", "/settings"]
TEMPLATES = Path(__file__).resolve().parent.parent / "app" / "templates" / "manager"
SCRIPTS = Path(__file__).resolve().parent.parent / "app" / "static" / "js" / "manager"


@pytest.fixture()
def cl(app):
    c = Client(app)
    c.signup()
    return c


@pytest.mark.parametrize("path", PAGES)
def test_page_renders_private(cl, path):
    r = cl.c.get("/scholar-manager" + path)
    assert r.status_code == 200
    assert "no-store" in r.headers["Cache-Control"]
    assert "noindex" in r.headers["X-Robots-Tag"]
    assert "Premium Tool" in r.get_data(as_text=True)


@pytest.mark.parametrize("path", PAGES)
def test_pages_need_login(app, path):
    r = Client(app).c.get("/scholar-manager" + path)
    assert r.status_code == 302 and "/account/login" in r.headers["Location"]


def test_opportunity_page_owner_only(app):
    a, b = Client(app), Client(app)
    a.signup("a@example.org")
    oid = a.post("/scholar-manager/api/opportunities", {"title": "Mine"}).get_json()["id"]
    assert a.c.get(f"/scholar-manager/opportunities/{oid}").status_code == 200
    b.signup("b@example.org")
    assert b.c.get(f"/scholar-manager/opportunities/{oid}").status_code == 404


def test_robots_hides_manager(cl):
    txt = cl.c.get("/robots.txt").get_data(as_text=True)
    assert "Disallow: /scholar-manager" in txt and "Disallow: /account" in txt


def test_templates_have_no_inline_script_or_style():
    for f in TEMPLATES.glob("*.html"):
        html = f.read_text()
        assert not re.search(r"\sstyle\s*=", html), f"inline style attribute in {f.name}"
        for m in re.finditer(r"<script\b([^>]*)>", html):
            assert "src=" in m.group(1) or "application/json" in m.group(1), f"inline script in {f.name}"


def test_scripts_never_write_style_attributes():
    for f in SCRIPTS.glob("*.js"):
        js = f.read_text()
        assert not re.search(r"""style\s*=\s*\\?["']""", js), f"inline style markup in {f.name}"
