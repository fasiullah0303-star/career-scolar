"""A student can answer "Any" (ticked or typed): it never filters a listing out and never counts against it."""
from app.matcher.scoring import hard_excluded, preference
from app.matcher.validators import validate_profile

OPP = {"country_code": "GB", "other_countries": "", "education_levels": "masters", "field_of_study": "Law", "organization": "Example University",
       "title": "Example award", "funding_types": "partially_funded", "language_req": "unknown", "min_marks": ""}
BASE = {"nationality": "PK", "desired_degree": "masters", "completed": "bachelors"}


def test_typed_any_is_no_preference():
    p, errors = validate_profile(dict(BASE, universities=["Any"], subjects=["AI", "any subject"]))
    assert not errors and p["universities"] == [] and p["subjects"] == [] and p["any"] == ["subjects", "universities"]


def test_ticked_any_clears_the_choice_and_does_not_filter_or_penalise():
    p, errors = validate_profile(dict(BASE, countries=["DE"], universities=["Oxford"], funding=["fully_funded"], any=["countries", "universities", "funding"]))
    assert not errors and p["countries"] == p["universities"] == p["funding"] == []
    assert hard_excluded(OPP, p) == ""
    factors = {b["factor"] for b in preference(OPP, p)["breakdown"]}
    assert not factors & {"country", "university", "funding"}


def test_a_word_containing_any_is_still_a_real_choice():
    p, _ = validate_profile(dict(BASE, universities=["Albany"]))
    assert p["universities"] == ["Albany"] and p["any"] == []
