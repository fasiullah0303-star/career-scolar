"""sitemap.xml and robots.txt: the production address, valid XML, only indexable pages, real lastmod dates."""
import logging
import re
import xml.etree.ElementTree as ET
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from app import create_app, seo
from app.db import execute, query
from app.public import MOVED_GUIDES, STATIC_PAGES
from app.utils import encode_path, normalize_site_url, utcnow
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

SITE = "https://example.org"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def sitemap(client):
    """{absolute URL: lastmod or None}, parsed with a real XML parser."""
    r = client.get("/sitemap.xml")
    assert r.status_code == 200
    root = ET.fromstring(r.get_data(as_text=True))
    out = {}
    for u in root.findall("s:url", NS):
        mod = u.find("s:lastmod", NS)
        out[u.find("s:loc", NS).text] = mod.text if mod is not None else None
    return out


def add_listing(app, slug, **over):
    """A published, open listing copied from an existing one, with the given columns changed."""
    with app.app_context():
        base = query("SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1", one=True)
        d = {c: base[c] for c in base.keys() if c != "id"}
        far = (utcnow() + timedelta(days=200)).strftime("%Y-%m-%dT%H:%M:%SZ")
        d.update(slug=slug, dedupe_key=slug, source_type="manual", status="published", deadline_utc=far,
                 deadline_date=far[:10], country_code=None, other_countries="", opens_date=None)
        d.update(over)
        execute(f"INSERT INTO opportunities ({','.join(d)}) VALUES ({','.join('?' * len(d))})", list(d.values()))


def robots_of(html):
    m = re.search(r'<meta name="robots" content="([^"]+)"', html)
    return m.group(1) if m else ""


def set_updated(app, table, slug, value):
    """Give a row a real modification date (content_modified_at), the only date a page's lastmod comes from."""
    with app.app_context():
        execute(f"UPDATE {table} SET content_modified_at = ? WHERE slug = ?", (value, slug))


# ---------------------------------------------------------------- SITE_URL

@pytest.mark.parametrize("raw, expected", [
    ("https://www.example.org", "https://www.example.org"),
    ("https://www.example.org/", "https://www.example.org"),
    ("http://www.example.org", "https://www.example.org"),      # production is always https
    ("www.example.org", "https://www.example.org"),             # typed without a scheme
    ("  https://example.org///  ", "https://example.org"),
])
def test_production_site_url_is_a_clean_https_address(raw, expected):
    assert normalize_site_url(raw, "production") == expected


@pytest.mark.parametrize("raw", [None, "", "http://localhost:5000", "https://127.0.0.1", "http://0.0.0.0:8000",
                                 "http://192.168.1.20:5000", "https://shop.local", "ftp://example.org", "https://example.org/?a=1"])
def test_production_rejects_a_missing_or_local_site_url(raw):
    with pytest.raises(RuntimeError, match="SITE_URL"):
        normalize_site_url(raw, "production")


def test_development_keeps_its_local_default():
    assert normalize_site_url(None, "development") == "http://localhost:5000"
    assert normalize_site_url("http://localhost:8000/", "development") == "http://localhost:8000"


@pytest.mark.parametrize("value", [None, "http://localhost:5000"])
def test_app_refuses_to_start_in_production_without_a_real_site_url(tmp_path, monkeypatch, value):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "p.db"))
    monkeypatch.delenv("SITE_URL", raising=False)
    if value:
        monkeypatch.setenv("SITE_URL", value)
    with pytest.raises(RuntimeError, match="SITE_URL"):
        create_app({"TESTING": True})


def test_production_app_publishes_the_production_domain(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "p.db"))
    monkeypatch.setenv("SITE_URL", "http://www.example.org/")  # sloppy value in, clean https out
    c = create_app({"TESTING": True}).test_client()
    xml = c.get("/sitemap.xml").get_data(as_text=True)
    assert "<loc>https://www.example.org/</loc>" in xml
    assert "localhost" not in xml and "http://" not in xml.replace("http://www.sitemaps.org", "")
    assert "Sitemap: https://www.example.org/sitemap.xml" in c.get("/robots.txt").get_data(as_text=True)
    page = c.get("/scholarships").get_data(as_text=True)
    assert '<link rel="canonical" href="https://www.example.org/scholarships">' in page


