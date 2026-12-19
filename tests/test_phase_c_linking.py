"""Phase C: listings link to their hubs, no indexable country page is orphaned, hub titles are stable, robots keeps working."""
import html as htmllib
import json
import re

from app import growth as GR
from app.db import execute, query
from app.public import TITLE_MAX
from tests import google_guard as GG
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

BASE = json.loads(GG.BASELINE.read_text(encoding="utf-8"))


def sitemap_urls(client):
    return set(re.findall(r"<loc>https://example\.org(/[^<]*)</loc>", client.get("/sitemap.xml").get_data(as_text=True)))


def hrefs(page):
    return set(re.findall(r'href="(/[^"#?]*)', page))


def title_of(page):
    return htmllib.unescape(re.search(r"<title>(.*?)</title>", page, re.S).group(1).strip())


def ld_nodes(page):
    out = []
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        data = json.loads(block)
        out += data.get("@graph", [data])
    return out


# ---------------------------------------------------------------- country pages are reachable

def test_every_indexable_country_page_is_linked_from_the_countries_page(client):
    countries_page = hrefs(client.get("/countries").get_data(as_text=True))
    pages = [p for p in sitemap_urls(client) if p.startswith("/opportunities-in/")]
    assert len(pages) >= 8
    assert [p for p in pages if p not in countries_page] == []


def test_a_country_named_only_as_another_location_is_counted(app, client):
    with app.app_context():
        # three listings that name Czechia only as an additional location
        rows = query("SELECT id FROM opportunities WHERE kind = 'scholarship' AND country_code <> 'CZ' ORDER BY id LIMIT 3")
        for r in rows:
            execute("UPDATE opportunities SET other_countries = ',CZ,', deadline_utc = '2999-01-01T00:00:00Z' WHERE id = ?", (r["id"],))
        rows = {c["code"]: c for c in GR.country_breakdown()}
        assert rows["CZ"]["scholarship"] >= 3
    assert "/opportunities-in/czechia" in hrefs(client.get("/countries").get_data(as_text=True))
    assert "/opportunities-in/czechia" in sitemap_urls(client)


def test_country_counts_match_the_pages_they_link_to(app, client):
    with app.app_context():
        for c in GR.country_breakdown():
            assert len(GR.country_items(c["code"], limit=500)) == c["scholarship"] + c["job"] + c["internship"], c["code"]


# ---------------------------------------------------------------- listings link to hubs

def test_listing_pages_link_to_their_country_and_level_hubs(client):
    page = client.get("/scholarships/gates-cambridge-scholarship-2027-28").get_data(as_text=True)
    links = hrefs(page)
    assert "/opportunities-in/united-kingdom" in links
    assert {"/masters-scholarships", "/phd-scholarships"} & links
    assert "Browse similar opportunities" in page


def test_a_listing_only_links_to_hubs_that_are_indexed(client):
    urls = sitemap_urls(client)
    hubs_seen = set()
    for path in sorted(p for p in urls if p.startswith(("/scholarships/", "/jobs/")))[:400]:
        page = client.get(path).get_data(as_text=True)
        m = re.search(r'<section class="hub-links".*?</section>', page, re.S)
        if not m:
            continue
        for h in hrefs(m.group(0)):
            assert h in urls, (path, h)           # in the sitemap = indexable, never a thin noindex page
            hubs_seen.add(h)
    assert len(hubs_seen) >= 8


def test_a_thin_hub_is_never_linked(app, client):
    with app.app_context():
        # leave fewer than MIN_INDEXABLE open listings in one country
        execute("UPDATE opportunities SET country_code = 'LI', other_countries = '' WHERE id = (SELECT id FROM opportunities WHERE kind = 'scholarship' ORDER BY id LIMIT 1)")
        slug = query("SELECT slug FROM opportunities WHERE country_code = 'LI'", one=True)["slug"]
    page = client.get("/scholarships/" + slug).get_data(as_text=True)
    assert "/opportunities-in/liechtenstein" not in hrefs(page)


# ---------------------------------------------------------------- hub titles are stable

