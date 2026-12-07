"""Phase D: nationality eligibility from official wording, audience pages that exist only with enough checked listings."""
import html as htmllib
import json
import logging
import re
import sqlite3
import sys
from datetime import timedelta

from app import bootstrap as B
from app import growth as GR
from app.db import execute, query
from app.utils import iso_utc, utcnow
from tests import google_guard as GG
from tests.test_app import ADMIN_EMAIL, app, client, csrf_from, login  # noqa: F401  (shared fixtures)

sys.path.insert(0, str(GG.ROOT / "seo-research" / "tools"))
import eligibility_hand as EH  # noqa: E402

SEED = json.loads((B.SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))
BASE = json.loads(GG.BASELINE.read_text(encoding="utf-8"))
PK, IN = "/scholarships-for-pakistani-students", "/scholarships-for-indian-students"
INTL = "/scholarships-for-international-students"


def sitemap_urls(client):
    return set(re.findall(r"<loc>https://example\.org(/[^<]*)</loc>", client.get("/sitemap.xml").get_data(as_text=True)))


def hrefs(page):
    return set(re.findall(r'href="(/[^"#?]*)', page))


def clear_eligibility(app, keep=0):
    """Leave `keep` listings with eligibility recorded."""
    with app.app_context():
        ids = [r["id"] for r in query("SELECT id FROM opportunities WHERE eligible_countries <> '' ORDER BY id")]
        for i in ids[keep:]:
            execute("UPDATE opportunities SET eligible_countries = '' WHERE id = ?", (i,))


# ---------------------------------------------------------------- the data

def test_migration_adds_one_blank_column_and_changes_nothing_else(app):
    with app.app_context():
        cols = {r["name"]: r for r in query("PRAGMA table_info(opportunities)")}
        assert cols["eligible_countries"]["notnull"] == 1 and cols["eligible_countries"]["dflt_value"] == "''"
    sql = (GG.ROOT / "app" / "migrations" / "011_eligible_countries.sql").read_text(encoding="utf-8")
    statements = [l for l in sql.splitlines() if l.strip() and not l.strip().startswith("--")]
    assert statements == ["ALTER TABLE opportunities ADD COLUMN eligible_countries TEXT NOT NULL DEFAULT '';"]  # additive only
    # an old row keeps working: a database that already holds a listing gets the column with the blank default
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE opportunities (id INTEGER PRIMARY KEY, slug TEXT)")
    conn.execute("INSERT INTO opportunities (slug) VALUES ('old')")
    conn.executescript(sql)
    assert conn.execute("SELECT eligible_countries FROM opportunities").fetchone() == ("",)


def test_every_recorded_eligibility_quotes_the_listing_it_comes_from():
    by_slug = {x["slug"]: x for x in SEED}
    recorded = {x["slug"] for x in SEED if x.get("eligible_countries")}
    assert len(recorded) == len(EH.ROWS) == 15
    for pos, prefix, codes, quote in EH.ROWS:
        x = SEED[pos]
        assert x["title"].startswith(prefix)
        text = " ".join(str(x.get(k) or "") for k in ("summary", "overview", "eligibility", "language_details"))
        assert quote in text, (x["slug"], quote)
        assert x["eligible_countries"] == "," + ",".join(codes.split()) + ","
        assert x["slug"] in recorded
    assert recorded == {SEED[p[0]]["slug"] for p in EH.ROWS}  # nothing is recorded without a quoted source


def test_nothing_is_inferred_from_eu_eea_wording_or_silence():
    # these say "non-EU/EEA", "all countries outside the EU", "visa-sensitive countries" or "eligible countries of origin":
    # a country group, not a nationality named by the official page, so nothing is recorded for them
    for pos in (37, 38, 68, 69, 73, 134, 131, 145, 10):
        assert not SEED[pos].get("eligible_countries"), SEED[pos]["title"]


def test_pack_fills_blank_eligibility_only(app):
    with app.app_context():
        execute("UPDATE opportunities SET eligible_countries = ''")
        execute("UPDATE opportunities SET eligible_countries = ',FR,' WHERE slug = ?", (SEED[0]["slug"],))  # an owner's own entry
        B.apply_seo_wording()
        gates = query("SELECT eligible_countries FROM opportunities WHERE slug = ?", (SEED[0]["slug"],), one=True)["eligible_countries"]
        assert gates == ",FR,"
        lums = query("SELECT eligible_countries FROM opportunities WHERE slug = ?", (SEED[18]["slug"],), one=True)["eligible_countries"]
        assert lums == ",PK,"


