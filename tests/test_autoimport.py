"""Automatic import and expiry: feed parsing, what gets stored, deletion rules and the daily trigger."""
from datetime import timedelta

import pytest

from app import autoimport as AI
from app.db import connect, query
from app.utils import iso_utc, utcnow
from tests.test_app import app, client, csrf_from, login  # noqa: F401  (shared fixtures and helpers)

TODAY = utcnow().date()
FUTURE = (TODAY + timedelta(days=40)).strftime("%d %B %Y")
PAST = (TODAY - timedelta(days=20)).strftime("%d %B %Y")
LATER = (TODAY + timedelta(days=120)).isoformat()

RSS = f"""<?xml version="1.0"?><rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/"><channel><title>Example University Jobs</title>
<item><title>Lecturer in Statistics</title><link>https://jobs.example.ac.uk/vacancy/1001</link>
<description>&lt;p&gt;We seek a lecturer to teach statistics. Closing date: {FUTURE}. Salary is not stated here.&lt;/p&gt;</description>
<pubDate>{TODAY.strftime('%a, %d %b %Y')} 09:00:00 GMT</pubDate></item>
<item><title>Postdoctoral Researcher in Machine Learning</title><link>https://jobs.example.ac.uk/vacancy/1002</link>
<description>Join our group working on learning theory.</description><dc:creator>School of Computing</dc:creator></item>
<item><title>Technician, expired post</title><link>https://jobs.example.ac.uk/vacancy/1003</link><description>Applications close on {PAST}.</description></item>
<item><title>No link here at all</title><description>Something</description></item>
</channel></rss>""".encode()

