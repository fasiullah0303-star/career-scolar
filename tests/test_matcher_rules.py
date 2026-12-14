"""Rule-based matching: eligibility is decided by fixed rules; the preference score never overrides a failed rule."""
import pytest

from app.matcher import config as K
from app.matcher import engine, grading, scoring
from app.matcher.validators import validate_profile


def opp(**over):
    base = {"id": 1, "slug": "s", "title": "Test Scholarship", "organization": "Test University", "country_name": "Germany", "country_code": "DE",
            "country_flag": "", "levels": ["Master's"], "education_levels": ",masters,", "funding": ["Fully funded"], "funding_types": ",fully_funded,",
            "other_countries": "", "field_of_study": "Computer science", "deadline_date": "2999-01-01", "deadline_human": "1 Jan 2999", "days_left": 400,
            "state": "open", "state_label": "Open", "application_url": "", "official_source_url": "https://example.org/x", "last_verified_at": "2026-12-01T00:00:00Z",
            "verification_status": "verified", "path": "/scholarships/s", "eligible_countries": ",ALL,", "is_worldwide": 0, "international_eligible": "yes",
            "min_marks": "", "language_req": "none", "funding_coverage": "", "summary": "", "overview": ""}
    base.update(over)
    return base


def prof(**over):
    base = {"nationality": "PK", "completed": "bachelors", "current_status": "graduated", "desired_degree": "masters", "countries": ["DE"],
            "subjects": ["computer science"], "funding": ["fully_funded"], "grading_scale": "cgpa4", "grade": 3.4,
            "ielts_status": "none", "toefl_status": "none", "english_medium": False, "research_interests": []}
    base.update(over)
    return base


def by_id(result, cid):
    return next(c for c in result["checks"] if c["id"] == cid)["result"]


def test_all_core_checks_pass_gives_eligible_and_strong():
    r = engine.evaluate(opp(), prof())
    assert r["status"] == K.ELIGIBLE and r["category"] == K.STRONG and r["score"] >= 70


def test_closed_deadline_is_not_eligible_even_with_perfect_preferences():
    r = engine.evaluate(opp(state="closed", state_label="Closed"), prof())
    assert by_id(r, "deadline") == "fail"
    assert r["status"] == K.NOT_ELIGIBLE and r["category"] == K.NOT_ELIGIBLE
    assert r["score"] >= 90  # the score stays high, and still cannot rescue the result


def test_degree_mismatch_fails():
    r = engine.evaluate(opp(education_levels=",phd,"), prof(desired_degree="masters"))
    assert by_id(r, "degree") == "fail" and r["status"] == K.NOT_ELIGIBLE


def test_international_yes_without_a_list_is_never_eligible():
    """Regression (audit C1): 'open to international students' does not mean any nationality. A German (EU) student must not be
    shown 'Eligible' for a scholarship whose official text excludes EU/EEA nationals but whose record has no nationality list."""
    o = opp(eligible_countries="", international_eligible="yes", country_code="NL", field_of_study="",
            summary="Not open to EU/EEA nationals.")
    r = engine.evaluate(o, prof(nationality="DE"))
    assert by_id(r, "nationality") == "unknown"
    assert r["status"] != K.ELIGIBLE and r["category"] != K.STRONG
    assert r["status"] == K.NEEDS_VERIFICATION
    detail = next(c for c in r["checks"] if c["id"] == "nationality")["detail"]
    assert "not published" in detail and "official" in detail.lower()


def test_is_worldwide_flag_does_not_prove_nationality():
    """is_worldwide only means no single host country; it must not pass the nationality rule."""
    r = engine.evaluate(opp(eligible_countries="", is_worldwide=1, international_eligible="unknown"), prof(nationality="DE"))
    assert by_id(r, "nationality") == "unknown" and r["status"] != K.ELIGIBLE


def test_host_country_national_is_not_assumed_eligible_for_an_international_scholarship():
    r = engine.evaluate(opp(eligible_countries="", international_eligible="yes", country_code="NL"), prof(nationality="NL"))
    assert by_id(r, "nationality") == "unknown" and r["status"] != K.ELIGIBLE


def test_host_country_national_passes_when_listing_is_for_home_students():
    r = engine.evaluate(opp(eligible_countries="", international_eligible="no", country_code="PK"), prof(nationality="PK"))
    assert by_id(r, "nationality") == "pass"


def test_all_nationalities_still_passes():
    r = engine.evaluate(opp(eligible_countries=",ALL,", international_eligible="unknown"), prof(nationality="DE"))
    assert by_id(r, "nationality") == "pass" and r["status"] == K.ELIGIBLE


def test_degree_levels_missing_is_unknown_not_a_pass():
    r = engine.evaluate(opp(education_levels=""), prof())
    assert by_id(r, "degree") == "unknown" and r["status"] == K.NEEDS_VERIFICATION


def test_nationality_list_in_and_out():
    ok = engine.evaluate(opp(eligible_countries=",PK,IN,"), prof(nationality="PK"))
    no = engine.evaluate(opp(eligible_countries=",PK,IN,"), prof(nationality="NG"))
    assert by_id(ok, "nationality") == "pass" and by_id(no, "nationality") == "fail" and no["status"] == K.NOT_ELIGIBLE


def test_international_not_allowed_fails_unless_home_student():
    assert by_id(engine.evaluate(opp(eligible_countries="", international_eligible="no"), prof()), "nationality") == "fail"
    assert by_id(engine.evaluate(opp(eligible_countries="", international_eligible="no"), prof(nationality="DE")), "nationality") == "pass"


