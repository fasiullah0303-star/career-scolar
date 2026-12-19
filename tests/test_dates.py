"""Priority 3: published and modified dates mean the same thing in the page, its JSON-LD and the sitemap."""
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from app import create_app
from app import opportunities as O
from app.db import MIGRATIONS_DIR, execute, query
from app.utils import iso_utc

SITE = "https://example.org"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", SITE)
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    return app


def ld_nodes(html):
    out = []
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        data = json.loads(raw)
        out += data.get("@graph", [data])
    return out


def node(html, kind):
    return next((n for n in ld_nodes(html) if n.get("@type") == kind), None)


def lastmods(client):
    root = ET.fromstring(client.get("/sitemap.xml").get_data(as_text=True))
    return {u.find("s:loc", NS).text: (u.find("s:lastmod", NS).text if u.find("s:lastmod", NS) is not None else None)
            for u in root.findall("s:url", NS)}


def a_listing(app, kind="scholarship", **where):
    with app.app_context():
        return query("SELECT * FROM opportunities WHERE kind = ? AND status = 'published' AND deadline_utc > ? AND published_date IS NOT NULL "
                     "ORDER BY id LIMIT 1", (kind, iso_utc()), one=True)


# ---------------------------------------------------------------- listings: the page, its JSON-LD and the sitemap agree

def test_a_listing_nobody_edited_claims_no_modification_date(app):
    c = app.test_client()
    row = a_listing(app)
    html = c.get(f"/scholarships/{row['slug']}").get_data(as_text=True)
    page = node(html, "WebPage")
    assert "dateModified" not in page                                    # it was imported, not modified
    assert page["datePublished"] == row["published_date"]                # the official publication date it shows
    assert "page last updated" not in html
    assert lastmods(c)[f"{SITE}/scholarships/{row['slug']}"] is None


def test_published_date_in_the_page_and_in_json_ld_are_the_same_real_date(app):
    c = app.test_client()
    checked = {"with": 0, "without": 0}
    with app.app_context():
        rows = query("SELECT * FROM opportunities WHERE status = 'published' AND deadline_utc > ? ORDER BY id", (iso_utc(),))
    for r in rows[::7]:
        section = "scholarships" if r["kind"] == "scholarship" else ("internships" if r["job_category"] == "internship" else "jobs")
        html = c.get(f"/{section}/{r['slug']}").get_data(as_text=True)
        page = node(html, "WebPage")
        visible = re.search(r"<span>Published</span>([^<]+)</li>", html)
        if r["published_date"] and r["published_date"] <= iso_utc()[:10]:
            assert page["datePublished"] == r["published_date"], r["slug"]
            assert visible, r["slug"]                                    # shown on the page ...
            assert O.human_date(r["published_date"]) == visible.group(1).strip(), r["slug"]   # ... as that same date
            checked["with"] += 1
        else:
            assert "datePublished" not in page and not visible, r["slug"]  # unknown: not invented, not shown
            checked["without"] += 1
        assert "dateModified" not in page
    assert checked["with"] > 20


def test_a_real_edit_sets_the_modification_date_everywhere(app):
    c = app.test_client()
    row = a_listing(app)
    with app.app_context():
        execute("UPDATE opportunities SET eligibility = eligibility || ' Updated rule.' WHERE id = ?", (row["id"],))
    today = iso_utc()[:10]
    html = c.get(f"/scholarships/{row['slug']}").get_data(as_text=True)
    assert node(html, "WebPage")["dateModified"] == today
    assert "page last updated" in html
    assert lastmods(c)[f"{SITE}/scholarships/{row['slug']}"] == today
    assert node(html, "WebPage")["datePublished"] == row["published_date"]     # the publication date is untouched


def test_saving_without_changing_anything_is_not_a_modification(app):
    row = a_listing(app)
    with app.app_context():
        execute("UPDATE opportunities SET title = title, summary = summary, deadline_date = deadline_date, updated_at = ? WHERE id = ?",
                (iso_utc(), row["id"]))                                   # what an admin "Save" with no edits does to the row
        after = query("SELECT content_modified_at FROM opportunities WHERE id = ?", (row["id"],), one=True)
    assert after["content_modified_at"] is None


