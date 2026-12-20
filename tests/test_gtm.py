"""Google Tag Manager integration: the container ID reaches every public page as a switch only; the script itself
is loaded by site.js after the visitor allows analytics (see tests/test_consent.py for the browser behaviour)."""
import re

import pytest

from app import create_app

GTM = "GTM-PD6ZQF8P"

STATIC_PAGES = ["/", "/scholarships", "/jobs", "/internships", "/guides", "/deadlines",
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


def test_every_public_html_page_carries_the_gtm_switch_but_no_loader(client):
    checked = 0
    for url in public_urls(client):
        r = client.get(url)
        if "text/html" not in r.content_type:
            continue
        html = r.get_data(as_text=True)
        assert "googletagmanager.com" not in html, url             # no loader, no noscript iframe: nothing starts before consent
        assert html.count(GTM) == 1 and f'data-gtm="{GTM}"' in html, url
        assert html.count("data-cookie-bar") == 1, url
        checked += 1
    assert checked > 10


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
    assert 'data-ga=""' in html          # site.js will not add its own GA loader next to Tag Manager
    assert "G-ABCDEF1234" not in html


def test_csp_allows_the_tag_manager_host_only_for_after_consent(client):
    csp = client.get("/").headers["Content-Security-Policy"]
    script = csp.split("script-src")[1].split(";")[0]
    assert "https://www.googletagmanager.com" in script            # site.js adds the script once the visitor opts in
    assert "'unsafe-inline'" not in script and "'nonce-" not in csp
    assert "frame-src 'none'" in csp                                # the <noscript> iframe is gone


def test_admin_pages_do_not_load_gtm(client):
    html = client.get("/admin/login").get_data(as_text=True)
    assert "googletagmanager" not in html


def test_gtm_can_be_switched_off_and_bad_ids_are_ignored(tmp_path, monkeypatch):
    for value in ("", "GTM-<script>alert(1)</script>", "UA-123"):
        c = make_app(tmp_path, monkeypatch, gtm=value).test_client()
        r = c.get("/")
        html = r.get_data(as_text=True)
        assert "googletagmanager" not in html and 'data-gtm=""' in html
        # the Monetag ad network always needs the advertising choice, so the banner is shown, but it offers no analytics category
        assert 'data-consent-category="analytics"' not in html
        assert "googletagmanager" not in r.headers["Content-Security-Policy"]