# ---------------------------------------------------------------- the pages

def test_audience_pages_are_real_indexable_pages_with_enough_listings(client):
    urls = sitemap_urls(client)
    for path, code in ((PK, "PK"), (IN, "IN")):
        r = client.get(path)
        assert r.status_code == 200, path
        page = r.get_data(as_text=True)
        assert 'content="noindex' not in page and path in urls
        n = int(re.search(r"<strong>(\d+) open now</strong>", page).group(1))
        assert n >= 8
        title = htmllib.unescape(re.search(r"<title>(.*?)</title>", page, re.S).group(1))
        assert len(title) <= 60 and not re.search(r"\(\d+ open\)", title)
        desc = htmllib.unescape(re.search(r'<meta name="description" content="([^"]*)"', page).group(1))
        assert 100 <= len(desc) <= 158 and not desc.endswith("…")
        assert '"FAQPage"' in page and '"ItemList"' in page and '"BreadcrumbList"' in page
        assert "we do not guess" in page.lower() or "not guess eligibility" in page.lower()


def test_each_audience_page_lists_only_listings_that_state_eligibility(app, client):
    with app.app_context():
        for path, code in ((PK, "PK"), (IN, "IN")):
            spec = GR.LANDINGS[path.lstrip("/")]
            items = GR.landing_items(spec)
            assert items
            for o in items:
                codes = set(o["eligible_countries"].strip(",").split(","))
                assert codes & {code, "ALL"}, (path, o["slug"], o["eligible_countries"])
                assert o["verification_status"] in ("verified", "partially_verified")
    pk = client.get(PK).get_data(as_text=True)
    ind = client.get(IN).get_data(as_text=True)
    assert "LUMS National Outreach Programme" in pk and "LUMS National Outreach Programme" not in ind        # Pakistan only
    assert "NL Scholarship at Wageningen" in ind and "NL Scholarship at Wageningen" not in pk                  # names India, not Pakistan
    assert "Gates Cambridge" in pk and "Gates Cambridge" in ind                                                  # names both
    assert "KU Leuven" in pk and "KU Leuven" in ind                                                              # all nationalities


def test_unchecked_listings_never_join_an_audience_page(app, client):
    with app.app_context():
        execute("UPDATE opportunities SET verification_status = 'awaiting' WHERE slug = ?", (SEED[18]["slug"],))
        slugs = {o["slug"] for o in GR.landing_items(GR.LANDINGS[PK.lstrip("/")])}
        assert SEED[18]["slug"] not in slugs


def test_below_the_minimum_the_old_redirect_applies_and_nothing_links_to_the_page(app, client):
    clear_eligibility(app, keep=5)
    for path in (PK, IN):
        r = client.get(path)
        assert r.status_code == 302 and r.headers["Location"].endswith(INTL), path    # temporary: the page returns with enough listings
        assert path not in sitemap_urls(client)
    home = client.get("/").get_data(as_text=True) + client.get("/scholarships-for-international-students").get_data(as_text=True)
    assert PK not in hrefs(home) and IN not in hrefs(home)
    gates = client.get("/scholarships/" + SEED[0]["slug"]).get_data(as_text=True)
    assert PK not in hrefs(gates) and IN not in hrefs(gates)


def test_closing_deadlines_remove_the_page_until_new_listings_arrive(app, client):
    assert client.get(PK).status_code == 200
    with app.app_context():
        past = iso_utc(utcnow() - timedelta(days=3))
        execute("UPDATE opportunities SET deadline_utc = ? WHERE eligible_countries <> ''", (past,))
    assert client.get(PK).status_code == 302
    with app.app_context():
        # a new checked listing that states eligibility is enough once there are 8 of them
        base = query("SELECT * FROM opportunities WHERE eligible_countries <> '' ORDER BY id LIMIT 1", one=True)
        for n in range(8):
            d = {c: base[c] for c in base.keys() if c != "id"}
            d.update(slug=f"audience-test-{n}", dedupe_key=f"audience-test-{n}", deadline_utc=iso_utc(utcnow() + timedelta(days=30)),
                     eligible_countries=",ALL,", recurring=0, next_cycle_note="")
            execute(f"INSERT INTO opportunities ({','.join(d)}) VALUES ({','.join('?' * len(d))})", list(d.values()))
    assert client.get(PK).status_code == 200 and PK in sitemap_urls(client)


