import os

from app import create_app


def test_monetag_file_is_public_and_byte_exact():
    app = create_app()
    src = os.path.join(app.root_path, "verification", "sw.js")
    r = app.test_client().get("/sw.js")
    assert r.status_code == 200
    assert r.data == open(src, "rb").read()
    assert b"5gvci.com" in r.data
    assert r.mimetype == "application/javascript"
    assert "https://5gvci.com" in r.headers["Content-Security-Policy"]


def test_other_pages_keep_their_normal_csp():
    r = create_app().test_client().get("/")
    assert "5gvci.com" not in r.headers["Content-Security-Policy"]