# ---------------------------------------------------------------- the file itself

def test_sitemap_is_valid_xml_with_status_200(client):
    r = client.get("/sitemap.xml")
    assert r.status_code == 200
    assert r.mimetype == "application/xml"
    root = ET.fromstring(r.get_data(as_text=True))  # a malformed file raises here
    assert root.tag == "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset"


def test_every_url_is_absolute_https_on_the_site_domain_and_unique(client):
    urls = list(sitemap(client))
    assert urls and len(urls) == len(set(urls))
    for u in urls:
        parts = urlsplit(u)
        assert parts.scheme == "https" and parts.netloc == "example.org", u
        assert u.isascii() and not parts.query and not parts.fragment, u
    assert "localhost" not in client.get("/sitemap.xml").get_data(as_text=True)


def test_every_listed_page_is_public_indexable_and_its_canonical_is_the_listed_url(client):
    for url in sitemap(client):
        r = client.get(urlsplit(url).path)
        assert r.status_code == 200, url  # no redirects, no 404s
        html = r.get_data(as_text=True)
        assert "noindex" not in robots_of(html), url
        canonical = re.search(r'<link rel="canonical" href="([^"]+)"', html)
        assert canonical and canonical.group(1) == url, (url, canonical and canonical.group(1))


def test_private_and_redirecting_pages_are_not_listed(client):
    paths = {urlsplit(u).path for u in sitemap(client)}
    for hidden in ("/admin", "/admin/login", "/saved", "/search", "/blog", "/career-guides", "/archive"):
        assert hidden not in paths, hidden
    for p in paths:
        assert not p.startswith(("/admin", "/api", "/unsubscribe", "/calendar", "/og/", "/art/", "/static")), p


def test_public_pages_guides_and_listings_are_all_there(client):
    paths = {urlsplit(u).path for u in sitemap(client)}
    for p in ("/", "/scholarships", "/jobs", "/research-internships", "/guides", "/deadlines", "/countries",
              "/contact", "/cv-builder", "/photo-credits", "/about", "/faq", "/privacy", "/terms"):
        assert p in paths, p
    assert any(p.startswith("/scholarships/") for p in paths)      # (no fixed listing: closed ones leave the sitemap with time)
    assert any(p.startswith("/guides/") for p in paths)
    assert any(p.startswith("/jobs/") for p in paths)


def test_a_guide_that_now_redirects_is_not_listed(app):
    with app.app_context():
        slug = query("SELECT slug FROM guides WHERE status = 'published' LIMIT 1", one=True)["slug"]
        assert f"/guides/{slug}" in dict(seo.build_entries(STATIC_PAGES))
        assert f"/guides/{slug}" not in dict(seo.build_entries(STATIC_PAGES, redirected_guides={slug}))
    assert MOVED_GUIDES  # the real list is passed in by the route


def test_a_draft_listing_is_not_listed(app, client):
    add_listing(app, "a-draft-listing", status="pending")
    assert f"{SITE}/scholarships/a-draft-listing" not in sitemap(client)


# ---------------------------------------------------------------- escaping and encoding

def test_special_characters_are_escaped_so_the_file_stays_valid_xml():
    assert seo.xml_escape("a&b<c>\"d'") == "a&amp;b&lt;c&gt;&quot;d&apos;"
    xml = seo.render_sitemap("https://example.org", [("/a&b", "2026-01-02"), ("/x<y>", None)])
    root = ET.fromstring(xml)
    assert [u.find("s:loc", NS).text for u in root.findall("s:url", NS)] == [
        "https://example.org/a%26b", "https://example.org/x%3Cy%3E"]
    # Even an address with a character that XML reserves cannot break the file.
    assert ET.fromstring(seo.render_sitemap("https://example.org/?a=1&b=2", [("/", None)])).tag.endswith("urlset")


