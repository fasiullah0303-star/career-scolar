"""Admin lifecycle of one listing and what visitors, crawlers and the sitemap see at each step."""
import re

from app.db import query
from tests.test_app import app, client, csrf_from, login  # noqa: F401  (shared fixtures)

FORM = {
    "title": "Lifecycle Test Lecturer", "organization": "Example University", "country_code": "PK", "job_category": "faculty",
    "summary": "A lecturer post used to test the admin lifecycle.", "official_source_url": "https://example.edu.pk/jobs/lifecycle",
    "application_url": "https://example.edu.pk/apply/lifecycle", "verification_status": "verified", "last_verified_at": "2026-11-30",
    "status": "published", "deadline_date": "2030-01-31", "deadline_tz": "Asia/Karachi", "published_date": "2026-11-01",
}


def _create(client):
    token = csrf_from(client.get("/admin/opportunities/new/job").get_data(as_text=True))
    r = client.post("/admin/opportunities/new/job", data={"_csrf": token, **FORM})
    assert r.status_code == 302
    row = query("SELECT id, slug FROM opportunities WHERE title = ?", (FORM["title"],), one=True)
    return row["id"], row["slug"]


def _edit(client, opp_id, **changes):
    token = csrf_from(client.get(f"/admin/opportunities/{opp_id}").get_data(as_text=True))
    r = client.post(f"/admin/opportunities/{opp_id}", data={"_csrf": token, **FORM, **changes})
    assert r.status_code == 302, r.get_data(as_text=True)[:400]


def _status(client, opp_id, status):
    token = csrf_from(client.get(f"/admin/opportunities/{opp_id}").get_data(as_text=True))
    assert client.post(f"/admin/opportunities/{opp_id}/status", data={"_csrf": token, "status": status}).status_code == 302


def _in_sitemap(client, slug):
    return f"/jobs/{slug}</loc>" in client.get("/sitemap.xml").get_data(as_text=True)


def _robots_meta(page):
    m = re.search(r'<meta name="robots" content="([^"]+)"', page)
    return m.group(1) if m else ""


def test_publish_unpublish_expire_reopen_delete(app, client):
    login(client)
    with app.app_context():
        opp_id, slug = _create(client)
    url = f"/jobs/{slug}"

    # published and open: indexable, in the sitemap, structured data, apply button
    page = client.get(url).get_data(as_text=True)
    assert client.get(url).status_code == 200 and "noindex" not in _robots_meta(page)
    assert _in_sitemap(client, slug)
    assert '"@type": "JobPosting"' in page or '"@type":"JobPosting"' in page
    assert "Apply on Official Website" in page

    # unpublished: gone for visitors, gone from the sitemap, still editable
    _status(client, opp_id, "pending")
    assert client.get(url).status_code == 404 and not _in_sitemap(client, slug)
    assert client.get(f"/admin/opportunities/{opp_id}").status_code == 200
    _status(client, opp_id, "published")
    assert client.get(url).status_code == 200 and _in_sitemap(client, slug)

    # deadline passed: page stays up for people who have the link, but it is marked closed, noindexed, out of the sitemap
    _edit(client, opp_id, deadline_date="2020-01-31")
    page = client.get(url).get_data(as_text=True)
    assert client.get(url).status_code == 200
    assert "noindex" in _robots_meta(page)
    assert not _in_sitemap(client, slug)
    assert "Apply on Official Website" not in page
    assert "31 Jan 2020" in page  # the original deadline stays visible
    assert "JobPosting" not in page

    # reopened with a new deadline: indexable again
    _edit(client, opp_id, deadline_date="2031-02-28")
    page = client.get(url).get_data(as_text=True)
    assert "noindex" not in _robots_meta(page) and _in_sitemap(client, slug)
    assert "Apply on Official Website" in page and "28 Feb 2031" in page

    # delete needs the typed confirmation; then the page is a real 404
    token = csrf_from(client.get(f"/admin/opportunities/{opp_id}").get_data(as_text=True))
    client.post(f"/admin/opportunities/{opp_id}/delete", data={"_csrf": token, "confirm": "no"})
    assert client.get(url).status_code == 200
    client.post(f"/admin/opportunities/{opp_id}/delete", data={"_csrf": token, "confirm": "delete"})
    assert client.get(url).status_code == 404 and not _in_sitemap(client, slug)


def test_a_listing_cannot_be_published_unverified(app, client):
    login(client)
    token = csrf_from(client.get("/admin/opportunities/new/job").get_data(as_text=True))
    r = client.post("/admin/opportunities/new/job", data={"_csrf": token, **FORM, "verification_status": "awaiting", "last_verified_at": ""})
    assert "Check the official source before publishing" in r.get_data(as_text=True)
    with app.app_context():
        assert query("SELECT id FROM opportunities WHERE title = ?", (FORM["title"],), one=True) is None


def test_editing_the_deadline_keeps_the_time_zone(app, client):
    login(client)
    with app.app_context():
        opp_id, _ = _create(client)
        _edit(client, opp_id, deadline_date="2030-03-01", deadline_tz="Etc/GMT-8", deadline_time="23:59")
        row = query("SELECT deadline_tz, deadline_time FROM opportunities WHERE id = ?", (opp_id,), one=True)
        assert (row["deadline_tz"], row["deadline_time"]) == ("Etc/GMT-8", "23:59")
        _edit(client, opp_id, deadline_date="2030-03-02", deadline_tz="Etc/GMT-8", deadline_time="23:59")  # a second save changes nothing else
        row = query("SELECT deadline_tz FROM opportunities WHERE id = ?", (opp_id,), one=True)
        assert row["deadline_tz"] == "Etc/GMT-8"
