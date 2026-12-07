from tests.test_app import app, client  # noqa: F401  (shared fixtures)
import re



def test_static_urls_are_versioned_and_cached_for_a_year(client):
    html = client.get("/").get_data(as_text=True)
    css = re.search(r'href="(/static/css/site\.css\?v=[a-f0-9]+)"', html)
    assert css, "site.css should carry a content-hash version"
    r = client.get(css.group(1))
    assert r.status_code == 200
    assert r.headers["Cache-Control"] == "public, max-age=31536000, immutable"


def test_og_image_url_stays_clean(client):
    html = client.get("/").get_data(as_text=True)
    assert re.search(r'og:image" content="[^"?]+/static/img/og-default\.png"', html)


def test_fonts_are_self_hosted_and_preloaded(client):
    html = client.get("/").get_data(as_text=True)
    assert "fonts.googleapis.com" not in html
    assert 'rel="preload" href="/static/fonts/inter-latin-var.woff2"' in html
    r = client.get("/static/fonts/inter-latin-var.woff2")
    assert r.status_code == 200 and "max-age=31536000" in r.headers["Cache-Control"]


def test_inline_theme_script_is_allowed_by_the_csp(client):
    import base64
    import hashlib
    r = client.get("/")
    html = r.get_data(as_text=True)
    inline = re.search(r"<script>(.*?)</script>", html, re.S).group(1)
    digest = base64.b64encode(hashlib.sha256(inline.encode()).digest()).decode()
    assert "'sha256-%s'" % digest in r.headers["Content-Security-Policy"]


def test_landing_counts_match_the_listings_they_summarise(app):
    from app import growth as GR
    with app.test_request_context("/"):
        for spec in GR.LANDINGS.values():
            assert GR.landing_count(spec) == len(GR.landing_items(spec))
        assert [n for _t, _p, n in GR.landing_links()] == [len(GR.landing_items(s)) for s in GR.LANDINGS.values()
                                                            if GR.landing_items(s)]


def test_home_guide_read_times_still_render(client):
    html = client.get("/").get_data(as_text=True)
    assert re.search(r"\d+ min read", html)