def test_non_ascii_country_pages_are_percent_encoded_and_resolve(app, client):
    for i in range(3):
        add_listing(app, f"turkiye-listing-{i}", country_code="TR")
    url = f"{SITE}/opportunities-in/t%C3%BCrkiye"
    assert url in sitemap(client)
    r = client.get(urlsplit(url).path)
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert f'<link rel="canonical" href="{url}">' in html
    assert "noindex" not in robots_of(html)
    assert encode_path("/opportunities-in/türkiye") == "/opportunities-in/t%C3%BCrkiye"


def test_country_page_and_sitemap_agree_on_other_locations(app, client):
    """A country page counts listings that name it as another location, so the sitemap must too."""
    with app.app_context():  # start from a country nobody lists
        execute("UPDATE opportunities SET status = 'pending' WHERE country_code = 'LI' OR other_countries LIKE '%,LI,%'")
    page, url = "/opportunities-in/liechtenstein", f"{SITE}/opportunities-in/liechtenstein"
    add_listing(app, "li-a", country_code="CH", other_countries=",LI,")
    add_listing(app, "li-b", country_code="LI")
    assert "noindex" in robots_of(client.get(page).get_data(as_text=True))
    assert url not in sitemap(client)                     # two listings: too thin to index, so not listed
    add_listing(app, "li-c", country_code="CH", other_countries=",LI,")
    assert "noindex" not in robots_of(client.get(page).get_data(as_text=True))
    assert url in sitemap(client)                         # three: indexable, so listed


# ---------------------------------------------------------------- lastmod

def test_listing_and_guide_lastmod_is_their_real_update_date(app, client):
    with app.app_context():
        guide = query("SELECT slug FROM guides WHERE status = 'published' LIMIT 1", one=True)["slug"]
        listing = query("SELECT slug FROM opportunities WHERE kind = 'scholarship' AND status = 'published' AND deadline_utc > ? "
                        "ORDER BY id LIMIT 1", (utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),), one=True)["slug"]
    set_updated(app, "opportunities", listing, "2026-03-05T10:15:00Z")
    set_updated(app, "guides", guide, "2026-02-01T08:00:00Z")
    sm = sitemap(client)
    assert sm[f"{SITE}/scholarships/{listing}"] == "2026-03-05"
    assert sm[f"{SITE}/guides/{guide}"] == "2026-02-01"


def test_a_row_nobody_edited_has_no_invented_modification_date(app, client):
    """Being imported is not a modification: an unedited listing has no lastmod, an unedited guide has its publication date."""
    sm = sitemap(client)
    with app.app_context():
        listings = query("SELECT slug, kind, job_category FROM opportunities WHERE content_modified_at IS NULL AND status = 'published'")
        guides = query("SELECT slug, published_at FROM guides WHERE status = 'published' AND content_modified_at IS NULL")
    seen = 0
    for r in listings:
        url = f"{SITE}/{'scholarships' if r['kind'] == 'scholarship' else 'jobs'}/{r['slug']}"
        if url in sm:
            assert sm[url] is None, url
            seen += 1
    assert seen > 100
    for g in guides:
        assert sm[f"{SITE}/guides/{g['slug']}"] == (g["published_at"] or "")[:10] or not g["published_at"]


def test_list_pages_take_the_newest_date_of_what_they_show(app, client):
    add_listing(app, "newest-scholarship", created_at="2026-11-20T00:00:00Z", content_modified_at=None)
    with app.app_context():
        execute("UPDATE opportunities SET created_at = '2026-01-01T00:00:00Z', content_modified_at = NULL "
                "WHERE kind = 'scholarship' AND slug != 'newest-scholarship'")
        execute("UPDATE guides SET published_at = '2026-01-01T00:00:00Z', content_modified_at = NULL")
    sm = sitemap(client)
    assert sm[f"{SITE}/scholarships"] == "2026-11-20"             # a listing added on that day changed the list page
    assert sm[f"{SITE}/scholarships/newest-scholarship"] is None  # ... but its own page has not been modified
    assert sm[f"{SITE}/guides"] == "2026-01-01"
    assert sm[f"{SITE}/"] >= "2026-11-20"


