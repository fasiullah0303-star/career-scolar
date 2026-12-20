"""Cookie consent: nothing from Google is requested or stored until the visitor allows it.

Part 1 renders the pages and checks what the server sends. Part 2 drives a real browser (Playwright, skipped when it
is not installed) against a local copy of the site, with every Google host stubbed, and checks what the page does.
"""
import json
import re
import threading
import time

import pytest

from app import create_app

GTM = "GTM-PD6ZQF8P"
GOOGLE_HOSTS = ("googletagmanager.com", "google-analytics.com", "googlesyndication.com", "doubleclick.net")
PAGES = ["/", "/scholarships", "/jobs", "/internships", "/guides", "/deadlines", "/countries", "/about", "/privacy",
         "/cookies", "/contact", "/saved", "/faq", "/cv-builder", "/this-page-does-not-exist"]


def make_app(tmp_path, monkeypatch, gtm=None, ga="", adsense=""):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    if gtm is None:
        monkeypatch.delenv("GTM_ID", raising=False)
    else:
        monkeypatch.setenv("GTM_ID", gtm)
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    if ga or adsense:
        from app.db import connect
        conn = connect(app.config["DATABASE"])
        if ga:
            conn.execute("UPDATE settings SET value = ? WHERE key = 'ga_measurement_id'", (ga,))
        if adsense:
            conn.execute("UPDATE settings SET value = ? WHERE key = 'adsense_publisher_id'", (adsense,))
        conn.commit()
        conn.close()
    return app


@pytest.fixture(scope="module")
def app(tmp_path_factory):
    mp = pytest.MonkeyPatch()
    try:
        yield make_app(tmp_path_factory.mktemp("consent"), mp)
    finally:
        mp.undo()


# ------------------------------------------------------------------ part 1: what the server sends

def external_script_srcs(html):
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)       # text inside an HTML comment (the Monetag zone list in base.html) is never executed
    return re.findall(r'<script[^>]*\ssrc="(https?://[^"]+)"', html)


def test_no_page_carries_google_code_before_consent(app):
    c = app.test_client()
    for path in PAGES:
        html = c.get(path).get_data(as_text=True)
        assert "gtm.js" not in html, path
        assert "ns.html" not in html, path                       # no <noscript><iframe> that would load GTM without JavaScript
        assert "gtag/js" not in html, path
        assert "adsbygoogle.js" not in html, path
        assert external_script_srcs(html) == [], path
        assert "<noscript><iframe" not in html, path
        # the Google Tag Manager ID is only the switch the consent script reads, once, on <body>
        assert html.count(GTM) == 1 and f'data-gtm="{GTM}"' in html, path


def test_no_inline_script_can_start_google_before_consent(app):
    html = app.test_client().get("/").get_data(as_text=True)
    inline = re.findall(r"<script(?![^>]*\ssrc=)(?![^>]*application/ld\+json)[^>]*>(.*?)</script>", html, re.S)
    for body in inline:
        assert "googletagmanager" not in body and "dataLayer" not in body and "gtag" not in body


def test_server_never_sets_a_google_cookie(app):
    for path in PAGES:
        for header in app.test_client().get(path).headers.getlist("Set-Cookie"):
            assert not re.match(r"\s*(_ga|_gid|_gat|_gcl)", header), (path, header)


def test_csp_no_longer_needs_an_inline_script_nonce_or_a_gtm_frame(app):
    csp = app.test_client().get("/").headers["Content-Security-Policy"]
    assert "'nonce-" not in csp
    assert "frame-src 'none'" in csp
    assert "https://www.googletagmanager.com" in csp.split("script-src")[1].split(";")[0]   # allowed once the visitor opts in
    assert "'unsafe-inline'" not in csp.split("script-src")[1].split(";")[0]


def test_banner_has_accept_reject_and_settings_on_every_public_page(app):
    c = app.test_client()
    for path in PAGES:
        html = c.get(path).get_data(as_text=True)
        assert html.count("data-cookie-bar") == 1, path
        for hook in ("data-consent-accept", "data-consent-reject", "data-consent-settings", "data-consent-save"):
            assert html.count(hook) == 1, (path, hook)
        assert "Reject all" in html and "Accept all" in html and ">Settings<" in html
        assert 'data-consent-category="analytics"' in html
        assert 'data-consent-category="ads"' in html and "Monetag" in html   # the Monetag ad network always needs the advertising choice (even with no AdSense ID)
        assert "data-open-consent" in html, path                   # the footer link that reopens the choices
    # Reject and Accept are the same kind of button, side by side (equal weight)
    html = c.get("/").get_data(as_text=True)
    reject = re.search(r'<button class="([^"]+)" type="button" data-consent-reject', html).group(1)
    accept = re.search(r'<button class="([^"]+)" type="button" data-consent-accept', html).group(1)
    assert reject == accept


