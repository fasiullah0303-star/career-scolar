"""Rule-based matching: eligibility is decided by fixed rules; the preference score never overrides a failed rule."""
import pytest

from app.matcher import config as K
from app.matcher import engine, grading, rules, scoring
from app.matcher.validators import validate_profile


def opp(**over):
    base = {"id": 1, "slug": "s", "title": "Test Scholarship", "organization": "Test University", "country_name": "Germany", "country_code": "DE",
            "country_flag": "", "levels": ["Master's"], "education_levels": ",masters,", "funding": ["Fully funded"], "funding_types": ",fully_funded,",
            "other_countries": "", "field_of_study": "Computer science", "deadline_date": "2999-01-01", "deadline_human": "1 Jan 2999", "days_left": 400,
            "state": "open", "state_label": "Open", "application_url": "", "official_source_url": "https://example.org/x", "last_verified_at": "2026-12-01T00:00:00Z",
            "verification_status": "verified", "path": "/scholarships/s", "eligible_countries": ",ALL,", "is_worldwide": 0, "international_eligible": "yes",
            "min_marks": "", "language_req": "none", "funding_coverage": "", "summary": "", "overview": "", "min_qualification": "",
            "review": {"completion": "complete", "age_policy": "none", "age_min": None, "age_max": None}}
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


def test_complete_verified_record_with_every_check_passing_is_eligible():
    r = engine.evaluate(opp(), prof())
    assert r["status"] == K.ELIGIBLE and r["category"] == K.ELIGIBLE and r["category_label"] == "Eligible"
    assert r["confidence"] == {"confirmed": 8, "unknown": 0, "failed": 0, "total": 8}


def test_core_checks_pass_but_record_not_reviewed_is_only_a_likely_match():
    """Eligible needs an admin-confirmed complete record. Without it, blank marks/subject/age stay unknown."""
    r = engine.evaluate(opp(review={"completion": "pending", "age_policy": "unknown", "age_min": None, "age_max": None}), prof())
    assert r["status"] == K.LIKELY and r["category_label"] == "Likely Match"
    assert by_id(r, "marks") == "unknown" and by_id(r, "age") == "unknown"


def test_record_without_a_review_row_behaves_as_pending():
    o = opp()
    del o["review"]
    assert engine.evaluate(o, prof())["status"] == K.LIKELY


def test_complete_review_cannot_hide_an_unknown_detail_check():
    # IELTS required and the student has it: the minimum score is not compared, so the check stays unknown -> not Eligible
    r = engine.evaluate(opp(language_req="ielts_required"), prof(ielts_status="have"))
    assert by_id(r, "language") == "unknown" and r["status"] == K.LIKELY


def test_closed_deadline_is_not_eligible_even_with_perfect_preferences():
    r = engine.evaluate(opp(state="closed", state_label="Closed"), prof())
    assert by_id(r, "deadline") == "fail"
    assert r["status"] == K.NOT_ELIGIBLE and r["category"] == K.NOT_ELIGIBLE
    assert r["score"] >= 90  # the preference score stays high and still cannot rescue the result


def test_degree_mismatch_fails():
    r = engine.evaluate(opp(education_levels=",phd,"), prof(desired_degree="masters"))
    assert by_id(r, "degree") == "fail" and r["status"] == K.NOT_ELIGIBLE


def test_degree_levels_missing_is_unknown_not_a_pass():
    r = engine.evaluate(opp(education_levels=""), prof())
    assert by_id(r, "degree") == "unknown" and r["status"] == K.NEEDS_VERIFICATION


def test_nationality_list_in_and_out():
    ok = engine.evaluate(opp(eligible_countries=",PK,IN,"), prof(nationality="PK"))
    no = engine.evaluate(opp(eligible_countries=",PK,IN,"), prof(nationality="NG"))
    assert by_id(ok, "nationality") == "pass" and by_id(no, "nationality") == "fail" and no["status"] == K.NOT_ELIGIBLE