def test_lastmod_is_never_in_the_future_and_bad_values_are_dropped(app, client):
    today = utcnow().strftime("%Y-%m-%d")
    add_listing(app, "from-the-future", content_modified_at="2999-01-01T00:00:00Z")
    add_listing(app, "no-date", content_modified_at="")
    add_listing(app, "garbage-date", content_modified_at="not a date")
    add_listing(app, "impossible-date", content_modified_at="2026-13-45T00:00:00Z")
    sm = sitemap(client)  # none of this may break the file
    assert sm[f"{SITE}/scholarships/from-the-future"] == today
    for slug in ("no-date", "garbage-date", "impossible-date"):
        assert sm[f"{SITE}/scholarships/{slug}"] is None


def test_policy_pages_use_the_date_printed_on_them_and_others_have_none(client):
    sm = sitemap(client)
    root = Path(__file__).resolve().parent.parent / "app" / "templates" / "pages"
    dated = 0
    for name in STATIC_PAGES:
        printed = re.search(r"Last updated:\s*(\d{1,2}) ([A-Za-z]+) (\d{4})", (root / f"{name}.html").read_text(encoding="utf-8"))
        if printed:
            day, month, year = printed.groups()
            months = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
            assert sm[f"{SITE}/{name}"] == f"{year}-{months.index(month.lower()) + 1:02d}-{int(day):02d}", name
            dated += 1
        else:
            assert sm[f"{SITE}/{name}"] is None, name  # no real date, so no invented one
    assert dated >= 1
    assert sm[f"{SITE}/contact"] is None


def test_a_site_larger_than_one_file_is_split_into_an_index_and_numbered_files(app, client, monkeypatch):
    with app.app_context():
        total = len(seo.build_entries(STATIC_PAGES))
    assert total > 10
    # Normal size: one plain urlset, no index, and no numbered file to fetch.
    assert client.get("/sitemap.xml").get_data(as_text=True).count("<urlset") == 1
    assert client.get("/sitemap-1.xml").status_code == 404
    monkeypatch.setattr(seo, "MAX_URLS", 10)
    index = client.get("/sitemap.xml").get_data(as_text=True)
    parts = -(-total // 10)
    assert "<sitemapindex" in index and index.count("<sitemap>") == parts
    seen = []
    for n in range(1, parts + 1):
        body = client.get(f"/sitemap-{n}.xml")
        assert body.status_code == 200 and body.mimetype == "application/xml"
        text = body.get_data(as_text=True)
        assert text.count("<url>") <= 10
        seen += re.findall(r"<loc>([^<]+)</loc>", text)
        assert f"{SITE}/sitemap-{n}.xml" in index
    assert len(seen) == total and len(set(seen)) == total            # nothing dropped, nothing listed twice
    assert client.get(f"/sitemap-{parts + 1}.xml").status_code == 404
    assert client.get("/sitemap-0.xml").status_code == 404


# ---------------------------------------------------------------- robots.txt

def test_robots_points_at_the_production_sitemap_and_blocks_private_areas(client):
    r = client.get("/robots.txt")
    assert r.status_code == 200 and r.mimetype == "text/plain"
    body = r.get_data(as_text=True)
    assert body.rstrip().endswith(f"Sitemap: {SITE}/sitemap.xml")
    assert "localhost" not in body
    for rule in ("Disallow: /admin", "Disallow: /api/", "Disallow: /saved", "Disallow: /unsubscribe/", "Allow: /"):
        assert rule in body
    # The sitemap and the pages it lists are not blocked.
    assert "Disallow: /sitemap" not in body and "Disallow: /scholarships" not in body
