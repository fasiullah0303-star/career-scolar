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


TAG = 'src="https://5gvci.com/act/files/tag.min.js?z=12532599"'


def test_zone_in_verification_file_matches_the_tag():
    app = create_app()
    assert b'"zoneId": 12532599' in app.test_client().get("/sw.js").data


def test_in_page_push_tag_is_first_in_head_and_present_once_on_public_pages():
    c = create_app().test_client()
    for path in ("/", "/scholarships", "/guides", "/about", "/cv-builder"):
        html = c.get(path).get_data(as_text=True)
        assert html.count("5gvci.com/act/files/tag.min.js") == 1, path
        assert html.index("<head>") < html.index(TAG) < html.index("<meta charset")


def test_tag_is_not_on_admin_login_and_csp_allows_only_the_monetag_host():
    c = create_app().test_client()
    assert "5gvci.com" not in c.get("/admin/login").get_data(as_text=True)
    csp = c.get("/").headers["Content-Security-Policy"]
    assert "script-src 'self'" in csp and "https://5gvci.com" in csp
    assert "unsafe-eval" not in csp