@pytest.mark.parametrize("nationality,expected", [("PK", "pass"), ("IN", "pass"), ("DE", "fail"), ("NG", "fail"), ("US", "fail")])
def test_different_nationalities_against_one_published_list(nationality, expected):
    assert by_id(engine.evaluate(opp(eligible_countries=",PK,IN,"), prof(nationality=nationality)), "nationality") == expected


def test_international_not_allowed_fails_unless_home_student():
    assert by_id(engine.evaluate(opp(eligible_countries="", international_eligible="no"), prof()), "nationality") == "fail"
    assert by_id(engine.evaluate(opp(eligible_countries="", international_eligible="no"), prof(nationality="DE")), "nationality") == "pass"


def test_unknown_nationality_needs_verification():
    r = engine.evaluate(opp(eligible_countries="", international_eligible="unknown"), prof())
    assert by_id(r, "nationality") == "unknown" and r["status"] == K.NEEDS_VERIFICATION and r["category"] == K.NEEDS_VERIFICATION


def test_two_unknown_core_checks_is_insufficient_information():
    r = engine.evaluate(opp(eligible_countries="", international_eligible="unknown", education_levels=""), prof())
    assert r["status"] == K.INSUFFICIENT and r["category_label"] == "Insufficient Information"


def test_partially_verified_listing_is_never_a_match():
    r = engine.evaluate(opp(verification_status="partially_verified"), prof())
    assert r["status"] == K.NEEDS_VERIFICATION


def test_no_deadline_announced_needs_verification():
    r = engine.evaluate(opp(state="unknown", deadline_date=None), prof())
    assert by_id(r, "deadline") == "unknown" and r["status"] == K.NEEDS_VERIFICATION


def test_qualification_too_low_for_degree_fails_but_final_year_student_is_unknown():
    assert by_id(engine.evaluate(opp(), prof(completed="intermediate")), "qualification") == "fail"
    assert by_id(engine.evaluate(opp(), prof(completed="intermediate", current_status="studying")), "qualification") == "unknown"
    assert by_id(engine.evaluate(opp(), prof(completed="intermediate", current_status="graduated", results_awaited=True)), "qualification") == "unknown"


# ---------------------------------------------------------------- academic systems

def test_marks_same_scale_compared_and_different_scale_never_compared():
    p = prof(grading_scale="percentage", grade=75)
    assert by_id(engine.evaluate(opp(min_marks="At least 70%"), p), "marks") == "pass"
    assert by_id(engine.evaluate(opp(min_marks="At least 80%"), p), "marks") == "fail"
    assert by_id(engine.evaluate(opp(min_marks="CGPA of 3.0/4"), p), "marks") == "unknown"   # percentage vs CGPA
    assert by_id(engine.evaluate(opp(min_marks="", review={}), p), "marks") == "unknown"


@pytest.mark.parametrize("scale,grade,minimum,expected", [
    ("cgpa4", 3.0, "3.0 out of 4", "pass"), ("cgpa4", 2.99, "3.0 out of 4", "fail"), ("cgpa4", 3.5, "60%", "unknown"),
    ("percentage", 60, "60%", "pass"), ("percentage", 59.9, "60%", "fail"), ("percentage", 85, "3.0 out of 4", "unknown"),
    ("cgpa10", 7.0, "7 out of 10", "pass"), ("cgpa10", 3.5, "3.0 out of 4", "unknown")])
def test_academic_systems_and_the_exact_boundary(scale, grade, minimum, expected):
    assert by_id(engine.evaluate(opp(min_marks=minimum), prof(grading_scale=scale, grade=grade)), "marks") == expected


def test_missing_marks_are_unknown_never_zero_and_never_a_pass():
    assert by_id(engine.evaluate(opp(min_marks="At least 70%"), prof(grading_scale="percentage", grade=None)), "marks") == "unknown"
    p, errors = validate_profile({"nationality": "PK", "completed": "bachelors", "desired_degree": "masters", "grade": ""})
    assert p["grade"] is None and "grade" not in errors