def test_the_banner_starts_hidden_so_a_visitor_without_javascript_is_never_blocked(app):
    html = app.test_client().get("/").get_data(as_text=True)
    assert re.search(r"<div class=\"cookie-bar\" data-cookie-bar hidden", html)


def test_admin_and_error_pages_do_not_need_the_banner(app):
    html = app.test_client().get("/admin/login").get_data(as_text=True)
    assert "googletagmanager" not in html and "gtm.js" not in html


def test_cookie_policy_describes_what_the_site_really_does(app):
    html = app.test_client().get("/cookies").get_data(as_text=True)
    text = re.sub(r"<[^>]+>", " ", html)
    for needle in ("Nothing from Google is loaded", "Reject all", "Accept all", "180 days", "_ga", "cs_session", "cs_consent_v2",
                   "Google Tag Manager", "Google Analytics", "Fonts", "data-open-consent"):
        assert needle in html or needle in text, needle
    assert "We do not currently use analytics" not in text           # that sentence was the audit's mismatch
    assert "Last updated: 14 December 2026" in text
    # the CV builder is the only page that really loads Google Fonts; the policy says so
    assert "fonts.googleapis.com" not in app.test_client().get("/").get_data(as_text=True)
    assert "fonts.googleapis.com" in app.test_client().get("/cv-builder").get_data(as_text=True)
    assert "CV builder page loads" in text


def test_privacy_policy_matches_the_cookie_policy(app):
    text = re.sub(r"<[^>]+>", " ", app.test_client().get("/privacy").get_data(as_text=True))
    assert "Google Tag Manager and Google Analytics" in text
    assert "only after you allow analytics" in text
    assert "if we enable Google Analytics" not in text


def test_without_any_google_service_the_banner_only_offers_advertising(tmp_path, monkeypatch):
    # The Monetag ad network (static/js/monetag.js) is always present, so the banner is too: with no Google service it
    # offers only the advertising choice (no analytics category, no Google cookie names in the policy).
    app = make_app(tmp_path, monkeypatch, gtm="")
    c = app.test_client()
    html = c.get("/").get_data(as_text=True)
    assert "data-cookie-bar" in html and 'data-gtm=""' in html
    assert 'data-consent-category="ads"' in html and 'data-consent-category="analytics"' not in html
    text = re.sub(r"<[^>]+>", " ", c.get("/cookies").get_data(as_text=True))
    assert "Monetag" in text and "_ga" not in text


def test_direct_ga4_and_adsense_settings_are_also_gated(tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch, gtm="", ga="G-TESTGA4ID1", adsense="ca-pub-1234567890123456")
    c = app.test_client()
    html = c.get("/").get_data(as_text=True)
    assert 'data-ga="G-TESTGA4ID1"' in html and 'data-adsense="ca-pub-1234567890123456"' in html
    assert "gtag/js" not in html and "adsbygoogle.js" not in html
    assert 'data-consent-category="analytics"' in html and 'data-consent-category="ads"' in html
    text = re.sub(r"<[^>]+>", " ", c.get("/cookies").get_data(as_text=True))
    assert "Advertising (only after you allow it)" in text and "Analytics (only after you allow it)" in text


def test_site_js_loads_google_only_from_the_consent_function():
    js = open("app/static/js/site.js", encoding="utf-8").read()
    assert js.count("googletagmanager.com/gtm.js") == 1
    consent = js[js.index("function consent()"):js.index("function focusErrors()")]
    assert "googletagmanager.com/gtm.js" in consent and "pagead2.googlesyndication.com" in consent
    assert js.count("analyticsEvents()") == 2                       # its definition and the one call inside loadAnalytics
    assert "analyticsEvents();" in consent
    init = js[js.index("ready(function () {"):js.index("/* ---------- navigation")]
    assert "analyticsEvents" not in init


