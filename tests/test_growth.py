"""Tests for growth features: landing pages, search, deadlines, calendar files, share images,
listing notes and FAQs, redirects for replaced pages, alerts and the admin readiness checklist."""
import json
import re

from app.opportunities import parse_faq
from app.utils import render_text
from tests.test_app import ADMIN_EMAIL, app, client, csrf_from, login  # noqa: F401  (fixtures)

LANDINGS = ["/scholarships-for-international-students", "/fully-funded-scholarships",
            "/masters-scholarships", "/phd-scholarships", "/undergraduate-scholarships"]


def test_landing_pages_render_with_schema(client):
    for path in LANDINGS:
        html = client.get(path).get_data(as_text=True)
        assert '"ItemList"' in html, path
        assert "open now" in html
    intl = client.get("/scholarships-for-international-students").get_data(as_text=True)
    assert "Gates Cambridge" in intl and '"FAQPage"' in intl


def test_country_pages_and_unknown_country(client):
    assert client.get("/opportunities-in/united-kingdom").status_code == 200
    assert client.get("/opportunities-in/narnia").status_code == 404


def test_sitemap_lists_indexable_landing_pages(client):
    xml = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/scholarships-for-international-students" in xml and "/deadlines" in xml
    # the Pakistan and India pages are listed only while enough open listings state who may apply (see test_phase_d_audience_hubs.py)
    assert "/scholarships-for-pakistani-students</loc>" in xml and "/scholarships-for-indian-students</loc>" in xml


def test_site_search_finds_listings_and_guides(client):
    html = client.get("/search?q=statement").get_data(as_text=True)
    assert "Writing a statement of purpose" in html
    html = client.get("/search?q=LUMS").get_data(as_text=True)
    assert "National Outreach" in html
    assert "noindex" in client.get("/search?q=x").get_data(as_text=True)


def test_deadlines_calendar_groups_by_month(client):
    html = client.get("/deadlines").get_data(as_text=True)
    assert "February 2027" in html and "LUMS National Outreach" in html


def test_calendar_file_for_open_listing_only(client, app):
    from tests.test_app import add_closed_listing
    add_closed_listing(app)
    with app.app_context():
        from app.db import query
        row = query("SELECT id FROM opportunities WHERE slug = 'lums-national-outreach-programme-nop-2027-28'", one=True)
        closed = query("SELECT id FROM opportunities WHERE slug LIKE 'lester-b-pearson%'", one=True)
    r = client.get(f"/calendar/{row['id']}.ics")
    body = r.get_data(as_text=True)
    assert r.status_code == 200 and r.mimetype == "text/calendar"
    assert "DTSTART;VALUE=DATE:20270223" in body and "TRIGGER:-P7D" in body
    assert client.get(f"/calendar/{closed['id']}.ics").status_code == 404


def test_detail_page_has_notes_faq_share_and_calendar(client):
    html = client.get("/scholarships/lums-national-outreach-programme-nop-2027-28").get_data(as_text=True)
    assert "Tips for applicants" in html
    assert '"FAQPage"' in html and "Is the NOP scholarship really fully funded?" in html
    assert "wa.me/?text=" in html and "calendar.google.com" in html
    assert "/og/scholarship/lums-national-outreach-programme-nop-2027-28.png" in html
    assert "Guides for this application" in html


def test_share_images_are_png(client):
    r = client.get("/og/scholarship/lums-national-outreach-programme-nop-2027-28.png")
    assert r.status_code == 200 and r.mimetype == "image/png" and r.data[:8] == b"\x89PNG\r\n\x1a\n"
    assert client.get("/og/guide/writing-a-statement-of-purpose.png").status_code == 200
    assert client.get("/og/scholarship/does-not-exist.png").status_code == 404
    assert client.get("/og/other/x.png").status_code == 404


def test_site_is_english_and_worldwide(client):
    # the old Urdu guide and the two nationality pages now redirect to their English, worldwide replacements
    r = client.get("/guides/pakistan-se-bahar-scholarship-kaise-hasil-karein")
    assert r.status_code == 301 and r.headers["Location"].endswith("/guides/scholarships-for-pakistani-students-how-to-plan")
    for page in ("/scholarships-for-pakistani-students", "/scholarships-for-indian-students"):
        assert client.get(page).status_code == 200  # enough listings state eligibility: the audience pages are real pages
    for page in ("/", "/guides", "/about", "/scholarships"):
        html = client.get(page).get_data(as_text=True)
        assert 'dir="rtl"' not in html and "students in Pakistan and India" not in html, page


def test_guide_links_to_open_listings(client):
    html = client.get("/guides/writing-a-statement-of-purpose").get_data(as_text=True)
    assert "Open opportunities to apply to next" in html and 'class="opp' in html


def test_internal_links_render_safely():
    html = str(render_text("[a](/deadlines) [b](//evil) [c](javascript:x)"))
    assert '<a href="/deadlines">a</a>' in html and "evil\"" not in html and "javascript:x\"" not in html


def test_parse_faq():
    assert parse_faq("Q: One?\nA: Yes.\nmore\n\nQ: Two?\nA: No.") == [("One?", "Yes. more"), ("Two?", "No.")]
    assert parse_faq("") == []


def test_unsubscribe_flow(client, app):
    token = csrf_from(client.get("/contact").get_data(as_text=True))
    client.post("/alerts", data={"_csrf": token, "email": "reader@example.com", "consent": "yes", "interest": "scholarship"})
    with app.test_request_context():
        from app.alerts import unsubscribe_token
        from app.db import query
        sub = query("SELECT * FROM subscribers WHERE email = 'reader@example.com'", one=True)
        good = unsubscribe_token(sub["id"], sub["email"])
    assert "isn't valid" in client.get(f"/unsubscribe/{sub['id']}-bad").get_data(as_text=True)
    page = client.get(f"/unsubscribe/{good}").get_data(as_text=True)
    assert "Stop opportunity emails?" in page
    done = client.post(f"/unsubscribe/{good}", data={"_csrf": csrf_from(page)}).get_data(as_text=True)
    assert "You're unsubscribed" in done
    with app.app_context():
        from app.db import query
        assert not query("SELECT 1 FROM subscribers WHERE email = 'reader@example.com'", one=True)


def test_send_alerts_dry_run(app, client):
    token = csrf_from(client.get("/contact").get_data(as_text=True))
    client.post("/alerts", data={"_csrf": token, "email": "reader2@example.com", "consent": "yes", "interest": "scholarship"})
    result = app.test_cli_runner().invoke(args=["send-alerts", "--dry-run"])
    assert "reader2@example.com" in result.output and "Would send" in result.output
    real = app.test_cli_runner().invoke(args=["send-alerts"])
    assert "SMTP_HOST" in real.output  # refuses to send without SMTP settings


def test_admin_dashboard_shows_readiness(client):
    login(client)
    html = client.get("/admin/").get_data(as_text=True)
    assert "Growth and AdSense readiness" in html and "Custom domain in SITE_URL" in html


def test_admin_form_saves_notes_and_faq(client, app):
    login(client)
    with app.app_context():
        from app.db import query
        row = query("SELECT id FROM opportunities WHERE slug = 'gates-cambridge-scholarship-2027-28'", one=True)
    page = client.get(f"/admin/opportunities/{row['id']}").get_data(as_text=True)
    assert 'name="applicant_notes"' in page and 'name="faq"' in page
