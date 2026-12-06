"""Google Tag Manager integration: one loader, one noscript, every public page, CSP-safe."""
import re

import pytest

from app import create_app

GTM = "GTM-PD6ZQF8P"
HEAD_RE = re.compile(r"googletagmanager\.com/gtm\.js\?id=")
NS_RE = re.compile(r"googletagmanager\.com/ns\.html\?id=")

STATIC_PAGES = ["/", "/scholarships", "/jobs", "/research-internships", "/guides", "/deadlines",
                "/cv-builder", "/countries", "/saved", "/contact", "/about", "/faq", "/privacy",
                "/terms", "/cookies", "/disclaimer", "/editorial-policy", "/copyright", "/photo-credits",
                "/this-page-does-not-exist"]


def make_app(tmp_path, monkeypatch, gtm=None):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    if gtm is None:
        monkeypatch.delenv("GTM_ID", raising=False)
    else:
        monkeypatch.setenv("GTM_ID", gtm)
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    return app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    return make_app(tmp_path, monkeypatch).test_client()


def public_urls(client):
    urls = set(STATIC_PAGES)
    sitemap = client.get("/sitemap.xml").get_data(as_text=True)
    for loc in re.findall(r"<loc>https://example\.org(/[^<]*)</loc>", sitemap):
        urls.add(loc)
    return sorted(urls)


def test_every_public_html_page_has_exactly_one_loader_and_noscript(client):
    checked = 0
    for url in public_urls(client):
        r = client.get(url)
        if "text/html" not in r.content_type:
            continue
        html = r.get_data(as_text=True)
        assert len(HEAD_RE.findall(html)) == 1, url
        assert len(NS_RE.findall(html)) == 1, url
        assert html.count(GTM) == 2, url
        checked += 1
    assert checked > 10


def test_loader_is_in_head_and_noscript_is_first_thing_in_body(client):
    html = client.get("/").get_data(as_text=True)
    head = html[html.index("<head>"):html.index("</head>")]
    assert HEAD_RE.search(head) and not NS_RE.search(head)
    body_open = re.search(r"<body[^>]*>", html)
    after = html[body_open.end():].lstrip()
    after = re.sub(r"^<!--.*?-->\s*", "", after, flags=re.S)
    assert after.startswith("<noscript><iframe src=\"https://www.googletagmanager.com/ns.html?id=" + GTM)


def test_seo_tags_are_untouched(client):
    html = client.get("/").get_data(as_text=True)
    for needle in ('<link rel="canonical"', '<meta name="description"', 'property="og:title"', "<title>"):
        assert needle in html


def test_no_separate_analytics_script_even_if_ga_id_is_set(tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch)
    from app.db import connect
    conn = connect(app.config["DATABASE"])
    conn.execute("UPDATE settings SET value = 'G-ABCDEF1234' WHERE key = 'ga_measurement_id'")
    conn.commit(); conn.close()
    html = app.test_client().get("/").get_data(as_text=True)
    assert "gtag/js" not in html
    assert 'data-ga=""' in html          # site.js will not add its own GA loader
    assert "G-ABCDEF1234" not in html


def test_csp_allows_the_loader_and_iframe_with_a_matching_nonce(client):
    r = client.get("/")
    csp = r.headers["Content-Security-Policy"]
    nonce = re.search(r'<script nonce="([^"]+)">\(function\(w,d,s,l,i\)', r.get_data(as_text=True)).group(1)
    assert "'nonce-%s'" % nonce in csp
    assert "'unsafe-inline'" not in csp.split("script-src")[1].split(";")[0]
    assert "frame-src https://www.googletagmanager.com" in csp
    assert "https://www.googletagmanager.com" in csp.split("script-src")[1].split(";")[0]
    # a fresh nonce on every request
    again = client.get("/").headers["Content-Security-Policy"]
    assert again != csp


def test_admin_pages_do_not_load_gtm(client):
    html = client.get("/admin/login").get_data(as_text=True)
    assert "googletagmanager" not in html


def test_gtm_can_be_switched_off_and_bad_ids_are_ignored(tmp_path, monkeypatch):
    for value in ("", "GTM-<script>alert(1)</script>", "UA-123"):
        c = make_app(tmp_path / ("x%d" % abs(hash(value))) if False else tmp_path, monkeypatch, gtm=value).test_client()
        r = c.get("/")
        assert "googletagmanager" not in r.get_data(as_text=True)
        assert "googletagmanager" not in r.headers["Content-Security-Policy"]