# ------------------------------------------------------------------ part 2: what a browser does

@pytest.fixture(scope="module")
def site(app):
    from werkzeug.serving import make_server
    server = make_server("127.0.0.1", 0, app, threaded=True)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(scope="module")
def browser():
    sync_api = pytest.importorskip("playwright.sync_api")
    pw = sync_api.sync_playwright().start()
    try:
        b = pw.chromium.launch()
    except Exception as exc:                                         # no browser installed here
        pw.stop()
        pytest.skip(f"Chromium is not available: {exc}")
    yield b
    b.close()
    pw.stop()


class Visit:
    """A browser context where every Google host is a stub and every request to it is recorded."""

    def __init__(self, browser, site, **ctx_args):
        self.site = site
        self.google = []
        self.other = []
        self.ctx = browser.new_context(**ctx_args)
        self.ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1)"), self._stub)
        self.page = self.ctx.new_page()

    def _stub(self, route):
        self.other.append(route.request.url)
        if any(h in route.request.url for h in GOOGLE_HOSTS):
            self.google.append(route.request.url)
        route.fulfill(status=200, content_type="application/javascript", body="window.__stub=(window.__stub||0)+1;")

    def go(self, path="/"):
        self.page.goto(self.site + path, wait_until="load")
        self.page.wait_for_timeout(300)

    def choice(self):
        raw = self.page.evaluate("localStorage.getItem('cs_consent_v2')")
        return json.loads(raw) if raw else None

    def bar_visible(self):
        return self.page.is_visible("[data-cookie-bar]")

    def ga_cookies(self):
        return sorted(c["name"] for c in self.ctx.cookies() if re.match(r"^(_ga|_gid|_gat|_gcl)", c["name"]))

    def datalayer(self):
        return self.page.evaluate("Array.from(window.dataLayer || []).map(function(x){return typeof x.length === 'number' ? Array.from(x) : x})")

    def close(self):
        self.ctx.close()


@pytest.fixture()
def visit(browser, site):
    v = Visit(browser, site)
    yield v
    v.close()


def gtm_requests(v):
    return [u for u in v.google if "googletagmanager.com/gtm.js" in u]


def test_first_visit_asks_and_sends_nothing_to_google(visit):
    visit.go("/")
    assert visit.bar_visible()
    assert visit.google == [] and visit.other == []                 # not one request leaves the site
    assert visit.ga_cookies() == [] and visit.choice() is None
    assert visit.datalayer() == []
    # the banner does not stop anyone reading or navigating
    assert visit.page.inner_text("h1").strip()
    visit.page.click("a[href='/scholarships']:visible")
    visit.page.wait_for_load_state()
    assert visit.page.url.endswith("/scholarships") and visit.page.inner_text("h1").strip()
    assert visit.google == []


def test_reject_keeps_google_out_and_is_remembered(visit):
    visit.go("/")
    visit.page.click("[data-consent-reject]")
    assert not visit.bar_visible()
    assert visit.choice()["analytics"] is False and visit.choice()["v"] == 2
    for path in ("/", "/scholarships", "/guides", "/cookies"):
        visit.go(path)
        assert not visit.bar_visible(), path
    assert visit.google == [] and visit.ga_cookies() == []


def test_accept_loads_google_tag_manager_once_with_consent_mode(visit):
    visit.go("/")
    visit.page.click("[data-consent-accept]")
    visit.page.wait_for_timeout(300)
    assert not visit.bar_visible()
    assert visit.choice()["analytics"] is True
    assert len(gtm_requests(visit)) == 1 and f"id={GTM}" in gtm_requests(visit)[0]
    dl = visit.datalayer()
    assert dl[0][:2] == ["consent", "default"] and dl[0][2]["analytics_storage"] == "denied"
    assert dl[1][:2] == ["consent", "update"] and dl[1][2]["analytics_storage"] == "granted"
    assert dl[1][2]["ad_storage"] == "denied" and dl[1][2]["ad_user_data"] == "denied"      # advertising was not part of the choice
    assert any(isinstance(e, dict) and e.get("event") == "gtm.js" for e in dl)
    # the next page loads it again without asking again
    visit.google.clear()
    visit.go("/jobs")
    assert not visit.bar_visible() and len(gtm_requests(visit)) == 1


