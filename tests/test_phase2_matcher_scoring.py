"""Phase 2: the preference score (subject scope, related subjects, unknown-data cap, hard filters, per-factor status)."""
from app.matcher import scoring as S

STUDENT = {"nationality": "PK", "desired_degree": "masters", "grading_scale": "cgpa4", "grade": 3.45, "ielts_status": "have", "ielts_score": 7.0,
           "countries": ["DE", "SE", "NL", "IT"], "subjects": ["Computer Science", "Artificial Intelligence"], "universities": ["TU Munich", "KTH"],
           "research_interests": ["machine learning"], "funding": ["fully_funded", "stipend"]}


def opp(**kw):
    base = {"country_code": "DE", "other_countries": "", "education_levels": ",masters,", "field_of_study": "Computer Science and AI", "funding_types": ",fully_funded,",
            "funding_coverage": "Tuition and monthly stipend", "language_req": "ielts_required", "min_marks": "", "organization": "Technical University of Munich",
            "title": "TUM Scholarship", "summary": "", "overview": "", "organization_info": ""}
    base.update(kw)
    return base


def test_all_chosen_countries_count_not_only_the_first():
    for code in ("DE", "SE", "NL", "IT"):
        assert S.factor_country(opp(country_code=code), STUDENT)[0] == 1.0
    assert S.factor_country(opp(country_code="FR"), STUDENT)[0] == 0.0


def test_subject_scope_all_list_and_not_stated():
    assert S.subject_scope(opp(field_of_study="All subjects"))[0] == "all"
    assert S.subject_scope(opp(field_of_study="Water engineering"))[0] == "list"
    assert S.subject_scope(opp(field_of_study=""))[0] == "unknown"
    assert S.factor_field(opp(field_of_study=""), STUDENT) is None            # not stated is never a free point
    assert S.factor_field(opp(field_of_study="All subjects"), STUDENT)[0] == 1.0


def test_related_subjects_match_but_unrelated_do_not():
    assert S.factor_field(opp(field_of_study="Data Science"), STUDENT)[0] == 1.0
    assert S.factor_field(opp(field_of_study="Water Vulnerability Engineering in Spatial Sciences"), STUDENT)[0] == 0.0


def test_a_water_engineering_listing_is_not_a_top_match_for_the_cs_student():
    good = S.preference(opp(), STUDENT)["score"]
    waves = S.preference(opp(field_of_study="Water Vulnerability Engineering", funding_types=",partially_funded,", country_code="NL",
                             organization="WAVES consortium", title="Erasmus Mundus MSc WAVES"), STUDENT)["score"]
    assert good > waves and waves < 70
    assert S.hard_excluded(opp(funding_types=",partially_funded,"), STUDENT)      # and a partly funded listing is not shown to this student at all


def test_unknown_data_never_raises_the_score_and_caps_at_80():
    sparse = opp(field_of_study="", funding_types="", funding_coverage="", education_levels="", language_req="unknown", organization="", title="")
    r = S.preference(sparse, STUDENT)
    assert r["score"] is None or r["score"] <= 80
    assert {u["factor"] for u in r["unknown"]} >= {"field", "funding", "education"}


def test_each_factor_has_a_status():
    r = S.preference(opp(), STUDENT)
    assert {b["status"] for b in r["breakdown"]} <= {"match", "partial", "mismatch"}
    assert r["score"] >= 85


def test_fully_funded_is_a_hard_filter_unless_partial_is_included():
    partial = opp(funding_types=",partially_funded,")
    assert S.hard_excluded(partial, STUDENT)
    assert not S.hard_excluded(partial, {**STUDENT, "include_partial": True})
    assert not S.hard_excluded(opp(funding_types=""), STUDENT)                 # unknown funding stays visible
    assert S.hard_excluded(opp(country_code="FR"), STUDENT)


def test_preferred_university_is_a_small_bonus():
    assert S.factor_university(opp(), STUDENT)[0] == 1.0 or S.factor_university(opp(organization="TU Munich"), STUDENT)[0] == 1.0
    assert S.factor_university(opp(organization="University of Oslo", title="Oslo"), STUDENT)[0] == 0.0
