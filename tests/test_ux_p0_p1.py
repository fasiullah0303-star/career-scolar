"""UX audit P0/P1: compact cookie bar, Buddy placement, Scholar AI off-state, the "Can I apply?" box, homepage start, phone Apply bar."""
import re
from pathlib import Path

import pytest

from app import create_app
from app import opportunities as O

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "app/static/css/site.css").read_text(encoding="utf-8")
BUDDY_CSS = (ROOT / "app/static/css/scholar-buddy.css").read_text(encoding="utf-8")
BUDDY_JS = (ROOT / "app/static/js/scholar-buddy.js").read_text(encoding="utf-8")
BAR_JS = (ROOT / "app/static/js/detail-bar.js").read_text(encoding="utf-8")


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    a = create_app({"TESTING": True})
    a.test_cli_runner().invoke(args=["seed"])
    return a


def _scholarship_path(client, query="/scholarships?funding=fully_funded"):
    html = client.get(query).get_data(as_text=True)
    return re.search(r'href="(/scholarships/[^"#?]+)"', html).group(1)


# ---------------------------------------------------------------- P0: cookie bar and Buddy

def test_cookie_bar_has_compact_layouts_and_keeps_every_choice():
    assert "@media (min-width: 721px)" in CSS and "grid-template-columns: minmax(0, 1fr) auto" in CSS
    assert re.search(r"@media \(max-width: 720px\) \{\s*\.cookie-bar \{[^}]*bottom: 8px", CSS)
    assert "[data-cb-actions] { flex-wrap: nowrap" in CSS
    base = (ROOT / "app/templates/base.html").read_text(encoding="utf-8")
    for hook in ("data-consent-reject", "data-consent-accept", "data-consent-settings", "Saying no does not change what you can read or use"):
        assert hook in base


def test_buddy_default_spot_is_bottom_right():
    # the owner moved the Buddy's home to the bottom right (tests/test_scholar_buddy.py)
    assert re.search(r"\.sb \{[^}]*right: 18px; bottom: 18px", BUDDY_CSS) and not re.search(r"\.sb \{[^}]*left: 18px", BUDDY_CSS)
    assert 'classList.add("sb-right")' in BUDDY_JS            # its speech bubble opens leftwards from that corner


def test_buddy_starts_as_a_small_button_on_phones_until_the_visitor_chooses():
    assert 'saved.hidden === undefined && phone' in BUDDY_JS
    assert "(max-width: 720px)" in BUDDY_JS
    # their own choice is still stored by the existing hide / restore code
    assert "saved.hidden = !!h" in BUDDY_JS


# ---------------------------------------------------------------- P0: Scholar AI availability

def test_scholar_ai_off_shows_alternatives_and_no_chat_box(app, monkeypatch):
    from app.scholar_ai import usage
    monkeypatch.setattr(usage, "configured", lambda: False)
    html = app.test_client().get("/scholarship-matcher/assistant").get_data(as_text=True)
    assert "Scholar AI is not available right now" in html and "data-ai-off" in html
    assert "data-prompt=" not in html, "starter questions must not be offered when nobody can answer them"
    assert re.search(r"<form class=\"ai-form\" data-form hidden>", html)
    for target in ("funding=fully_funded", "/scholarship-matcher", "/guides", "/scholar-manager"):
        assert target in html, target
    assert 'data-ready="no"' in html


def test_scholar_ai_on_keeps_the_normal_chat(app, monkeypatch):
    from app.scholar_ai import usage
    monkeypatch.setattr(usage, "configured", lambda: True)
    html = app.test_client().get("/scholarship-matcher/assistant").get_data(as_text=True)
    assert "data-ai-off" not in html and html.count("data-prompt=") == 6
    assert "<form class=\"ai-form\" data-form>" in html and 'data-ready="yes"' in html


# ---------------------------------------------------------------- P1: "Can I apply?" box

def _listing(**over):
    d = {"kind": "scholarship", "eligible_all": False, "eligible_names": [], "international_eligible": "unknown", "levels": [],
         "min_marks": "", "min_qualification": "", "language_req": "unknown", "language_details": "", "funding": [],
         "funding_coverage": "", "required_documents": "", "docs_unconfirmed": False, "salary_text": "", "salary_verified": False,
         "qualification": "", "experience_level": "unknown", "language_label": "Not stated"}
    d.update(over)
    return d


def test_glance_never_invents_missing_facts():
    rows = O.apply_glance(_listing())
    assert rows, "the box is still shown so the student sees what is unknown"
    assert all(r["missing"] and r["value"] == O.NOT_STATED for r in rows)
    text = " ".join(r["value"] for r in rows).lower()
    assert "international students can apply" not in text and "fully funded" not in text and "all nationalities" not in text


