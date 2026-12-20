import os

from app import create_app


def test_monetag_file_is_public_and_byte_exact():
    app = create_app()
    src = os.path.join(app.root_path, "verification", "sw.js")
    r = app.test_client().get("/sw.js")
    assert r.status_code == 200
    assert r.data == open(src, "rb").read()
    assert b"3nbf4.com" in r.data
    assert r.mimetype == "application/javascript"
    assert "https://3nbf4.com" in r.headers["Content-Security-Policy"]


TAG = 'src="https://quge5.com/88/tag.min.js"'


def test_zone_in_verification_file_matches_the_tag():
    app = create_app()
    assert b'"zoneId": 12533358' in app.test_client().get("/sw.js").data


def test_in_page_push_tag_is_first_in_head_and_present_once_on_public_pages():
    c = create_app().test_client()
    for path in ("/", "/scholarships", "/guides", "/about", "/cv-builder"):
        html = c.get(path).get_data(as_text=True)
        assert html.count("quge5.com/88/tag.min.js") == 1, path
        assert html.index("<head>") < html.index(TAG) < html.index("<meta charset")


def test_tag_is_not_on_admin_login_and_csp_allows_only_the_monetag_host():
    c = create_app().test_client()
    assert "quge5.com" not in c.get("/admin/login").get_data(as_text=True)
    csp = c.get("/").headers["Content-Security-Policy"]
    assert "script-src 'self'" in csp and "https://quge5.com" in csp
    assert "unsafe-eval" not in csp


def test_monetag_csp_allows_one_exact_inline_script_and_never_unsafe_inline_scripts():
    csp = create_app().test_client().get("/").headers["Content-Security-Policy"]
    script = [d for d in csp.split("; ") if d.startswith("script-src")][0]
    assert "'sha256-qZXLOaBiOd3D4Ypi84lO7EtsJFzqaGjAIHGiXgA/hDM='" in script
    assert "'unsafe-inline'" not in script and "'unsafe-eval'" not in script and "https:" not in script.split()
    connect = [d for d in csp.split("; ") if d.startswith("connect-src")][0]
    assert "https://my.rtmark.net" in connect and "https://quge5.com" in connect


def test_onclick_snippet_is_present_once_and_its_hash_matches():
    import base64, hashlib, re
    c = create_app().test_client()
    html = c.get("/").get_data(as_text=True)
    snippets = re.findall(r"<script>(\(function\(s\)\{s\.dataset\.zone='12533123'.*?)</script>", html)
    assert len(snippets) == 1
    h = "'sha256-" + base64.b64encode(hashlib.sha256(snippets[0].encode()).digest()).decode() + "'"
    csp = c.get("/").headers["Content-Security-Policy"]
    assert h in csp and "https://al5sm.com" in csp and "https://255md.com" in csp
    assert "'unsafe-inline'" not in [d for d in csp.split("; ") if d.startswith("script-src")][0]


def test_vignette_snippet_is_present_once_and_its_hash_matches():
    import base64, hashlib, re
    c = create_app().test_client()
    html = c.get("/").get_data(as_text=True)
    snippets = re.findall(r"<script>(\(function\(s\)\{s\.dataset\.zone='12533595'.*?)</script>", html)
    assert len(snippets) == 1
    h = "'sha256-" + base64.b64encode(hashlib.sha256(snippets[0].encode()).digest()).decode() + "'"
    csp = c.get("/").headers["Content-Security-Policy"]
    assert h in csp and "https://n6wxm.com" in csp and "https://ldrws.com" in csp
    assert "'unsafe-inline'" not in [d for d in csp.split("; ") if d.startswith("script-src")][0]


def test_multitag_is_present_once_and_the_csp_stays_free_of_unsafe_inline():
    c = create_app().test_client()
    html = c.get("/").get_data(as_text=True)
    assert html.count("quge5.com/88/tag.min.js") == 1
    csp = c.get("/").headers["Content-Security-Policy"]
    script = [d for d in csp.split("; ") if d.startswith("script-src")][0]
    assert "https://quge5.com" in script and "'unsafe-inline'" not in script and "'unsafe-eval'" not in script


def test_the_standalone_push_tag_is_gone_and_5gvci_is_not_allowed_anywhere():
    c = create_app().test_client()
    assert "5gvci.com" not in c.get("/").get_data(as_text=True)
    assert "5gvci.com" not in c.get("/").headers["Content-Security-Policy"]
    assert "5gvci.com" not in c.get("/sw.js").headers["Content-Security-Policy"]


def test_inpage_push_snippet_is_present_once_and_its_hash_matches():
    import base64, hashlib, re
    c = create_app().test_client()
    html = c.get("/").get_data(as_text=True)
    snippets = re.findall(r"<script>(\(function\(s\)\{s\.dataset\.zone='12533756'.*?)</script>", html)
    assert len(snippets) == 1
    h = "'sha256-" + base64.b64encode(hashlib.sha256(snippets[0].encode()).digest()).decode() + "'"
    csp = c.get("/").headers["Content-Security-Policy"]
    assert h in csp and "https://nap5k.com" in csp and "https://jhnwr.com" in csp
    assert "'unsafe-inline'" not in [d for d in csp.split("; ") if d.startswith("script-src")][0]