def test_blank_minimum_passes_only_when_an_admin_confirmed_the_record():
    assert by_id(engine.evaluate(opp(min_marks=""), prof()), "marks") == "pass"
    assert by_id(engine.evaluate(opp(min_marks="", review={"completion": "in_progress"}), prof()), "marks") == "unknown"


def test_grading_parser_is_conservative():
    assert grading.parse_minimum("70% for bachelor's, 75% for graduates") is None   # several minimums
    assert grading.parse_minimum("first class") is None
    assert grading.parse_minimum("at least 3.0 out of 4") == ("cgpa4", 3.0)
    assert grading.compare("cgpa4", 3.5, ("percentage", 60)) == "unknown"
    assert not grading.valid_grade("cgpa4", 4.5) and grading.valid_grade("percentage", 99)


def test_language_rules():
    need = opp(language_req="ielts_required")
    assert by_id(engine.evaluate(need, prof(ielts_status="have")), "language") == "unknown"   # score not compared
    assert by_id(engine.evaluate(need, prof(ielts_status="none")), "language") == "unknown"
    assert by_id(engine.evaluate(opp(language_req="none"), prof()), "language") == "pass"
    assert by_id(engine.evaluate(opp(language_req="unknown"), prof()), "language") == "unknown"


# ---------------------------------------------------------------- age

def test_age_unknown_without_review_and_pass_when_the_source_states_no_limit():
    assert by_id(engine.evaluate(opp(review={}), prof(age_range="18-24")), "age") == "unknown"
    assert by_id(engine.evaluate(opp(), prof(age_range="18-24")), "age") == "pass"


@pytest.mark.parametrize("age_range,lo,hi,expected", [("18-24", 18, 35, "pass"), ("25-34", 18, 35, "pass"), ("35plus", 18, 35, "unknown"),
                                                      ("under18", 18, 35, "fail"), ("18-24", 30, None, "fail"), ("35plus", None, 34, "fail"), ("", 18, 35, "unknown")])
def test_age_limits_pass_fail_or_unknown_never_guessed(age_range, lo, hi, expected):
    review = {"completion": "complete", "age_policy": "limited", "age_min": lo, "age_max": hi}
    assert by_id(engine.evaluate(opp(review=review), prof(age_range=age_range)), "age") == expected


def test_age_outside_the_limit_makes_the_scholarship_not_eligible():
    review = {"completion": "complete", "age_policy": "limited", "age_min": 18, "age_max": 30}
    assert engine.evaluate(opp(review=review), prof(age_range="35plus"))["status"] == K.NOT_ELIGIBLE


# ---------------------------------------------------------------- school level

def test_school_level_scholarship_matches_a_school_student_and_not_a_masters_one():
    school = opp(education_levels=",matric,grade9,")
    young = prof(completed="none", current_status="studying", current_level="matric", desired_degree="school", grading_scale="percentage", grade=None)
    r = engine.evaluate(school, young)
    assert by_id(r, "degree") == "pass" and by_id(r, "qualification") == "pass" and by_id(r, "marks") == "pass" and r["status"] == K.ELIGIBLE
    assert by_id(engine.evaluate(opp(), young), "degree") == "fail"                       # a masters scholarship is not for a matric student
    assert by_id(engine.evaluate(school, prof()), "degree") == "fail"                      # and the reverse


def test_intermediate_student_finishing_school_is_unknown_for_undergraduate_level():
    p = prof(completed="school", current_status="studying", current_level="intermediate", desired_degree="undergrad")
    assert by_id(engine.evaluate(opp(education_levels=",undergrad,"), p), "qualification") == "unknown"


def test_validator_accepts_school_level_profile_without_any_university_grade():
    p, errors = validate_profile({"nationality": "PK", "completed": "none", "current_status": "studying", "current_level": "matric",
                                  "desired_degree": "school", "results_awaited": True})
    assert not errors and p["current_level"] == "matric" and p["results_awaited"] is True and p["grade"] is None and p["grading_scale"] == ""


def test_current_level_is_ignored_unless_the_student_is_studying():
    p, _ = validate_profile({"nationality": "PK", "completed": "bachelors", "current_status": "graduated", "current_level": "phd", "desired_degree": "masters"})
    assert p["current_level"] == ""


