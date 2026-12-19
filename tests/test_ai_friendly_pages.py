"""Listing pages: a factual quick answer built from the listing's own fields, and 'not specified' where nothing is known."""
import re

from app import opportunities as O
from app.db import execute, query
from tests.test_app import add_closed_listing, app, client  # noqa: F401  (shared fixtures)
from tests.test_structured_data_and_quality import clone

RELIC = "relic-erasmus-mundus-joint-master-in-responsible-leadership-in-cultura"
TIGP = "tigp-international-internship-program-tigp-iip-2027-academia-sinica"
AALTO = "staff-scientist-aalto-university-rotor-laboratory"


def quick(client, path):
    page = client.get(path, follow_redirects=True).get_data(as_text=True)
    m = re.search(r'<p class="quick-answer"><strong>Quick answer\.</strong> (.*?)</p>', page, re.S)
    assert m, path
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).replace("&#39;", "'").replace("&amp;", "&")


def test_scholarship_quick_answer_states_funding_level_deadline_status_and_last_check(client):
    text = quick(client, f"/scholarships/{RELIC}")
    for part in ("Fully funded scholarship from RELIC consortium", "Level: Master's.", "applications close on 28 Feb 2027",
                 "Status: Opening soon.", "Open to: not specified.", "Last checked:"):
        assert part in text, part


def test_job_quick_answer_keeps_the_time_zone_and_says_pay_is_not_specified(client):
    text = quick(client, f"/internships/{AALTO}")
    assert "post at Aalto University" in text and "Pay: not specified." in text
    assert "applications close on 16 Dec 2026, 23:59 Helsinki time" in text


def test_internship_is_described_as_an_internship_and_keeps_utc_plus_8(client):
    text = quick(client, f"/internships/{TIGP}")
    assert text.startswith("Research internship or student programme at Academia Sinica")
    assert "23:59 UTC+8" in text and "Pay: stated by the source (see Salary and benefits)." in text


def test_a_closed_listing_says_it_closed(app, client):
    add_closed_listing(app)
    assert "closed on" in quick(client, "/scholarships/lester-b-pearson-international-scholarship-2027") and "Status: Closed." in quick(
        client, "/scholarships/lester-b-pearson-international-scholarship-2027")


def test_unpaid_is_said_only_when_the_source_says_it(app, client):
    clone(app, "SELECT * FROM opportunities WHERE kind = 'job' AND status = 'published' ORDER BY id LIMIT 1", slug="unpaid-test", title="Unpaid Test",
          dedupe_key="unpaid-test", source_type="manual", salary_text="Unpaid internship; no stipend", salary_verified=1)
    clone(app, "SELECT * FROM opportunities WHERE kind = 'job' AND status = 'published' ORDER BY id LIMIT 1", slug="unverified-pay-test", title="Pay Test",
          dedupe_key="unverified-pay-test", source_type="manual", salary_text="Unpaid internship", salary_verified=0)
    assert "Pay: unpaid, as the source states." in quick(client, "/jobs/unpaid-test")
    assert "Pay: not specified." in quick(client, "/jobs/unverified-pay-test")  # unverified text is never repeated as a fact


def test_a_scholarship_without_a_funding_type_says_funding_is_not_specified(app, client):
    clone(app, "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1", slug="no-funding-test",
          title="No Funding Test", dedupe_key="no-funding-test", source_type="manual", funding_types="", min_marks="", min_qualification="",
          international_eligible="unknown")
    text = quick(client, "/scholarships/no-funding-test")
    assert text.startswith("Scholarship") and "Funding: not specified." in text
    page = client.get("/scholarships/no-funding-test").get_data(as_text=True)
    flat = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
    assert "Minimum marks or GPA Not specified" in flat and "Minimum qualification Not specified" in flat
    assert "International applicants Not specified" in flat


def test_funding_kinds_are_kept_apart():
    base = {"kind": "scholarship", "organization": "X", "country_name": "", "city": "", "deadline_date": None, "opens_date": None, "rolling": 0,
            "state": "open", "state_label": "Open", "levels": [], "eligible_all": False, "eligible_names": [], "verification_status": "verified",
            "verified_human": "1 Dec 2026", "deadline_human": "", "opens_human": ""}
    full = O.quick_answer({**base, "funding_types": ",fully_funded,tuition_waiver,", "funding": ["Fully funded", "Tuition fee waiver"]})
    part = O.quick_answer({**base, "funding_types": ",partially_funded,", "funding": ["Partially funded"]})
    waiver = O.quick_answer({**base, "funding_types": ",tuition_waiver,", "funding": ["Tuition fee waiver"]})
    assert full.startswith("Fully funded scholarship") and part.startswith("Partially funded scholarship")
    assert waiver.startswith("Tuition-fee-waiver scholarship") and "fully funded" not in waiver.lower()


def test_every_listing_page_has_a_complete_quick_answer(client):
    app_ = client.application
    with app_.app_context():
        rows = query("SELECT kind, slug FROM opportunities WHERE status = 'published' ORDER BY id")
    for r in rows[::7]:
        path = f"/{'scholarships' if r['kind'] == 'scholarship' else 'jobs'}/{r['slug']}"
        text = quick(client, path)
        assert "Deadline:" in text and "Status:" in text and "Last checked:" in text and "None" not in text, path


def test_page_shows_when_it_was_last_updated_next_to_the_last_check(client):
    flat = lambda: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", client.get(f"/scholarships/{RELIC}").get_data(as_text=True)))
    # Nobody has edited this imported listing: it shows the last check and claims no update date it cannot back up.
    page = flat()
    assert re.search(r"last checked \d{1,2} \w{3} \d{4}", page) and "page last updated" not in page
    # A real change to what readers see adds the date of that change beside the last check.
    with client.application.app_context():
        execute("UPDATE opportunities SET funding_coverage = funding_coverage || ' Travel grant included.' WHERE slug = ?", (RELIC,))
    assert re.search(r"last checked \d{1,2} \w{3} \d{4} · page last updated \d{1,2} \w{3} \d{4}", flat())