def test_hub_and_country_titles_carry_no_changing_count_and_fit(client):
    pages = [p for p in sitemap_urls(client) if p.startswith("/opportunities-in/")] + \
            [p for p in sitemap_urls(client) if p.count("/") == 1 and p not in ("/",) and "scholarships" in p]
    assert len(pages) >= 10
    for p in pages:
        t = title_of(client.get(p).get_data(as_text=True))
        assert not re.search(r"\(\d+ open\)", t), (p, t)
        assert len(t) <= TITLE_MAX and not t.endswith("…"), (p, t)


# ---------------------------------------------------------------- robots and sitemap

def test_robots_blocks_calendar_files_and_keeps_every_earlier_rule(client):
    robots = client.get("/robots.txt").get_data(as_text=True)
    for line in ("User-agent: *", "Disallow: /admin", "Disallow: /api/", "Disallow: /saved", "Disallow: /unsubscribe/",
                 "Disallow: /calendar/", "Allow: /", "Sitemap: https://example.org/sitemap.xml"):
        assert line in robots.splitlines(), line
    assert robots.rstrip().endswith("Sitemap: https://example.org/sitemap.xml")


def test_calendar_files_still_download_for_people(client):
    opp_id = None
    for p in sorted(sitemap_urls(client)):
        if p.startswith("/scholarships/"):
            page = client.get(p).get_data(as_text=True)
            m = re.search(r"/calendar/(\d+)\.ics", page)
            if m:
                opp_id = m.group(1)
                break
    assert opp_id, "no listing offers a calendar file"
    r = client.get(f"/calendar/{opp_id}.ics")
    assert r.status_code == 200 and r.mimetype == "text/calendar"
    assert "/calendar/" not in sitemap_urls(client) and not any("/calendar/" in u for u in sitemap_urls(client))


def test_the_sitemap_still_lists_the_pages_it_listed_before(client):
    urls = sitemap_urls(client)
    for p in ("/", "/scholarships", "/jobs", "/guides", "/countries", "/fully-funded-scholarships", "/scholarships/gates-cambridge-scholarship-2027-28"):
        assert p in urls, p
    assert len(urls) >= 240


# ---------------------------------------------------------------- guides carry breadcrumbs

def test_guides_have_article_and_breadcrumb_data(client):
    page = client.get("/guides/scholarship-document-checklist").get_data(as_text=True)
    nodes = ld_nodes(page)
    kinds = [n["@type"] for n in nodes]
    assert kinds.count("Article") == 1 and kinds.count("BreadcrumbList") == 1
    crumbs = next(n for n in nodes if n["@type"] == "BreadcrumbList")["itemListElement"]
    assert [c["name"] for c in crumbs][:2] == ["Home", "Guides"] and [c["position"] for c in crumbs] == [1, 2, 3]
    assert crumbs[1]["item"] == "https://example.org/guides"
    article = next(n for n in nodes if n["@type"] == "Article")
    assert article["headline"] and article["datePublished"] and article["mainEntityOfPage"].endswith("/guides/scholarship-document-checklist")


# ---------------------------------------------------------------- Google integrations are untouched

def test_google_tags_are_identical_on_the_pages_this_phase_changed(client):
    for path in ("/scholarships/gates-cambridge-scholarship-2027-28", "/countries", "/fully-funded-scholarships",
                 "/opportunities-in/germany", "/guides/scholarship-document-checklist"):
        r = client.get(path)
        fp = GG.fingerprint(r.get_data(as_text=True), r.headers.get("Content-Security-Policy", ""))
        want = BASE["default"].get(path)
        if want:
            assert fp == want[1], path
        assert fp["gtm_loader_count"] == 1 and len(fp["gtm_noscript"]) == 1
        assert fp["ids"] == {"GTM-PD6ZQF8P": 2, "ca-pub-6620264685340583": 1}, path
        assert fp["body_switches"] == ['data-ga=""', 'data-adsense=""']


def test_ads_txt_and_search_console_behave_as_before(client):
    assert client.get("/ads.txt").status_code == 404           # no publisher id is set; nothing is generated
    assert "google-site-verification" not in client.get("/").get_data(as_text=True)