# ---------------------------------------------------------------- preference score

def sc(o=None, p=None):
    return scoring.preference(o or opp(), p or prof())


def test_score_is_none_and_labelled_when_no_factor_applies():
    out = sc(opp(country_code="", education_levels="", language_req="unknown", field_of_study="", funding_types=""), prof(countries=[], subjects=[], funding=[], grade=None, desired_degree=""))
    assert out["score"] is None and out["basis"] == 0 and out["breakdown"] == [] and out["label"] == K.NOT_SCORED_LABEL


def test_missing_information_earns_no_points():
    """A scholarship that states nothing comparable gets no score, instead of the old free half points."""
    bare = opp(country_code="FR", education_levels="", language_req="unknown", field_of_study="", funding_types="", other_countries="")
    out = sc(bare, prof(countries=[], subjects=["computer science"], funding=[], desired_degree="masters"))
    assert out["score"] is None


def test_only_applicable_factors_are_scored():
    out = sc(opp(language_req="unknown", field_of_study=""), prof(countries=["DE"], subjects=["computer science"], funding=[]))
    assert {b["factor"] for b in out["breakdown"]} == {"country", "education"}   # field needs a stated subject; funding was not asked


def test_maximum_and_minimum_scores_and_bounds():
    best = sc(opp(), prof())
    assert best["score"] == 100 and best["label"] == "Excellent Preference Match"
    worst = sc(opp(country_code="FR", education_levels=",phd,", field_of_study="Law", funding_types=",merit,", funding=["Merit"], min_marks="At least 90%", language_req="ielts_required"),
               prof(grading_scale="percentage", grade=50, funding=["fully_funded"], ielts_status="none"))
    assert worst["score"] == 0 and worst["label"] == "Low Preference Match"
    for o in (opp(), opp(country_code="FR")):
        for pr in (prof(), prof(countries=[]), prof(funding=["stipend"])):
            r = sc(o, pr)
            assert r["score"] is None or 0 <= r["score"] <= 100


def test_points_add_up_to_the_score_and_weights_to_one_hundred():
    out = sc(opp(), prof(funding=["fully_funded", "stipend"], grading_scale="percentage", grade=80))
    assert abs(sum(b["weight"] for b in out["breakdown"]) - 100) < 0.2
    assert abs(sum(b["points"] for b in out["breakdown"]) - out["score"]) < 0.6
    assert all(0 <= b["fit"] <= 1 for b in out["breakdown"])


def test_a_factor_the_student_did_not_ask_for_is_not_counted_even_if_the_scholarship_states_it():
    out = sc(opp(), prof(countries=[], subjects=[], funding=[]))
    assert all(b["factor"] not in ("country", "field", "funding") for b in out["breakdown"])


def test_subject_and_research_interest_are_one_preference_not_two():
    both = sc(opp(), prof(subjects=["computer science"], research_interests=["computer science"]))
    one = sc(opp(), prof(subjects=["computer science"], research_interests=[]))
    assert [b["factor"] for b in both["breakdown"]].count("field") == 1
    assert both["score"] == one["score"] and "research" not in {b["factor"] for b in both["breakdown"]}


@pytest.mark.parametrize("score,basis,label", [(100, 3, "Excellent Preference Match"), (85, 3, "Excellent Preference Match"), (84, 3, "Good Preference Match"),
                                               (70, 3, "Good Preference Match"), (69, 3, "Partial Preference Match"), (50, 3, "Partial Preference Match"),
                                               (49, 3, "Low Preference Match"), (0, 3, "Low Preference Match"),
                                               (100, 1, "Partial Preference Match"), (72, 1, "Partial Preference Match"), (40, 1, "Low Preference Match"),
                                               (None, 0, K.NOT_SCORED_LABEL)])
def test_label_boundaries_and_single_factor_cap(score, basis, label):
    assert scoring.label_for(score, basis) == label