def test_unknown_nationality_needs_verification():
    r = engine.evaluate(opp(eligible_countries="", international_eligible="unknown"), prof())
    assert by_id(r, "nationality") == "unknown" and r["status"] == K.NEEDS_VERIFICATION and r["category"] == K.NEEDS_VERIFICATION


def test_two_unknown_core_checks_is_insufficient_information():
    r = engine.evaluate(opp(eligible_countries="", international_eligible="unknown", education_levels=""), prof())
    assert r["status"] == K.INSUFFICIENT


def test_partially_verified_listing_is_never_called_eligible():
    r = engine.evaluate(opp(verification_status="partially_verified"), prof())
    assert r["status"] == K.NEEDS_VERIFICATION


def test_no_deadline_announced_needs_verification():
    r = engine.evaluate(opp(state="unknown", deadline_date=None), prof())
    assert by_id(r, "deadline") == "unknown" and r["status"] == K.NEEDS_VERIFICATION


def test_qualification_too_low_for_degree_fails_but_final_year_student_is_unknown():
    assert by_id(engine.evaluate(opp(), prof(completed="intermediate")), "qualification") == "fail"
    assert by_id(engine.evaluate(opp(), prof(completed="intermediate", current_status="studying")), "qualification") == "unknown"


def test_marks_same_scale_compared_and_different_scale_never_compared():
    p = prof(grading_scale="percentage", grade=75)
    assert by_id(engine.evaluate(opp(min_marks="At least 70%"), p), "marks") == "pass"
    assert by_id(engine.evaluate(opp(min_marks="At least 80%"), p), "marks") == "fail"
    assert by_id(engine.evaluate(opp(min_marks="CGPA of 3.0/4"), p), "marks") == "unknown"   # percentage vs CGPA
    assert by_id(engine.evaluate(opp(min_marks=""), p), "marks") == "unknown"


def test_grading_parser_is_conservative():
    assert grading.parse_minimum("70% for bachelor's, 75% for graduates") is None   # several minimums
    assert grading.parse_minimum("first class") is None
    assert grading.parse_minimum("at least 3.0 out of 4") == ("cgpa4", 3.0)
    assert grading.compare("cgpa4", 3.5, ("percentage", 60)) == "unknown"
    assert not grading.valid_grade("cgpa4", 4.5) and grading.valid_grade("percentage", 99)


def test_language_rules():
    need = opp(language_req="ielts_required")
    assert by_id(engine.evaluate(need, prof(ielts_status="have")), "language") == "pass"
    assert by_id(engine.evaluate(need, prof(ielts_status="none")), "language") == "unknown"
    assert by_id(engine.evaluate(opp(language_req="none"), prof()), "language") == "pass"
    assert by_id(engine.evaluate(opp(language_req="unknown"), prof()), "language") == "unknown"


def test_age_is_always_unknown_because_it_is_not_recorded():
    assert by_id(engine.evaluate(opp(), prof(age_range="18-24")), "age") == "unknown"


def test_preference_score_depends_on_preferences_only():
    hi, _ = scoring.preference(opp(), prof())
    lo, _ = scoring.preference(opp(country_code="FR", field_of_study="Law", funding_types=",merit,", funding=["Merit"]), prof())
    assert hi > lo
    # same record, same preferences: closing the deadline does not change the score
    closed, _ = scoring.preference(opp(state="closed"), prof())
    assert closed == hi


def test_blank_preferences_are_dropped_and_score_rescaled():
    score, reasons = scoring.preference(opp(), prof(countries=[], subjects=[], funding=[]))
    assert {r[0] for r in reasons} == {"degree", "language"} and 0 <= score <= 100


def test_funding_wishes_from_text_only_when_text_says_so():
    s1, _ = scoring.preference(opp(funding_types=",partially_funded,", funding_coverage="Monthly stipend and housing"), prof(funding=["stipend", "accommodation"]))
    s2, _ = scoring.preference(opp(funding_types=",partially_funded,", funding_coverage=""), prof(funding=["stipend", "accommodation"]))
    assert s1 > s2


def test_results_are_ranked_category_first_then_score(client_app):
    res = engine.match(prof())
    order = [r["category"] for r in res]
    assert order == sorted(order, key=lambda c: {K.STRONG: 0, K.POSSIBLE: 1, K.NEEDS_VERIFICATION: 2, K.NOT_ELIGIBLE: 3}[c])
    assert engine.summary(res)["total"] == len(res) > 100


def test_no_ranking_puts_not_eligible_above_eligible(client_app):
    res = engine.match(prof())
    seen_not = False
    for r in res:
        if r["category"] == K.NOT_ELIGIBLE:
            seen_not = True
        else:
            assert not seen_not


@pytest.fixture()
def client_app(tmp_path, monkeypatch):
    from app import create_app
    monkeypatch.setenv("SECRET_KEY", "t")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    with app.app_context():
        yield app


def test_validator_whitelists_and_checks_values():
    p, errors = validate_profile({"nationality": "pk", "completed": "bachelors", "desired_degree": "masters", "grading_scale": "cgpa4", "grade": 4.5,
                                  "evil": "<script>", "subjects": ["<b>AI</b>", "data  science"], "countries": ["DE", "ZZ", "xx"], "funding": ["fully_funded", "bogus"]})
    assert "evil" not in p and errors.get("grade") and p["grade"] is None
    assert p["nationality"] == "PK" and p["countries"] == ["DE"] and p["funding"] == ["fully_funded"]
    assert all("<" not in s and ">" not in s for s in p["subjects"])


def test_validator_requires_core_answers():
    _, errors = validate_profile({})
    assert {"nationality", "completed", "desired_degree"} <= set(errors)
    _, errors = validate_profile("not a dict")
    assert "nationality" in errors
