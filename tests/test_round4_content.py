"""Round 4: link and category corrections, job summaries without the repeated title, corrections never loop or overwrite edits."""
import glob
import json

from app import bootstrap
from app.db import execute, query
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

SEED = json.loads((bootstrap.SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))
R4 = json.loads((bootstrap.SEED_DIR / "listing_corrections_r4.json").read_text(encoding="utf-8"))
ALL_ROWS = [r for f in sorted(glob.glob(str(bootstrap.SEED_DIR / "listing_corrections*.json")))
            for r in json.loads(open(f, encoding="utf-8").read())]


def test_every_correction_row_changes_something():
    """A row whose old value equals its new value would match on every start and report a change forever."""
    assert all(r["old"] != r["new"] for r in ALL_ROWS)


def test_round4_rows_use_only_known_columns():
    assert {r["field"] for r in R4} <= bootstrap.CORRECTABLE
    assert {"application_url", "job_category"} <= {r["field"] for r in R4}


def test_seed_matches_the_final_value_of_every_correction():
    by_slug = {x["slug"]: x for x in SEED}
    last = {}
    for r in ALL_ROWS:
        last[(r["slug"], r["field"])] = r["new"]
    for (slug, field), new in last.items():
        if slug in by_slug and isinstance(by_slug[slug].get(field), str):  # list columns are stored as comma strings
            assert by_slug[slug][field] == new, (slug, field)


def test_no_apply_link_is_plain_http_except_the_one_we_could_not_replace():
    plain = [x["slug"] for x in SEED if (x.get("application_url") or "").startswith("http://")]
    assert len(plain) <= 1, plain  # Tsinghua publishes no https version of its application page


def test_job_category_fixes(app, client):
    by_slug = {x["slug"]: x for x in SEED}
    cats = {r["slug"]: r["new"] for r in R4 if r["field"] == "job_category"}
    assert cats
    for slug, cat in cats.items():
        assert by_slug[slug]["job_category"] == cat
        with app.app_context():
            assert query("SELECT job_category FROM opportunities WHERE slug = ?", (slug,), one=True)[0] == cat
        assert client.get(f"/jobs/{slug}").status_code == 200


def test_round4_summaries_do_not_repeat_the_title_and_organisation():
    by_slug = {x["slug"]: x for x in SEED}
    for r in R4:
        if r["field"] != "summary":
            continue
        x = by_slug[r["slug"]]
        assert not x["summary"].startswith(x["title"][:30]), r["slug"]
        assert len(x["summary"]) <= 330, r["slug"]


def test_round4_corrections_apply_once_and_keep_admin_edits(app):
    rows = [r for r in R4 if r["field"] == "summary"]
    victim, edited = rows[0], rows[1]
    with app.app_context():
        execute("UPDATE opportunities SET summary = ? WHERE slug = ?", (victim["old"], victim["slug"]))
        execute("UPDATE opportunities SET summary = 'Typed by the owner' WHERE slug = ?", (edited["slug"],))
        link = next(r for r in R4 if r["field"] == "application_url")
        execute("UPDATE opportunities SET application_url = ? WHERE slug = ?", (link["old"], link["slug"]))
        assert bootstrap.apply_listing_corrections() == 2
        assert query("SELECT summary FROM opportunities WHERE slug = ?", (victim["slug"],), one=True)[0] == victim["new"]
        assert query("SELECT summary FROM opportunities WHERE slug = ?", (edited["slug"],), one=True)[0] == "Typed by the owner"
        assert query("SELECT application_url FROM opportunities WHERE slug = ?", (link["slug"],), one=True)[0] == link["new"]
        assert bootstrap.apply_listing_corrections() == 0
        assert bootstrap.apply_data_fixes() == 0


def test_time_zone_labels_for_zones_used_by_listings_stay_short():
    from app import taxonomy as T
    assert T.tz_display("Europe/Amsterdam") == "Amsterdam time"
    assert T.tz_display("Asia/Tokyo") == "Tokyo time"
    assert T.tz_display("Etc/GMT-8") == "UTC+8"