@pytest.mark.parametrize("change", [
    "status = 'published'",
    "last_verified_at = '2026-12-13T00:00:00Z', verification_status = 'verified'",
    "meta_title = 'A different title tag', meta_description = 'A different description'",
    "featured = 1",
    "view_count = view_count + 1",
    "ai_written_at = '2026-12-14T00:00:00Z'",
])
def test_changes_a_reader_does_not_see_are_not_modifications(app, change):
    row = a_listing(app)
    with app.app_context():
        execute(f"UPDATE opportunities SET {change}, updated_at = ? WHERE id = ?", (iso_utc(), row["id"]))
        after = query("SELECT content_modified_at FROM opportunities WHERE id = ?", (row["id"],), one=True)
    assert after["content_modified_at"] is None


@pytest.mark.parametrize("column, value", [
    ("deadline_date", "2027-03-01"), ("summary", "A new summary."), ("application_url", "https://example.org/apply"),
    ("faq", "Q: New?\nA: Yes."), ("funding_coverage", "Full tuition."), ("published_date", "2026-12-01"),
])
def test_changes_a_reader_sees_are_modifications(app, column, value):
    row = a_listing(app)
    with app.app_context():
        execute(f"UPDATE opportunities SET {column} = ? WHERE id = ?", (value, row["id"]))
        after = query("SELECT content_modified_at FROM opportunities WHERE id = ?", (row["id"],), one=True)
    assert re.match(r"\d{4}-\d\d-\d\dT", after["content_modified_at"] or ""), column


def test_the_admin_save_path_stamps_a_real_edit_and_only_a_real_edit(app):
    row = a_listing(app)
    with app.app_context():
        data = {c: row[c] for c in O.FIELDS}
        O.save(data, row["id"])                                              # saved unchanged
        assert query("SELECT content_modified_at FROM opportunities WHERE id = ?", (row["id"],), one=True)["content_modified_at"] is None
        data["overview"] = (row["overview"] or "") + " Corrected sentence."
        O.save(data, row["id"])
        assert query("SELECT content_modified_at FROM opportunities WHERE id = ?", (row["id"],), one=True)["content_modified_at"]


def test_the_sitemap_no_longer_shows_one_date_for_every_listing(app):
    sm = lastmods(app.test_client())
    listing_urls = [u for u in sm if re.match(rf"{SITE}/(scholarships|jobs)/", u)]
    assert len(listing_urls) > 300
    assert {sm[u] for u in listing_urls} == {None}                         # nothing was edited after import
    guide_dates = {sm[u] for u in sm if u.startswith(f"{SITE}/guides/") and u != f"{SITE}/guides"}
    assert len(guide_dates) > 1 and None not in guide_dates                # each guide: the day it was published
    assert sm[f"{SITE}/scholarships"] and sm[f"{SITE}/"]                  # list pages did change when listings were added


# ---------------------------------------------------------------- guides

def test_guide_dates_are_the_publication_date_and_a_real_edit(app):
    c = app.test_client()
    with app.app_context():
        g = query("SELECT * FROM guides WHERE status = 'published' ORDER BY id LIMIT 1", one=True)
    html = c.get(f"/guides/{g['slug']}").get_data(as_text=True)
    art = node(html, "Article")
    assert art["datePublished"] == g["published_at"][:10] and "dateModified" not in art
    assert "· Updated" not in html and lastmods(c)[f"{SITE}/guides/{g['slug']}"] == g["published_at"][:10]
    with app.app_context():
        execute("UPDATE guides SET body = body || ' A corrected paragraph.', updated_at = ? WHERE id = ?", (iso_utc(), g["id"]))
    today = iso_utc()[:10]
    html = c.get(f"/guides/{g['slug']}").get_data(as_text=True)
    art = node(html, "Article")
    assert art["dateModified"] == today and art["datePublished"] == g["published_at"][:10]
    if g["published_at"][:10] != today:
        assert "· Updated" in html
    assert lastmods(c)[f"{SITE}/guides/{g['slug']}"] == today


