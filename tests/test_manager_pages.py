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
    assert "Disallow: /scholar-manager" in txt and "Disallow: /account/" in txt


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


def test_backup_archives_manager_files_and_restore_is_safe(app, tmp_path):
    import tarfile

    from app.manager import documents as D
    c = Client(app)
    c.signup()
    r = c.c.post("/scholar-manager/api/documents", data={"title": "CV", "category": "cv", "file": (__import__("io").BytesIO(b"%PDF-1.4\n%%EOF\n"), "cv.pdf")},
                 headers=c.h(), content_type="multipart/form-data")
    assert r.status_code == 201
    runner = app.test_cli_runner()
    out = runner.invoke(args=["backup"]).output
    assert "Scholar Manager files archived to" in out
    archive = next(__import__("pathlib").Path(app.config["BACKUP_DIR"]).glob("manager_files-*.tar.gz"))
    with tarfile.open(archive) as t:
        names = [m.name for m in t.getmembers() if m.isfile()]
    assert len(names) == 1 and names[0].count("/") == 2
    # restore into an empty folder works; a second restore never overwrites; a crafted archive cannot write outside the folder
    with app.app_context():
        root = D.storage_root()
    import shutil
    shutil.rmtree(root)
    assert "Restored 1 file" in runner.invoke(args=["manager-restore-files", str(archive)]).output
    assert "Restored 0 file" in runner.invoke(args=["manager-restore-files", str(archive)]).output
    evil = tmp_path / "evil.tar.gz"
    with tarfile.open(evil, "w:gz") as t:
        data = tmp_path / "x"
        data.write_bytes(b"x")
        t.add(str(data), arcname="manager_files/../../escape")
        t.add(str(data), arcname="manager_files/1/notahexkey")
    assert "Restored 0 file" in runner.invoke(args=["manager-restore-files", str(evil)]).output


# ---- upload security review

def _pdf(n):
    return b"%PDF-1.4\n" + b"0" * n + b"\n%%EOF\n"


def test_realistic_sized_upload_is_accepted(app):
    c = Client(app)
    c.signup()
    r = c.upload(content=_pdf(2 * 1024 * 1024), name="transcript.pdf")
    assert r.status_code == 201, r.get_data(as_text=True)[:200]


def test_oversized_and_hostile_uploads_are_refused(app, tmp_path):
    c = Client(app)
    c.signup()
    assert c.upload(content=_pdf(6 * 1024 * 1024), name="big.pdf").status_code in (400, 413)
    assert c.upload(content=b"<html><script>alert(1)</script></html>", name="x.pdf").status_code == 400
    assert c.upload(content=b"<svg xmlns='http://www.w3.org/2000/svg'><script>1</script></svg>", name="x.svg").status_code == 400
    assert c.upload(content=_pdf(10), name="x.html").status_code == 400
    assert c.upload(content=_pdf(10), name="cv.pdf.exe").status_code == 400
    # a zip that is not a Word file is refused, and a Word-shaped zip is only ever stored, never unpacked
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("evil.txt", "x")
    assert c.upload(content=buf.getvalue(), name="a.docx").status_code == 400
    # traversal and odd names only ever become a safe display name; the stored name is a random key
    r = c.upload(content=_pdf(10), name="../../etc/passwd\x00.pdf")
    if r.status_code == 201:
        docs = c.get("/scholar-manager/api/documents").get_json()["documents"]
        assert "/" not in docs[0]["file_name"] and ".." not in docs[0]["file_name"]
    stored = [p for p in (tmp_path / "files").rglob("*") if p.is_file()]
    assert all(len(p.name) == 32 for p in stored)


def test_uploads_need_login_and_csrf(app):
    anon = Client(app)
    assert anon.upload().status_code == 401
    c = Client(app)
    c.signup()
    r = c.c.post("/scholar-manager/api/documents", data={"file": (__import__("io").BytesIO(_pdf(10)), "cv.pdf"), "title": "t", "category": "cv"},
                 content_type="multipart/form-data")           # no CSRF token
    assert r.status_code == 400


def test_foreign_documents_cannot_be_read_changed_or_attached(app):
    a, b = Client(app), Client(app)
    a.signup("a@example.org")
    doc = a.upload().get_json()["id"]
    b.signup("b@example.org")
    base = "/scholar-manager/api"
    assert b.get(f"{base}/documents/{doc}/file").status_code == 404
    assert b.get(f"{base}/documents/{doc}/versions").status_code == 404
    assert b.patch(f"{base}/documents/{doc}", {"title": "x"}).status_code == 404
    assert b.delete(f"{base}/documents/{doc}?confirm=yes").status_code == 404
    assert b.upload(f"{base}/documents/{doc}/versions").status_code == 404
    # Bob cannot attach Alice's document to his own opportunity
    oid = b.post(f"{base}/opportunities", {"title": "B opp", "required_documents": ["cv"]}).get_json()["id"]
    rid = b.get(f"{base}/opportunities/{oid}").get_json()["required_documents"][0]["id"]
    assert b.patch(f"{base}/required-documents/{rid}", {"document_id": doc}).status_code == 404
    assert a.get(f"{base}/documents/{doc}/file").status_code == 200       # still intact for the owner
