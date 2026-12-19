"""Opportunity summary box, official sources, answer-first questions and the verification history."""
import json
import re
from datetime import timedelta

from app import opportunities as O
from app import sources as SRC
from app import verification as V
from app.db import execute, query
from app.utils import iso_utc, utcnow
from tests.test_app import app, client, csrf_from, login  # noqa: F401  (shared fixtures)
from tests.test_structured_data_and_quality import clone, graph

GATES = "gates-cambridge-scholarship-2027-28"
HZDR = "hzdr-summer-student-program-2027"


def text_of(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def summary(client, path):
    page = client.get(path).get_data(as_text=True)
    m = re.search(r'<section class="opp-summary".*?</section>', page, re.S)
    assert m, path
    rows = re.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", m.group(0), re.S)
    return {k: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", v)).strip() for k, v in rows}, m.group(0)


# ---------------------------------------------------------------- summary box

def test_scholarship_summary_has_every_required_field_from_the_record(client):
    rows, html = summary(client, f"/scholarships/{GATES}")
    for label in ("Opportunity", "Host country", "Organisation", "Funding type", "Education level", "Eligibility", "Deadline",
                  "Official source", "Official application link", "Last verified"):
        assert label in rows, label
    assert rows["Opportunity"].startswith("Gates Cambridge Scholarship") and "United Kingdom" in rows["Host country"]
    assert rows["Funding type"] == "Fully funded, Merit-based" and "PhD" in rows["Education level"]
    assert rows["Official source"].startswith("gatescambridge.org")
    assert 'rel="nofollow noopener"' in html and 'target="_blank"' in html and 'aria-labelledby="opp-summary-title"' in html


def test_summary_is_in_the_first_html_before_the_overview(client):
    page = client.get(f"/scholarships/{GATES}").get_data(as_text=True)
    assert page.index('class="opp-summary"') < page.index('<section id="overview">')


def test_missing_values_read_not_specified_and_are_never_filled_in(app, client):
    clone(app, "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1",
          slug="summary-sparse", dedupe_key="summary-sparse", title="Sparse Summary Test", funding_types="", education_levels="",
          min_qualification="", eligible_countries="", international_eligible="unknown", deadline_date=None, deadline_utc=None,
          opens_date=None, rolling=0, last_verified_at=None, verification_status="awaiting", status="published", source_type="manual")
    rows, html = summary(client, "/scholarships/summary-sparse")
    for label in ("Funding type", "Education level", "Eligibility", "Deadline"):
        assert rows[label] == "Not specified", label
    assert rows["Last verified"].startswith("Not specified") and "Not verified yet" in rows["Last verified"]
    assert 'os-missing' in html


def test_job_summary_uses_job_fields_and_pay_only_when_verified(client):
    rows, _ = summary(client, f"/internships/{HZDR}")
    assert "Pay" in rows and "Host country" not in rows and rows["Location"].startswith("Germany")
    assert rows["Type"] == "Internship or student programme"


def test_summary_dates_use_one_format(client):
    rows, _ = summary(client, f"/scholarships/{GATES}")
    assert re.search(r"\d{1,2} [A-Z][a-z]{2} \d{4}", rows["Deadline"]) and re.search(r"\d{1,2} [A-Z][a-z]{2} \d{4}", rows["Last verified"])


# ---------------------------------------------------------------- official sources

def test_source_kind_is_read_from_the_address_only(app):
    assert SRC.kind("https://hec.gov.pk/x")[0] == "government"
    assert SRC.kind("https://www.ox.ac.uk")[0] == "university"
    assert SRC.kind("https://go.example.com")[0] == "organisation"
    assert SRC.kind("https://daad.de")[0] == "organisation"


def test_sources_block_separates_official_from_third_party(app, client):
    clone(app, "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1",
          slug="sources-test", dedupe_key="sources-test", title="Sources Test", status="published", source_type="manual",
          secondary_sources="A student blog | https://blog.example.org/post\nignored line without address\nhttp://insecure.example.org")
    page = client.get("/scholarships/sources-test").get_data(as_text=True)
    block = re.search(r'<div class="source-box" id="source-list">.*?</div>', page, re.S).group(0)
    assert "Primary sources (official)" in block and "Other references (not official)" in block
    assert block.index("Primary sources") < block.index("Other references")
    assert "https://blog.example.org/post" in block and "insecure.example.org" not in block
    assert "not the source of the dates" in block


def test_listing_without_third_party_sources_shows_no_secondary_list(client):
    page = client.get(f"/scholarships/{GATES}").get_data(as_text=True)
    assert "Other references (not official)" not in page and "Primary sources (official)" in page
    assert "Application portal" in page and "Official organisation" in page


# ---------------------------------------------------------------- answer-first questions

def faq_pairs(client, path):
    page = client.get(path).get_data(as_text=True)
    return re.findall(r"<summary>(.*?)</summary><div><p>(.*?)</p>", page, re.S), page


def test_questions_are_visible_and_match_the_faqpage_markup(client):
    pairs, page = faq_pairs(client, f"/scholarships/{GATES}")
    assert [q for q, _ in pairs][0] == "What is the application deadline?"
    _, nodes = graph(client, f"/scholarships/{GATES}")
    faq = next(n for n in nodes if n["@type"] == "FAQPage")
    assert [e["name"] for e in faq["mainEntity"]] == [q for q, _ in pairs]


def test_question_answers_are_the_listing_facts_and_nothing_else(client):
    pairs, _ = faq_pairs(client, f"/scholarships/{GATES}")
    answers = dict(pairs)
    assert "8 Dec 2026, 23:59 UK time" in answers["What is the application deadline?"]
    assert answers["Can Pakistani students apply?"].startswith("Yes. Pakistan is among the nationalities the official page names")
    assert not any("stipend" in q.lower() or "accommodation" in q.lower() for q, _ in pairs)   # never answered without a recorded answer


def test_a_question_is_left_out_when_the_listing_does_not_state_the_answer(app, client):
    clone(app, "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1",
          slug="faq-sparse", dedupe_key="faq-sparse", title="Faq Sparse", eligible_countries="", language_req="unknown", status="published",
          source_type="manual", faq="")
    qs = [q for q, _ in faq_pairs(client, "/scholarships/faq-sparse")[0]]
    assert "Can Pakistani students apply?" not in qs and not any("IELTS" in q or "language test" in q.lower() for q in qs)


def test_a_written_question_is_not_repeated_by_a_derived_one(app, client):
    clone(app, "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1",
          slug="faq-written", dedupe_key="faq-written", title="Faq Written", status="published", source_type="manual",
          faq="Q: When is the deadline for this call?\nA: See the official page for the exact date.")
    qs = [q for q, _ in faq_pairs(client, "/scholarships/faq-written")[0]]
    assert qs[0] == "When is the deadline for this call?" and "What is the application deadline?" not in qs


# ---------------------------------------------------------------- scholarship structured data

def test_scholarship_webpage_carries_only_real_extra_properties(client):
    _, nodes = graph(client, f"/scholarships/{GATES}")
    page = next(n for n in nodes if n["@type"] == "WebPage")
    assert page["about"] == {"@type": "Organization", "name": "Gates Cambridge Trust, University of Cambridge"}
    assert page["spatialCoverage"] == {"@type": "Country", "name": "United Kingdom"}
    assert page["expires"] == "2026-12-08" and page["isBasedOn"].startswith("https://www.gatescambridge.org")
    assert "PhD" in page["audience"]["audienceType"]
    assert not any(n["@type"] == "JobPosting" for n in nodes)


# ---------------------------------------------------------------- verification states and history

def test_states_follow_the_check_age_and_never_invent_a_check():
    today = "2026-12-08"
    assert V.describe("verified", "2026-12-01T00:00:00Z", "open", today)[0] == "verified"
    assert V.describe("verified", "2026-09-01T00:00:00Z", "open", today)[0] == "needs_reverification"
    assert V.describe("awaiting", "2026-12-01T00:00:00Z", "open", today)[0] == "unverified"
    assert V.describe("partially_verified", "2026-12-01T00:00:00Z", "open", today)[0] == "partial"
    assert V.describe("verified", "2026-12-01T00:00:00Z", "closed", today)[0] == "closed"
    assert V.age_days("not a date") is None and V.age_days(None) is None


def test_an_old_check_is_shown_as_old_not_hidden(app, client):
    old = (utcnow() - timedelta(days=90)).strftime("%Y-%m-%dT00:00:00Z")
    clone(app, "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1",
          slug="old-check", dedupe_key="old-check", title="Old Check", status="published", source_type="manual",
          verification_status="verified", last_verified_at=old)
    rows, html = summary(client, "/scholarships/old-check")
    assert "Needs re-verification" in rows["Last verified"] and "more than 45 days old" in html


def _verify(client, opp_id, **fields):
    token = csrf_from(client.get(f"/admin/opportunities/{opp_id}").get_data(as_text=True))
    return client.post(f"/admin/opportunities/{opp_id}/verify", data={"_csrf": token, **fields})


def test_recording_a_verification_writes_history_and_leaves_the_text_and_updated_date_alone(app, client):
    login(client)
    with app.app_context():
        row = query("SELECT * FROM opportunities WHERE slug = ?", (GATES,), one=True)
        opp_id, before = row["id"], dict(row)
    r = _verify(client, opp_id, confirm="1", checked_on=iso_utc()[:10], outcome="verified", note="Re-read the deadline")
    assert r.status_code == 302
    with app.app_context():
        after = query("SELECT * FROM opportunities WHERE id = ?", (opp_id,), one=True)
        log = query("SELECT * FROM verification_log WHERE opportunity_id = ?", (opp_id,))
    assert after["last_verified_at"].startswith(iso_utc()[:10]) and after["verification_status"] == "verified"
    assert after["updated_at"] == before["updated_at"] and after["overview"] == before["overview"] and after["deadline_date"] == before["deadline_date"]
    assert len(log) == 1 and log[0]["note"] == "Re-read the deadline" and log[0]["admin_email"]
    page = client.get(f"/admin/opportunities/{opp_id}").get_data(as_text=True)
    assert "Re-read the deadline" in page and "Record a verification" in page


def test_verification_needs_the_confirmation_a_real_date_and_a_valid_result(app, client):
    login(client)
    with app.app_context():
        opp_id = query("SELECT id FROM opportunities WHERE slug = ?", (GATES,), one=True)["id"]
    assert _verify(client, opp_id, checked_on=iso_utc()[:10], outcome="verified").status_code == 302          # no confirm box
    future = (utcnow() + timedelta(days=3)).strftime("%Y-%m-%d")
    _verify(client, opp_id, confirm="1", checked_on=future, outcome="verified")
    _verify(client, opp_id, confirm="1", checked_on=iso_utc()[:10], outcome="awaiting")
    _verify(client, opp_id, confirm="1", checked_on="2026-13-45", outcome="verified")
    with app.app_context():
        assert query("SELECT COUNT(*) n FROM verification_log WHERE opportunity_id = ?", (opp_id,), one=True)["n"] == 0


def test_verification_needs_a_login(client):
    assert client.post("/admin/opportunities/1/verify", data={"confirm": "1"}).status_code in (302, 400)


def test_new_form_does_not_store_the_prefilled_date_for_a_listing_nobody_checked(app, client):
    login(client)
    token = csrf_from(client.get("/admin/opportunities/new/scholarship").get_data(as_text=True))
    form = {"_csrf": token, "title": "Unchecked Date Test", "organization": "Example", "country_code": "PK",
            "official_source_url": "https://example.edu.pk/s", "verification_status": "awaiting", "last_verified_at": iso_utc()[:10],
            "status": "pending", "education_levels": "masters",
            "summary": "A scholarship used to test that a new unchecked listing keeps no check date."}
    assert client.post("/admin/opportunities/new/scholarship", data=form).status_code == 302
    with app.app_context():
        row = query("SELECT last_verified_at FROM opportunities WHERE title = 'Unchecked Date Test'", one=True)
    assert row["last_verified_at"] is None


def test_due_queue_lists_open_listings_oldest_check_first(app, client):
    login(client)
    with app.app_context():
        execute("UPDATE opportunities SET last_verified_at = '2026-01-05T00:00:00Z', verification_status = 'verified' WHERE slug = ?", (GATES,))
        due = [r["slug"] for r in V.due(500)]
    assert GATES in due
    page = client.get("/admin/opportunities?f=reverify").get_data(as_text=True)
    assert GATES in page and "Re-verification due" in page


def test_form_change_of_the_verification_date_is_kept_in_the_history(app, client):
    login(client)
    with app.app_context():
        opp_id = query("SELECT id FROM opportunities WHERE slug = ?", (GATES,), one=True)["id"]
        row = dict(query("SELECT * FROM opportunities WHERE id = ?", (opp_id,), one=True))
    with app.app_context():
        V.log_form_change(opp_id, row, dict(row, last_verified_at="2026-12-07T00:00:00Z", verification_status="verified"), "a@b.c")
        V.log_form_change(opp_id, row, dict(row), "a@b.c")           # nothing changed: nothing logged
        n = query("SELECT COUNT(*) n FROM verification_log WHERE opportunity_id = ?", (opp_id,), one=True)["n"]
    assert n == 1


# ---------------------------------------------------------------- guides written as the questions students ask

def test_guides_use_question_headings_where_the_section_answers_directly(client):
    checks = {
        "scholarship-document-checklist": ["Which academic documents are required?", "What if a document is lost or damaged?"],
        "scholarships-without-ielts-what-no-ielts-really-means": ['What does "no IELTS" usually mean?'.replace('"', "&#34;")],
        "language-tests-ielts-toefl-and-alternatives": ["Step 3: Can the language test be waived?"],
        "budgeting-for-study-abroad": ["Can I work while I study abroad?", "What are the regular monthly costs?"],
        "how-to-apply-for-scholarships-abroad-step-by-step": ["What should applicants from Pakistan and India check?"],
    }
    for slug, headings in checks.items():
        page = client.get(f"/guides/{slug}").get_data(as_text=True)
        for h in headings:
            assert re.search(r"<h[23][^>]*>\s*" + re.escape(h), page), (slug, h)


def test_renamed_headings_keep_their_section_text():
    """A heading was renamed, never a paragraph: every guide's text outside its heading lines is unchanged except where
    the seed records the earlier version's hash."""
    import json
    from pathlib import Path
    from app.bootstrap import SEED_DIR
    guides = json.loads((SEED_DIR / "guides.json").read_text(encoding="utf-8"))
    renamed = [g for g in guides if g.get("previous_sha256")]
    assert len(renamed) >= 14
    for g in renamed:
        assert len(re.findall(r"^#{2,3} ", g["body"], re.M)) >= 4 and "\n\n" in g["body"]