def test_zero_or_negative_weights_are_ignored_and_the_rest_normalised():
    out = scoring.preference(opp(), prof(), weights={"country": 0, "education": 1, "academic": -3, "field": 1, "funding": 0, "language": 0})
    assert {b["factor"] for b in out["breakdown"]} == {"education", "field"} and all(b["weight"] == 50 for b in out["breakdown"])


def test_funding_wishes_from_text_only_when_text_says_so():
    s1 = sc(opp(funding_types=",partially_funded,", funding_coverage="Monthly stipend and housing"), prof(countries=[], subjects=[], funding=["stipend", "accommodation"]))
    s2 = sc(opp(funding_types=",partially_funded,", funding_coverage=""), prof(countries=[], subjects=[], funding=["stipend", "accommodation"]))
    f1 = next(b for b in s1["breakdown"] if b["factor"] == "funding")["fit"]
    f2 = next(b for b in s2["breakdown"] if b["factor"] == "funding")["fit"]
    assert f1 == 1.0 and f2 == 0.0


def test_having_no_language_test_is_a_real_answer_but_unknown_requirement_is_skipped():
    need = opp(language_req="ielts_required")
    fit = lambda st: next(b for b in sc(need, prof(ielts_status=st))["breakdown"] if b["factor"] == "language")["fit"]
    assert (fit("have"), fit("planned"), fit("none")) == (1.0, 0.5, 0.0)
    assert "language" not in {b["factor"] for b in sc(opp(language_req="unknown"), prof())["breakdown"]}


def test_academic_factor_only_when_a_comparable_minimum_exists():
    names = lambda o, p: {b["factor"] for b in sc(o, p)["breakdown"]}
    assert "academic" in names(opp(min_marks="At least 70%"), prof(grading_scale="percentage", grade=75))
    assert "academic" not in names(opp(min_marks="At least 70%"), prof(grading_scale="cgpa4", grade=3.5))
    assert "academic" not in names(opp(min_marks=""), prof(grading_scale="percentage", grade=75))
    assert "academic" not in names(opp(min_marks="At least 70%"), prof(grading_scale="percentage", grade=None))


def test_preference_never_changes_eligibility_status():
    base = opp()
    statuses = {engine.evaluate(base, prof(countries=c, subjects=s, funding=f))["status"] for c in ([], ["DE"], ["FR"]) for s in ([],) for f in ([], ["stipend"], ["fully_funded", "travel"])}
    assert len(statuses) == 1   # whatever the country and funding wishes are, the status is one and the same


def test_rule_checks_never_import_or_call_the_preference_scoring():
    assert not hasattr(rules, "scoring") and not hasattr(rules, "preference")


# ---------------------------------------------------------------- ranking, validation

def test_results_are_ranked_by_eligibility_tier_then_score(client_app):
    res = engine.match(prof())
    tier = {c: i for i, c in enumerate(K.STATUS_ORDER)}
    order = [tier[r["category"]] for r in res]
    assert order == sorted(order)
    assert engine.summary(res)["total"] == len(res) > 100


def test_no_ranking_puts_not_eligible_above_a_match(client_app):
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


def test_profiles_saved_before_current_level_existed_still_validate():
    p, errors = validate_profile({"nationality": "PK", "completed": "school", "current_status": "studying", "desired_degree": "undergrad"})
    assert not errors and p["current_level"] == ""


def test_the_profile_form_asks_for_current_level_when_studying(client_app):
    html = client_app.test_client().get("/scholarship-matcher/discover/profile").get_data(as_text=True)
    js = open("app/static/js/discover.js").read()
    assert 'name="current_level"' in html and 'name="results_awaited"' in html and "Matric" in html and "Choose what you are studying now." in js


def test_none_is_a_valid_completed_level_and_unknown_levels_are_rejected():
    assert not validate_profile({"nationality": "PK", "completed": "none", "current_status": "studying", "current_level": "matric", "desired_degree": "school"})[1]
    assert "completed" in validate_profile({"nationality": "PK", "completed": "kindergarten", "desired_degree": "masters"})[1]
    assert "desired_degree" in validate_profile({"nationality": "PK", "completed": "bachelors", "desired_degree": "diploma"})[1]