ATOM = f"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"><title>Funder news</title>
<entry><title>Fully funded Master's scholarships for 2027 intake</title><link rel="alternate" href="https://funder.example.org/awards/2027"/>
<summary>Fully funded awards for master's students. Apply by {LATER} through the portal.</summary><updated>2026-11-30T10:00:00Z</updated>
<author><name>Example Foundation</name></author></entry></feed>""".encode()


@pytest.fixture
def fake_fetch(monkeypatch):
    pages = {}
    monkeypatch.setattr(AI, "fetch", lambda url: pages[url])
    return pages


def configure(app, feeds, **extra):
    with app.app_context():
        AI.put_setting("import_feeds", feeds)
        for k, v in extra.items():
            AI.put_setting(k, v)


def listings(app, where="source_type = 'import'"):
    with app.app_context():
        return [dict(r) for r in query(f"SELECT * FROM opportunities WHERE {where} ORDER BY id")]


def test_source_lines_are_validated():
    ok, bad = AI.parse_sources("job | https://a.example/feed | country=GB | org=Uni\n# note\nscholarship | https://b.example/rss")
    assert not bad and ok[0] == {"type": "job", "url": "https://a.example/feed", "country": "GB", "org": "Uni"}
    _, bad = AI.parse_sources("blog | https://a.example\njob | http://insecure.example\njob | https://x.example | country=ZZ")
    assert len(bad) == 3


def test_feed_is_refused_if_it_has_a_doctype():
    with pytest.raises(ValueError):
        AI.parse_feed(b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><rss><channel/></rss>')


def test_deadline_is_only_read_next_to_a_deadline_word():
    assert AI.find_deadline("Closing date: 5 March 2027", TODAY.replace(year=2026, month=12, day=1)).isoformat() == "2027-03-05"
    assert AI.find_deadline("Apply by March 5th, 2027", TODAY.replace(year=2026, month=12, day=1)).isoformat() == "2027-03-05"
    assert AI.find_deadline("Published on 5 March 2027, a great programme") is None
    assert AI.find_deadline("Closing date: 5 March 1999") is None


def test_import_stores_only_what_the_source_says(app, fake_fetch):
    fake_fetch["https://jobs.example.ac.uk/rss"] = RSS
    configure(app, "job | https://jobs.example.ac.uk/rss | country=GB")
    with app.app_context():
        report = AI.run_import()
    assert report["added"] == 2 and report["expired"] == 1 and report["skipped"] == 1
    rows = {r["official_source_url"]: r for r in listings(app)}
    a = rows["https://jobs.example.ac.uk/vacancy/1001"]
    assert a["kind"] == "job" and a["country_code"] == "GB" and a["status"] == "published"
    assert a["deadline_date"] == (TODAY + timedelta(days=40)).isoformat()
    assert a["verification_status"] == "awaiting" and a["application_url"] == "" and a["salary_text"] == ""
    assert a["published_date"] == TODAY.isoformat()
    b = rows["https://jobs.example.ac.uk/vacancy/1002"]
    assert b["deadline_date"] is None and b["job_category"] == "postdoc" and b["organization"] == "School of Computing"


def test_second_run_adds_nothing_and_deleted_items_stay_deleted(app, fake_fetch):
    fake_fetch["https://jobs.example.ac.uk/rss"] = RSS
    configure(app, "job | https://jobs.example.ac.uk/rss | country=GB")
    with app.app_context():
        AI.run_import()
        again = AI.run_import()
        assert again["added"] == 0 and again["duplicates"] == 2
        from app.db import execute
        execute("DELETE FROM opportunities WHERE source_type = 'import'")  # e.g. removed after it expired
        assert AI.run_import()["added"] == 0  # remembered in import_seen


def test_atom_scholarship_and_internship_and_review_mode(app, fake_fetch):
    fake_fetch["https://funder.example.org/atom"] = ATOM
    configure(app, "scholarship | https://funder.example.org/atom\ninternship | https://funder.example.org/atom", import_publish="no")
    with app.app_context():
        AI.run_import()
    rows = listings(app)
    s = [r for r in rows if r["kind"] == "scholarship"][0]
    assert s["status"] == "pending" and s["education_levels"] == ",masters," and s["funding_types"] == ",fully_funded,"
    assert s["is_worldwide"] == 1 and s["deadline_date"] == LATER and s["organization"] == "Example Foundation"
    assert len(rows) == 1  # the same address is not added twice as an internship


def test_one_broken_source_does_not_stop_the_rest(app, fake_fetch):
    fake_fetch["https://jobs.example.ac.uk/rss"] = RSS
    configure(app, "job | https://broken.example/feed\njob | https://jobs.example.ac.uk/rss")
    with app.app_context():
        report = AI.run_import()
    assert report["added"] == 2 and any("FAILED" in l for l in report["lines"])


def test_expired_listings_are_deleted_by_scope(app):
    from app.db import execute
    old = iso_utc(utcnow() - timedelta(days=10))
    soon = iso_utc(utcnow() - timedelta(days=1))
    with app.app_context():
        base = query("SELECT * FROM opportunities WHERE status = 'published' LIMIT 1", one=True)
        keep_manual = base["id"]
        def clone(src, slug, deadline, created="2026-01-01T00:00:00Z", **kw):
            cols = [c for c in base.keys() if c not in ("id",)]
            vals = [base[c] for c in cols]
            d = dict(zip(cols, vals)); d.update(slug=slug, dedupe_key=slug, deadline_utc=deadline, source_type=src, created_at=created, recurring=0, next_cycle_note="", **kw)
            execute(f"INSERT INTO opportunities ({','.join(d)}) VALUES ({','.join('?' * len(d))})", list(d.values()))
        clone("import", "imp-old", old)
        clone("import", "imp-recent", soon)                    # closed yesterday: kept for 3 days
        clone("import", "imp-nodate", None, created=iso_utc(utcnow() - timedelta(days=60)))
        clone("import", "imp-nodate-new", None, created=iso_utc(utcnow() - timedelta(days=2)))
        clone("manual", "man-old", old)
        AI.put_setting("expire_delete_days", "3")
        AI.put_setting("expire_scope", "imported")
        n = AI.prune_expired()
        slugs = {r["slug"] for r in query("SELECT slug FROM opportunities")}
        assert n == 2 and "imp-old" not in slugs and "imp-nodate" not in slugs
        assert {"imp-recent", "imp-nodate-new", "man-old"} <= slugs
        AI.put_setting("expire_scope", "all")
        AI.prune_expired()
        assert "man-old" not in {r["slug"] for r in query("SELECT slug FROM opportunities")}
        assert query("SELECT 1 FROM opportunities WHERE id = ?", (keep_manual,), one=True)  # open listings stay


def test_daily_claim_is_won_once(app):
    with app.app_context():
        AI.put_setting("import_last_run", "")
        assert AI.claim_daily_run() is True
        assert AI.claim_daily_run() is False
        AI.put_setting("import_last_run", iso_utc(utcnow() - timedelta(hours=30)))
        assert AI.claim_daily_run() is True


def test_run_all_saves_a_report(app, fake_fetch):
    fake_fetch["https://jobs.example.ac.uk/rss"] = RSS
    configure(app, "job | https://jobs.example.ac.uk/rss | country=GB")
    with app.app_context():
        text = AI.run_all()
        assert "Added 2" in text and AI.setting("import_last_report") == text and AI.setting("import_last_run")


def test_google_results_are_read(app, fake_fetch, monkeypatch):
    import json
    monkeypatch.setenv("GOOGLE_CSE_KEY", "k"); monkeypatch.setenv("GOOGLE_CSE_CX", "c")
    body = json.dumps({"items": [{"title": "Summer research internship 2027 at Example Lab", "link": "https://lab.example.org/intern",
                                  "snippet": f"Paid summer research internship. Deadline: {LATER}.", "displayLink": "lab.example.org"}]}).encode()
    monkeypatch.setattr(AI, "fetch", lambda url: body)
    with app.app_context():
        AI.put_setting("import_google_queries", "internship | summer research internship 2027")
        report = AI.run_import()
    assert report["added"] == 1
    row = listings(app)[0]
    assert row["job_category"] == "internship" and row["deadline_date"] == LATER


def test_admin_automation_page_saves_and_validates(client):
    login(client)
    page = client.get("/admin/automation").get_data(as_text=True)
    assert "Automatic import" in page and "Run the import now" in page
    token = csrf_from(page)
    bad = client.post("/admin/automation", data={"_csrf": token, "import_feeds": "blog | http://x", "expire_delete_days": "abc",
                                                 "import_keep_days": "45", "ai_write_per_run": "8"}).get_data(as_text=True)
    assert "start with scholarship, job or internship" in bad and "whole number" in bad
    ok = client.post("/admin/automation", data={"_csrf": token, "import_enabled": "yes", "import_publish": "no", "expire_scope": "all",
                                                "import_feeds": "job | https://jobs.example.ac.uk/rss | country=GB",
                                                "expire_delete_days": "5", "import_keep_days": "30",
                                                "ai_write_enabled": "yes", "ai_write_per_run": "5", "weekly_digest": "yes"})
    assert ok.status_code == 302
    again = client.get("/admin/automation").get_data(as_text=True)
    assert "jobs.example.ac.uk/rss" in again and 'value="5"' in again
    assert client.post("/admin/automation/prune", data={"_csrf": token}).status_code == 302


def test_automation_pages_need_a_login(client):
    assert client.get("/admin/automation").status_code in (302, 401)