def test_a_guide_save_that_changes_no_text_is_not_a_modification(app):
    with app.app_context():
        g = query("SELECT * FROM guides ORDER BY id LIMIT 1", one=True)
        execute("UPDATE guides SET title = ?, body = ?, summary = ?, updated_at = ?, meta_description = ? WHERE id = ?",
                (g["title"], g["body"], g["summary"], iso_utc(), "another meta description", g["id"]))
        assert query("SELECT content_modified_at FROM guides WHERE id = ?", (g["id"],), one=True)["content_modified_at"] is None


# ---------------------------------------------------------------- hubs

def test_a_list_page_changes_when_a_listing_is_added_or_edited(app):
    c = app.test_client()
    with app.app_context():
        execute("UPDATE opportunities SET created_at = '2026-01-01T00:00:00Z', content_modified_at = NULL")
    sm = lastmods(c)
    assert sm[f"{SITE}/scholarships"] == "2026-01-01"
    row = a_listing(app)
    with app.app_context():
        execute("UPDATE opportunities SET funding_coverage = 'Full tuition and a stipend.' WHERE id = ?", (row["id"],))
    assert lastmods(c)[f"{SITE}/scholarships"] == iso_utc()[:10]


def test_landing_page_json_ld_modified_date_follows_its_listings(app):
    c = app.test_client()
    with app.app_context():
        execute("UPDATE opportunities SET created_at = '2026-02-02T00:00:00Z', content_modified_at = NULL")
    html = c.get("/fully-funded-scholarships").get_data(as_text=True)
    page = node(html, "CollectionPage")
    if page:                                                                 # indexable landing page
        assert page["dateModified"] == "2026-02-02" and "datePublished" not in page


# ---------------------------------------------------------------- migration 013 on a database that already has history

def build_db_at_012(path):
    con = sqlite3.connect(path)
    for f in sorted(MIGRATIONS_DIR.glob("*.sql")):
        if f.stem < "013_content_dates":
            con.executescript(f.read_text(encoding="utf-8"))
    return con


def test_migration_013_keeps_proven_edits_and_invents_nothing(tmp_path):
    con = build_db_at_012(str(tmp_path / "old.db"))
    cols = "kind, slug, title, organization, dedupe_key, status, created_at, updated_at, discovered_at"
    con.execute(f"INSERT INTO opportunities ({cols}) VALUES ('scholarship', 'untouched', 'A', 'Org', 'k1', 'published', '2026-12-14T10:00:00Z', '2026-12-14T10:00:00Z', '2026-12-14T10:00:00Z')")
    con.execute(f"INSERT INTO opportunities ({cols}) VALUES ('scholarship', 'edited', 'B', 'Org', 'k2', 'published', '2026-12-01T10:00:00Z', '2026-12-05T09:30:00Z', '2026-12-01T10:00:00Z')")
    con.execute("INSERT INTO guides (slug, title, category, status, published_at, updated_at) VALUES ('g', 'G', 'career', 'published', '2026-11-30', '2026-12-14T10:00:00Z')")
    con.commit()
    before = {r[0]: r[1:] for r in con.execute("SELECT slug, title, created_at, updated_at, status FROM opportunities")}
    con.executescript((MIGRATIONS_DIR / "013_content_dates.sql").read_text(encoding="utf-8"))
    got = dict(con.execute("SELECT slug, content_modified_at FROM opportunities").fetchall())
    assert got == {"untouched": None, "edited": "2026-12-05T09:30:00Z"}
    assert con.execute("SELECT content_modified_at FROM guides").fetchone()[0] is None   # nothing proves a guide was edited
    after = {r[0]: r[1:] for r in con.execute("SELECT slug, title, created_at, updated_at, status FROM opportunities")}
    assert before == after                                                   # no existing value changed
    con.close()


def test_migration_013_is_additive_only():
    sql = (MIGRATIONS_DIR / "013_content_dates.sql").read_text(encoding="utf-8")
    body = "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))
    assert not re.search(r"\b(DROP|DELETE|TRUNCATE)\b", body, re.I)
    assert len(re.findall(r"ALTER TABLE \w+ ADD COLUMN content_modified_at TEXT;", body)) == 2