def test_glance_shows_only_what_the_listing_states():
    rows = {r["label"]: r for r in O.apply_glance(_listing(
        international_eligible="yes", levels=["Master's"], funding=["Fully funded"], funding_coverage="Tuition and living costs.",
        min_marks="GPA 3.0", language_req="required", language_label="English test required", language_details="IELTS 6.5"))}
    assert rows["Who can apply"]["value"] == "International students can apply"
    assert rows["Degree level"]["value"] == "Master's"
    assert rows["Grades needed"]["value"] == "GPA 3.0"
    assert rows["What it pays for"]["value"] == "Fully funded" and rows["What it pays for"]["href"] == "#funding"
    assert rows["English or language test"]["href"] == "#language"
    assert "Other requirements" not in rows and "Documents" not in rows


def test_glance_nationality_list_and_no_international_flag():
    rows = {r["label"]: r["value"] for r in O.apply_glance(_listing(eligible_names=["Pakistan", "India"]))}
    assert rows["Who can apply"] == "Students from Pakistan, India"
    rows = {r["label"]: r["value"] for r in O.apply_glance(_listing(international_eligible="no"))}
    assert rows["Who can apply"] == "Not open to international applicants"


def test_glance_for_a_job_uses_job_fields_only():
    rows = {r["label"]: r for r in O.apply_glance(_listing(kind="job", qualification="phd", qualification_label="PhD",
                                                           experience_level="entry", experience_label="Entry level"))}
    assert rows["Education needed"]["value"] == "PhD" and rows["Experience needed"]["value"] == "Entry level"
    assert rows["Pay"]["missing"] and "Degree level" not in rows


def test_quick_answer_and_box_agree_about_who_can_apply(app):
    c = app.test_client()
    html = c.get("/scholarships").get_data(as_text=True)
    checked = 0
    for path in re.findall(r'href="(/scholarships/[^"#?]+)"', html)[:30]:
        page = c.get(path).get_data(as_text=True)
        qa = re.search(r'class="quick-answer">(.*?)</p>', page, re.S).group(1)
        box = re.search(r"<section class=\"can-apply\".*?</section>", page, re.S).group(0)
        if "International students can apply" in box:
            checked += 1
            assert "Open to: not specified" not in qa, path
    assert checked, "expected a seeded listing that states international eligibility"


def test_detail_page_has_the_box_above_the_long_summary(app):
    c = app.test_client()
    html = c.get(_scholarship_path(c)).get_data(as_text=True)
    assert 'id="can-apply"' in html and "Can I apply?" in html
    assert html.index('id="can-apply"') < html.index('class="opp-summary"')
    assert html.count('class="can-apply"') == 2 and "ca-slot-top" in html, "one copy under the title for phones, one in the article for wide screens"
    assert html.index("ca-slot-top") < html.index('class="apply-panel"'), "on phones the box comes before the Apply panel"
    assert "Who can apply" in html and "Degree level" in html
    # the full eligibility section is still there
    assert 'id="eligibility"' in html


def test_missing_facts_are_marked_not_stated_on_the_page(app):
    c = app.test_client()
    seen_missing = False
    for q in ("/scholarships?funding=fully_funded", "/scholarships"):
        html = c.get(q).get_data(as_text=True)
        for path in re.findall(r'href="(/scholarships/[^"#?]+)"', html)[:12]:
            page = c.get(path).get_data(as_text=True)
            box = re.search(r"<section class=\"can-apply\".*?</section>", page, re.S).group(0)
            if "ca-missing" in box:
                seen_missing = True
                assert "Not stated. Check the official page." in box
    assert seen_missing, "expected at least one seeded listing with an unstated detail"


# ---------------------------------------------------------------- P1: homepage and phone bar

def test_homepage_has_one_main_action_and_quick_starts(app):
    html = app.test_client().get("/").get_data(as_text=True)
    hero = re.search(r'<section class="hero-card".*?</section>', html, re.S).group(0)
    assert len(re.findall(r'class="btn btn-primary', hero)) == 1
    assert 'href="/scholarship-matcher/discover"' in hero and "Find My Scholarship" in hero
    for link in ("funding=fully_funded", "lv=g_masters", "lv=g_phd"):
        assert link in hero, link
    assert 'id="opportunities"' in html


def test_apply_bar_is_phone_only_and_does_not_replace_the_real_button(app):
    c = app.test_client()
    html = c.get(_scholarship_path(c)).get_data(as_text=True)
    assert "data-apply-bar" in html and "js/detail-bar.js" in html
    assert re.search(r"<div class=\"apply-bar\" data-apply-bar hidden>", html)
    assert html.count("Apply on Official Website") >= 1            # the original button remains
    assert re.search(r"\.apply-bar \{ display: none; \}", CSS)
    assert re.search(r"@media \(max-width: 720px\) \{\s*\.apply-bar:not\(\[hidden\]\)", CSS)
    assert "r.bottom < 0 || r.top > window.innerHeight" in BAR_JS and "innerHTML" not in BAR_JS and "localStorage" not in BAR_JS
