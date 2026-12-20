"""Monetag: the verification file at /sw.js, and the consent-gated, page-limited loader (static/js/monetag.js)."""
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


def test_monetag_tags_are_only_text_in_a_comment_and_never_run_from_the_page():
    c = create_app().test_client()
    for path in ("/", "/scholarships", "/guides", "/about", "/cv-builder"):
        html = c.get(path).get_data(as_text=True)
        comment = re.search(r"<!-- Monetag zones.*?-->", html, re.S).group(0)
        for zone in ("12532599", "12533756", "12533595"):
            assert zone in comment, (path, zone)
        outside = html.replace(comment, "")
        for host in ("5gvci.com", "nap5k.com", "n6wxm.com", "al5sm.com", "quge5.com", "dataset.zone"):
            assert host not in outside, (path, host)
        for gone in ("12533123", "12533355", "325929"):
            assert gone not in html, (path, gone)
        assert html.count("/static/js/monetag.js") == 1


def test_pages_say_which_formats_they_may_get():
    c = create_app().test_client()
    level = lambda p: re.search(r'data-adnet="(\w+)"', c.get(p).get_data(as_text=True)).group(1)
    for p in ("/scholarships", "/jobs", "/internships", "/guides", "/opportunities-in/japan", "/scholarships-for-pakistani-students"):
        assert level(p) == "full", p
    assert level("/") == "light"
    for p in ("/about", "/contact", "/privacy", "/terms", "/cv-builder", "/scholarship-matcher", "/saved", "/search?q=x"):
        assert level(p) == "none", p


def test_listing_and_job_detail_pages_never_get_ads():
    c = create_app().test_client()
    for path in ("/scholarships", "/jobs"):
        html = c.get(path).get_data(as_text=True)
        link = re.search(r'href="(/(?:scholarships|jobs|internships)/[a-z0-9-]+)"', html)
        assert link, path
        detail = c.get(link.group(1)).get_data(as_text=True)
        assert 'data-adnet="none"' in detail, link.group(1)


def test_loader_has_the_expected_zones_and_limits():
    js = open(os.path.join(create_app().root_path, "static", "js", "monetag.js")).read()
    for needle in ("12532599", "12533756", "12533595", "everyHours: 6"):
        assert needle in js, needle
    # OnClick (pop-under) is switched off, and so is the Multitag
    code = re.sub(r"/\*.*?\*/", "", js, flags=re.S)            # ignore the explanatory comment at the top
    for gone in ("al5sm.com", "ZONES.onclick", 'due("onclick"', "325929", "12533358", "12533355", "12533356", "12533357"):
        assert gone not in code, gone
    assert "return false; }" in js.split("function due")[1].split("function add")[0]   # storage failure: do not start the format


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


def test_the_cookie_banner_offers_advertising_and_names_monetag():
    html = create_app().test_client().get("/").get_data(as_text=True)
    assert 'data-consent-category="ads"' in html and "Monetag" in html
