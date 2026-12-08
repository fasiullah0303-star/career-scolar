"""Audit fixes: publication dates are never in the future, internship breadcrumbs agree, trailing slashes redirect."""
import json
import re

from app import bootstrap
from app.db import execute, query
from app.utils import iso_utc
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

RELIC = "relic-erasmus-mundus-joint-master-in-responsible-leadership-in-cultura"
TIGP = "tigp-international-internship-program-tigp-iip-2027-academia-sinica"


def ld_nodes(page):
    out = []
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        data = json.loads(block)
        out += data.get("@graph", [data])
    return out


def test_no_seed_listing_has_a_future_publication_date():
    seed = json.loads((bootstrap.SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))
    today = iso_utc()[:10]
    assert [x["slug"] for x in seed if x.get("published_date") and x["published_date"] > today] == []


def test_opening_dates_are_shown_as_opening_dates(app, client):
    with app.app_context():
        row = query("SELECT published_date, opens_date FROM opportunities WHERE slug = ?", (RELIC,), one=True)
        assert row["published_date"] is None and row["opens_date"] == "2027-01-15"
    page = client.get(f"/scholarships/{RELIC}").get_data(as_text=True)
    assert "<span>Published</span>" not in page
    assert "Applications open" in page and "15 Jan 2027" in page


def test_a_future_published_date_is_never_displayed(app, client):
    with app.app_context():
        execute("UPDATE opportunities SET published_date = '2999-01-01' WHERE slug = ?", (RELIC,))
    page = client.get(f"/scholarships/{RELIC}").get_data(as_text=True)
    assert "<span>Published</span>" not in page and "2999" not in page


def test_data_fix_updates_only_untouched_fields(app):
    with app.app_context():
        execute("UPDATE opportunities SET published_date = '2027-01-15', opens_date = NULL WHERE slug = ?", (RELIC,))
        execute("UPDATE opportunities SET published_date = '2026-12-01', opens_date = '2026-12-20' WHERE slug = ?", (TIGP,))
        bootstrap.apply_data_fixes()
        r = query("SELECT published_date, opens_date FROM opportunities WHERE slug = ?", (RELIC,), one=True)
        assert (r["published_date"], r["opens_date"]) == (None, "2027-01-15")
        t = query("SELECT published_date, opens_date, important_dates FROM opportunities WHERE slug = ?", (TIGP,), one=True)
        assert (t["published_date"], t["opens_date"]) == ("2026-12-01", "2026-12-20")  # edited by hand: kept
        assert "GMT-8" not in t["important_dates"]


def test_internship_json_ld_breadcrumb_matches_the_visible_one(client):
    page = client.get(f"/jobs/{TIGP}").get_data(as_text=True)
    crumbs = [n for n in ld_nodes(page) if n["@type"] == "BreadcrumbList"][0]["itemListElement"]
    assert [c["name"] for c in crumbs][1] == "Research internships"
    assert crumbs[1]["item"].endswith("/research-internships")
    visible = re.search(r'<nav class="crumbs".*?</nav>', page, re.S).group(0)
    assert "Research internships" in visible


def test_job_breadcrumb_is_unchanged_for_a_university_job(client):
    page = client.get("/jobs").get_data(as_text=True)
    slug = next(s for s in re.findall(r'href="/jobs/([a-z0-9-]+)"', page))
    detail = client.get(f"/jobs/{slug}").get_data(as_text=True)
    crumbs = [n for n in ld_nodes(detail) if n["@type"] == "BreadcrumbList"][0]["itemListElement"]
    assert crumbs[1]["item"].endswith("/jobs")


def test_trailing_slash_redirects_permanently_when_the_page_exists(client):
    for path in ("/scholarships/", "/jobs/", f"/scholarships/{RELIC}/", "/guides/"):
        r = client.get(path)
        assert r.status_code == 301 and r.headers["Location"].endswith(path.rstrip("/")), path
    assert client.get("/scholarships/?country=PK").headers["Location"].endswith("/scholarships?country=PK")


def test_trailing_slash_on_a_missing_page_stays_404(client):
    assert client.get("/no-such-page/").status_code == 404
    assert client.get("/scholarships/does-not-exist/").status_code == 404


# ---------------------------------------------------------------- second round (found on the live site)

def test_time_zone_labels_are_readable_never_raw_codes():
    from app import taxonomy as T
    assert T.tz_display("Etc/GMT-8") == "UTC+8"      # POSIX sign: Etc/GMT-8 is UTC+8
    assert T.tz_display("Etc/GMT+5") == "UTC-5"
    assert T.tz_display("Europe/Amsterdam") == "Amsterdam time"
    assert T.tz_display("Asia/Karachi") == "Pakistan time"
    assert T.tz_display("") == ""


def test_no_listing_page_prints_a_raw_time_zone_code(client):
    page = client.get(f"/jobs/{TIGP}").get_data(as_text=True)
    assert "Etc/GMT" not in page and "UTC+8" in page
    assert "GMT-8" not in page


def test_tigp_page_has_real_documents_dates_and_distinct_links(client):
    page = client.get(f"/jobs/{TIGP}").get_data(as_text=True)
    assert "Published or opened" not in page and "<span>Published</span>" not in page
    assert "Applications open: 15 December 2026" in page
    assert "The official page lists the documents to submit" not in page
    assert "Statement of Purpose" in page and "Two letters of recommendation" in page
    src = re.search(r'id="sources".*?</section>', page, re.S).group(0)
    assert "tigp.sinica.edu.tw/archives/7a31198da5269cc7" in src and "tigpsip.apps.sinica.edu.tw/index.php" in src


def test_second_data_fix_changes_old_values_only(app):
    old_docs = "The official page lists the documents to submit. Read it before you start."
    with app.app_context():
        execute("UPDATE opportunities SET required_documents = ?, official_source_url = ?, important_dates = ? WHERE slug = ?",
                (old_docs, "https://tigpsip.apps.sinica.edu.tw/index.php", "- Published or opened: 15 December 2026", TIGP))
        execute("UPDATE opportunities SET required_documents = 'Typed by the owner' WHERE slug = ?", (RELIC,))
        bootstrap.apply_data_fixes()
        t = query("SELECT * FROM opportunities WHERE slug = ?", (TIGP,), one=True)
        assert "Statement of Purpose" in t["required_documents"] and "Applications open: 15 December 2026" in t["important_dates"]
        assert t["official_source_url"].startswith("https://tigp.sinica.edu.tw/")
        assert t["application_url"] == "https://tigpsip.apps.sinica.edu.tw/index.php"
        assert query("SELECT required_documents FROM opportunities WHERE slug = ?", (RELIC,), one=True)[0] == "Typed by the owner"
        before = query("SELECT required_documents, important_dates FROM opportunities WHERE slug = ?", (TIGP,), one=True)
        assert bootstrap.apply_data_fixes() == 0  # idempotent