def test_settings_panel_saves_a_per_category_choice(visit):
    visit.go("/")
    visit.page.click("[data-consent-settings]")
    assert visit.page.is_visible("[data-cb-panel]") and not visit.page.is_visible("[data-cb-actions]")
    assert visit.page.is_checked("[data-consent-category=analytics]") is False        # nothing is pre-ticked
    assert visit.page.is_disabled("[data-cb-panel] input:not([data-consent-category])")  # "Necessary" is on and fixed
    visit.page.click("[data-consent-save]")                                          # saved with analytics off = reject
    assert visit.choice()["analytics"] is False and visit.google == []
    visit.page.click("[data-open-consent]")                                          # footer link reopens the settings
    assert visit.bar_visible() and visit.page.is_visible("[data-cb-panel]")
    visit.page.check("[data-consent-category=analytics]")
    visit.page.click("[data-consent-save]")
    visit.page.wait_for_timeout(300)
    assert visit.choice()["analytics"] is True and len(gtm_requests(visit)) == 1


def test_choice_can_be_changed_and_withdrawing_removes_the_google_cookies(visit):
    visit.go("/")
    visit.page.click("[data-consent-accept]")
    visit.page.wait_for_timeout(200)
    visit.ctx.add_cookies([{"name": "_ga", "value": "GA1.1.123.456", "url": visit.site},
                           {"name": "_ga_ABC123", "value": "GS1.1.1", "url": visit.site}])
    assert visit.ga_cookies() == ["_ga", "_ga_ABC123"]
    visit.page.click("[data-open-consent]")
    visit.page.uncheck("[data-consent-category=analytics]")
    with visit.page.expect_navigation():                                             # withdrawing reloads the page
        visit.page.click("[data-consent-save]")
    visit.page.wait_for_timeout(300)
    assert visit.choice()["analytics"] is False
    assert visit.ga_cookies() == []
    visit.google.clear()
    visit.go("/scholarships")
    assert visit.google == [] and not visit.bar_visible()


def test_old_google_cookies_are_removed_when_there_is_no_consent(visit):
    visit.ctx.add_cookies([{"name": "_ga", "value": "GA1.1.1.1", "url": visit.site},
                           {"name": "_ga_MBEG5147HH", "value": "GS1.1.1", "url": visit.site}])
    visit.go("/")
    assert visit.ga_cookies() == [] and visit.google == []


def test_an_old_or_invalid_choice_is_ignored_and_asked_again(visit):
    visit.go("/")
    day = 86400000
    for stored in ({"v": 2, "analytics": True, "ads": False, "t": "now"},
                   {"v": 1, "analytics": True, "ads": False, "t": int(time.time() * 1000)},
                   ):
        visit.page.evaluate("v => localStorage.setItem('cs_consent_v2', JSON.stringify(v))", stored)
        visit.google.clear()
        visit.go("/")
        assert visit.bar_visible() and visit.google == [], stored
    visit.page.evaluate("t => localStorage.setItem('cs_consent_v2', JSON.stringify({v: 2, analytics: true, ads: false, t: t}))",
                        int(time.time() * 1000) - 181 * day)
    visit.go("/")
    assert visit.bar_visible() and visit.google == []                               # 181 days old: asked again
    visit.page.evaluate("t => localStorage.setItem('cs_consent_v2', JSON.stringify({v: 2, analytics: true, ads: false, t: t}))",
                        int(time.time() * 1000) - 179 * day)
    visit.go("/")
    assert not visit.bar_visible() and len(gtm_requests(visit)) == 1                # 179 days old: still valid


def test_escape_does_not_dismiss_an_unanswered_question(visit):
    visit.go("/")
    visit.page.keyboard.press("Escape")
    assert visit.bar_visible() and visit.choice() is None


def test_the_old_banner_choice_is_not_trusted(visit):
    visit.go("/")
    visit.page.evaluate("localStorage.setItem('cs_consent', JSON.stringify('yes'))")
    visit.go("/")
    assert visit.bar_visible() and visit.google == []
    assert visit.page.evaluate("localStorage.getItem('cs_consent')") is None


def test_without_javascript_the_site_still_works_and_google_is_never_contacted(browser, site):
    v = Visit(browser, site, java_script_enabled=False)
    try:
        v.go("/scholarships")
        assert v.page.inner_text("h1").strip()
        assert v.google == [] and v.other == []
    finally:
        v.close()