# ---------------------------------------------------------------- HTTPS settings when APP_ENV was not set


def _app_with(monkeypatch, tmp_path, site_url, env=None):
    from app import create_app
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", site_url)
    if env:
        monkeypatch.setenv("APP_ENV", env)
    else:
        monkeypatch.delenv("APP_ENV", raising=False)
    return create_app({"TESTING": True})


def test_public_https_site_url_gets_secure_cookies_and_hsts_even_without_app_env(monkeypatch, tmp_path):
    app = _app_with(monkeypatch, tmp_path, "https://scholarcareer.com")
    assert app.config["SESSION_COOKIE_SECURE"] is True
    hsts = app.test_client().get("/robots.txt").headers.get("Strict-Transport-Security")
    assert hsts == "max-age=31536000"  # no includeSubDomains unless APP_ENV=production says the owner opted in


def test_production_env_keeps_include_subdomains(monkeypatch, tmp_path):
    app = _app_with(monkeypatch, tmp_path, "https://scholarcareer.com", env="production")
    assert app.config["SESSION_COOKIE_SECURE"] is True
    assert "includeSubDomains" in app.test_client().get("/robots.txt").headers["Strict-Transport-Security"]


def test_local_development_stays_plain_http(monkeypatch, tmp_path):
    app = _app_with(monkeypatch, tmp_path, "http://localhost:5000")
    assert app.config["SESSION_COOKIE_SECURE"] is False
    assert "Strict-Transport-Security" not in app.test_client().get("/robots.txt").headers


# ---------------------------------------------------------------- listings without a confirmed document list


def test_placeholder_document_text_is_never_shown_as_a_checklist(client):
    from app.opportunities import PLACEHOLDER_DOCUMENTS
    n = 0
    for x in SEED:
        if (x.get("required_documents") or "").strip() not in PLACEHOLDER_DOCUMENTS:
            continue
        kind = {"scholarship": "scholarships", "job": "jobs", "internship": "internships"}.get(x["kind"], "jobs")
        r = client.get(f"/{kind}/{x['slug']}")
        if r.status_code != 200:
            r = client.get(f"/jobs/{x['slug']}")
        page = r.get_data(as_text=True)
        assert "Read it before you start" not in page, x["slug"]
        assert "We have not confirmed a document list" in page, x["slug"]
        n += 1
        if n >= 12:
            break
    assert n


def test_listing_with_a_real_document_list_still_shows_it(client):
    page = client.get("/internships/tigp-international-internship-program-tigp-iip-2027-academia-sinica").get_data(as_text=True)
    assert "Statement of Purpose" in page and "We have not confirmed a document list" not in page


# ---------------------------------------------------------------- headings and expired-page structure


def test_every_sitemap_page_has_one_h1_and_no_skipped_heading_level(client):
    import re
    urls = re.findall(r"<loc>https://example.org(/[^<]*)</loc>", client.get("/sitemap.xml").get_data(as_text=True))
    assert len(urls) > 100
    problems = []
    for u in urls:
        body = re.sub(r"<script.*?</script>", "", client.get(u).get_data(as_text=True), flags=re.S)
        levels = [int(h) for h in re.findall(r"<h([1-6])[ >]", body)]
        if levels.count(1) != 1:
            problems.append((u, "h1 count", levels.count(1)))
        prev = 0
        for lv in levels:
            if prev and lv > prev + 1:
                problems.append((u, f"h{prev} -> h{lv}"))
                break
            prev = lv
    assert not problems, problems[:5]


def test_about_page_says_the_site_is_independent_and_links_the_disclaimer(client):
    import re
    page = client.get("/about").get_data(as_text=True)
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
    assert "independent information site" in text and "isn't affiliated with the universities" in text
    assert 'href="/disclaimer"' in page
