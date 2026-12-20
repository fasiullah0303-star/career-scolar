"""Monetag: the verification file at /sw.js and the three tags (Push, In-Page Push, Vignette) in <head>, page-limited."""
import os
import re

from app import create_app


def test_sw_js_is_public_exact_and_has_its_own_csp():
    app = create_app()
    src = os.path.join(app.root_path, "verification", "sw.js")
    r = app.test_client().get("/sw.js")
    assert r.status_code == 200
    assert r.data == open(src, "rb").read()
    assert b'"zoneId": 12532599' in r.data and b"5gvci.com" in r.data
    assert r.mimetype == "application/javascript"
    assert "https://5gvci.com" in r.headers["Content-Security-Policy"]


def _head(html):
    return html.split("</head>")[0]


def test_head_has_the_three_monetag_tags_as_real_scripts_and_no_onclick_or_multitag():
    c = create_app().test_client()
    full = _head(c.get("/scholarships").get_data(as_text=True))
    assert '<script src="https://5gvci.com/act/files/tag.min.js?z=12532599" data-cfasync="false" async></script>' in full
    assert "s.dataset.zone='12533756',s.src='https://nap5k.com/tag.min.js'" in full
    assert "s.dataset.zone='12533595',s.src='https://n6wxm.com/vignette.min.js'" in full
    assert full.index("<script") < full.index("<meta charset")          # directly after <head>, as Monetag asks
    light = _head(c.get("/countries").get_data(as_text=True))
    assert "12533595" in _head(c.get("/").get_data(as_text=True))      # home carries all three: Monetag's installation check reads it
    assert "12532599" in light and "12533756" in light and "12533595" not in light
    for path in ("/", "/scholarships", "/guides", "/about", "/cv-builder"):
        html = c.get(path).get_data(as_text=True)
        for gone in ("12533123", "12533355", "12533356", "12533357", "12533358", "325929", "al5sm.com", "quge5.com"):
            assert gone not in html, (path, gone)


def test_no_monetag_tag_on_pages_with_apply_buttons_search_tools_and_legal_pages():
    c = create_app().test_client()
    for path in ("/about", "/contact", "/privacy", "/terms", "/cv-builder", "/scholarship-matcher", "/saved", "/search?q=x", "/no-such-page"):
        html = c.get(path).get_data(as_text=True)
        for host in ("5gvci.com", "nap5k.com", "n6wxm.com"):
            assert host not in html, (path, host)


def test_listing_and_job_detail_pages_never_get_ads():
    c = create_app().test_client()
    for path in ("/scholarships", "/jobs"):
        html = c.get(path).get_data(as_text=True)
        link = re.search(r'href="(/(?:scholarships|jobs|internships)/[a-z0-9-]+)"', html)
        assert link, path
        detail = c.get(link.group(1)).get_data(as_text=True)
        for host in ("5gvci.com", "nap5k.com", "n6wxm.com"):
            assert host not in detail, (link.group(1), host)


def test_csp_has_only_the_monetag_hosts_in_use_and_no_unsafe_inline():
    csp = create_app().test_client().get("/").headers["Content-Security-Policy"]
    script = [d for d in csp.split("; ") if d.startswith("script-src")][0]
    connect = [d for d in csp.split("; ") if d.startswith("connect-src")][0]
    for host in ("5gvci.com", "nap5k.com", "n6wxm.com"):
        assert "https://" + host in script, host
    for host in ("5gvci.com", "my.rtmark.net", "jhnwr.com", "ldrws.com"):
        assert "https://" + host in connect, host
    for gone in ("al5sm.com", "255md.com", "quge5.com", "6opo.com", "auqot.com", "ekhay.com", "b3mny.com", "3nbf4.com", "jmosl.com", "094kk.com"):
        assert gone not in csp, gone
    assert "'unsafe-inline'" not in script and "'unsafe-eval'" not in script
    for h in ("4XDQ/dkjmbYMxaoTAIfUFfctTeVG4Et16XCQndLzKHk=", "lv/0/4s/WFkzI+T0veRngjVUAIyEHKJweA9q+IUV7DQ="):
        assert "'sha256-" + h + "'" in script, h


def test_snippet_hashes_match_the_snippets_in_the_page():
    import base64, hashlib
    html = create_app().test_client().get("/scholarships").get_data(as_text=True)
    csp = create_app().test_client().get("/scholarships").headers["Content-Security-Policy"]
    inline = [m for m in re.findall(r"<script>(.*?)</script>", _head(html), re.S) if "dataset.zone" in m]
    assert len(inline) == 2
    for code in inline:
        assert "'sha256-" + base64.b64encode(hashlib.sha256(code.encode()).digest()).decode() + "'" in csp


def test_cookie_and_privacy_pages_say_monetag_is_not_controlled_by_the_banner():
    c = create_app().test_client()
    for path in ("/cookies", "/privacy"):
        text = c.get(path).get_data(as_text=True)
        assert "Monetag" in text and "monetag.com/opt-out" in text, path