def test_listing_pages_link_to_audience_pages_they_belong_to(client):
    gates = hrefs(client.get("/scholarships/" + SEED[0]["slug"]).get_data(as_text=True))
    lums = hrefs(client.get("/scholarships/" + SEED[18]["slug"]).get_data(as_text=True))
    assert PK in gates and IN in gates
    assert PK in lums and IN not in lums


def test_listing_page_shows_who_may_apply_exactly_as_recorded(client):
    gates = client.get("/scholarships/" + SEED[0]["slug"]).get_data(as_text=True)
    assert re.search(r"Open to</dt><dd>Pakistan, India", gates)
    leuven = client.get("/scholarships/" + SEED[55]["slug"]).get_data(as_text=True)
    assert "All nationalities (see eligibility for any exception)" in leuven
    other = client.get("/scholarships/" + SEED[2]["slug"]).get_data(as_text=True)
    assert "Open to</dt>" not in other                                  # silence stays silent


def test_the_guide_that_links_to_the_page_now_reaches_a_real_page(client):
    guide = client.get("/guides/scholarships-for-pakistani-students-how-to-plan").get_data(as_text=True)
    assert PK in hrefs(guide)
    assert client.get(PK).status_code == 200


# ---------------------------------------------------------------- admin

def test_admin_saves_the_recorded_nationalities(client, app):
    login(client)
    token = csrf_from(client.get("/admin/opportunities/new/scholarship").get_data(as_text=True))
    form = {
        "_csrf": token, "title": "Example Fellowship for Postgraduate Study 2027", "organization": "Example Foundation",
        "country_code": "DE", "education_levels": "masters", "summary": "A fellowship used to test the nationality field.",
        "official_source_url": "https://example.org/fellowship", "status": "pending", "eligible_countries": ["PK", "IN", "XX"],
    }
    r = client.post("/admin/opportunities/new/scholarship", data=form)
    assert r.status_code == 302
    with app.app_context():
        row = query("SELECT eligible_countries FROM opportunities WHERE title LIKE 'Example Fellowship%'", one=True)
        assert row["eligible_countries"] == ",PK,IN,"                    # unknown codes are dropped, never stored
    form.update(eligible_countries=["ALL"], title="Quokka Doctoral Bursary for Marine Research", organization="Quokka Trust",
                official_source_url="https://quokka.example.net/bursary", summary="A bursary used to test the all-nationalities choice.")
    assert client.post("/admin/opportunities/new/scholarship", data=form).status_code == 302
    with app.app_context():
        assert query("SELECT eligible_countries FROM opportunities WHERE title LIKE 'Quokka%'", one=True)["eligible_countries"] == ",ALL,"
    edit = client.get("/admin/opportunities/new/scholarship").get_data(as_text=True)
    assert 'name="eligible_countries"' in edit and "Leave empty when it does not say" in edit


# ---------------------------------------------------------------- no-IELTS page keeps its rule

def test_no_ielts_page_stays_hidden_until_listings_state_it(app, client):
    page = client.get("/scholarships-without-ielts").get_data(as_text=True)
    assert 'content="noindex' in page and "/scholarships-without-ielts" not in sitemap_urls(client)
    title = htmllib.unescape(re.search(r"<title>(.*?)</title>", page, re.S).group(1))
    assert title == "Scholarships without IELTS | Scholar Career"
    with app.app_context():
        ids = [r["id"] for r in query("SELECT id FROM opportunities WHERE kind = 'scholarship' ORDER BY id LIMIT 3")]
        for i in ids:
            execute("UPDATE opportunities SET language_req = 'ielts_not_required', deadline_utc = '2999-01-01T00:00:00Z' WHERE id = ?", (i,))
    assert "/scholarships-without-ielts" in sitemap_urls(client)
    assert 'content="noindex' not in client.get("/scholarships-without-ielts").get_data(as_text=True)


# ---------------------------------------------------------------- Google integrations are untouched

def test_google_tags_are_identical_on_the_new_pages(client):
    want = BASE["default"]["/opportunities-in/germany"][1]            # another landing page: same layout, same tags
    for path in (PK, IN, "/scholarships/" + SEED[0]["slug"]):
        r = client.get(path)
        fp = GG.fingerprint(r.get_data(as_text=True), r.headers.get("Content-Security-Policy", ""))
        fp.pop("google_hosts")                                          # a listing may link to a Google Form as content
        ref = {k: v for k, v in want.items() if k != "google_hosts"}
        assert fp == ref, path
    assert client.get("/ads.txt").status_code == 404
    robots = client.get("/robots.txt").get_data(as_text=True)
    assert "Sitemap: https://example.org/sitemap.xml" in robots and "Disallow: /admin" in robots
