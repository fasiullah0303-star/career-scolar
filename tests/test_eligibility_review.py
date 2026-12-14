"""Admin completion of eligibility data, and its effect on what the matcher may call Eligible."""
import re

import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.db import connect
from app.matcher import config as K
from app.matcher import engine, review as R
from app.matcher.validators import validate_profile
from app.utils import iso_utc

PROFILE = {"nationality": "PK", "completed": "bachelors", "current_status": "graduated", "desired_degree": "masters", "age_range": "25-34",
           "subjects": ["computer science"]}


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    conn = connect(app.config["DATABASE"])
    conn.execute("INSERT INTO admin_users (email, password_hash, created_at) VALUES (?, ?, ?)", ("admin@example.com", generate_password_hash("correct horse battery staple"), iso_utc()))
    conn.commit()
    conn.close()
    return app


@pytest.fixture()
def admin(app):
    c = app.test_client()
    t = re.search(r'name="_csrf" value="([^"]+)"', c.get("/admin/login").get_data(as_text=True)).group(1)
    c.post("/admin/login", data={"_csrf": t, "email": "admin@example.com", "password": "correct horse battery staple"})
    return c


def csrf(c, path):
    return re.search(r'name="_csrf" value="([^"]+)"', c.get(path).get_data(as_text=True)).group(1)


def db(app):
    return connect(app.config["DATABASE"])


def make_ready(app, opp_id):
    """Fill the listing the way an admin would after reading the official page."""
    conn = db(app)
    conn.execute("UPDATE opportunities SET eligible_countries = ',ALL,', language_req = 'none', education_levels = ',masters,', verification_status = 'verified', "
                 "official_source_url = 'https://example.org/official', min_marks = '', field_of_study = '', state_tmp = NULL WHERE id = ?".replace(", state_tmp = NULL", ""), (opp_id,))
    conn.commit()
    conn.close()


def first_open_scholarship(app):
    with app.app_context():
        for o in engine.load_scholarships():
            if o["state"] in ("open", "closing", "upcoming"):
                return o["id"]


def post_review(c, opp_id, **over):
    data = {"_csrf": csrf(c, f"/admin/eligibility/{opp_id}"), "completion": "complete", "age_policy": "none", "age_min": "", "age_max": "", "note": ""}
    data.update(over)
    return c.post(f"/admin/eligibility/{opp_id}", data=data, follow_redirects=True).get_data(as_text=True)


def test_admin_pages_need_a_login(app):
    c = app.test_client()
    assert c.get("/admin/eligibility").status_code in (302, 401, 403)
    assert c.get("/admin/eligibility/1").status_code in (302, 401, 403)
    assert c.post("/admin/eligibility/1", data={"completion": "complete"}).status_code in (302, 400, 401, 403)


def test_queue_lists_missing_fields_source_verification_and_status(admin):
    html = admin.get("/admin/eligibility").get_data(as_text=True)
    assert "Missing or unconfirmed" in html and "Eligible nationalities" in html and "Open source" in html
    assert "Not started" in html and "Last verified" in html and "Verification" in html


@pytest.mark.parametrize("f", ["pending", "in_progress", "complete", "ready", "all", "bogus"])
def test_queue_filters_and_pagination_do_not_error(admin, f):
    assert admin.get(f"/admin/eligibility?f={f}&q=a&page=2").status_code == 200
    assert admin.get("/admin/eligibility?page=abc").status_code == 200


def test_every_published_scholarship_starts_as_not_started(app):
    with app.app_context():
        assert R.load() == {}
        assert all(o["review"]["completion"] == "pending" for o in engine.load_scholarships())


def test_cannot_mark_complete_while_key_fields_are_unknown(app, admin):
    oid = first_open_scholarship(app)
    conn = db(app)
    conn.execute("UPDATE opportunities SET eligible_countries = '', language_req = 'unknown' WHERE id = ?", (oid,))
    conn.commit()
    page = post_review(admin, oid)
    assert "cannot be marked complete" in page and "eligible nationalities" in page and "language requirement" in page
    assert db(app).execute("SELECT COUNT(*) FROM eligibility_review").fetchone()[0] == 0


def test_cannot_complete_without_an_age_policy_or_with_unverified_listing(app, admin):
    oid = first_open_scholarship(app)
    make_ready(app, oid)
    assert "age policy" in post_review(admin, oid, age_policy="unknown")
    conn = db(app)
    conn.execute("UPDATE opportunities SET verification_status = 'partially_verified' WHERE id = ?", (oid,))
    conn.commit()
    assert "not marked as verified" in post_review(admin, oid)
    make_ready(app, oid)
    assert "no minimum or maximum age" in post_review(admin, oid, age_policy="limited")


def test_completing_a_ready_listing_saves_it_and_audits(app, admin):
    oid = first_open_scholarship(app)
    make_ready(app, oid)
    assert "Eligibility review saved" in post_review(admin, oid, note="Read on the official page")
    row = db(app).execute("SELECT * FROM eligibility_review WHERE opportunity_id = ?", (oid,)).fetchone()
    assert row["completion"] == "complete" and row["age_policy"] == "none" and row["reviewed_by"] and row["reviewed_at"]
    assert db(app).execute("SELECT COUNT(*) FROM audit_log WHERE entity = 'eligibility_review'").fetchone()[0] == 1


def test_in_progress_can_be_saved_with_missing_data(app, admin):
    oid = first_open_scholarship(app)
    assert "Eligibility review saved" in post_review(admin, oid, completion="in_progress", age_policy="unknown")


@pytest.mark.parametrize("over", [{"age_min": "-3"}, {"age_min": "abc", "age_policy": "limited"}, {"age_max": "500", "age_policy": "limited"},
                                  {"age_min": "40", "age_max": "20", "age_policy": "limited"}, {"completion": "done"}, {"age_policy": "maybe"}])
def test_bad_review_input_is_rejected_and_nothing_is_saved(app, admin, over):
    oid = first_open_scholarship(app)
    make_ready(app, oid)
    page = post_review(admin, oid, **over)
    if over.get("age_min") == "-3":   # ignored when the policy is not "limited": the numbers are dropped, the rest is valid
        return
    assert "Eligibility review saved" not in page
    assert db(app).execute("SELECT COUNT(*) FROM eligibility_review").fetchone()[0] == 0


def test_review_form_needs_csrf(app, admin):
    oid = first_open_scholarship(app)
    assert admin.post(f"/admin/eligibility/{oid}", data={"completion": "complete", "age_policy": "none"}).status_code == 400


def test_review_page_for_unknown_or_job_listing_is_404(app, admin):
    assert admin.get("/admin/eligibility/999999").status_code == 404
    with app.app_context():
        job = db(app).execute("SELECT id FROM opportunities WHERE kind = 'job' LIMIT 1").fetchone()[0]
    assert admin.get(f"/admin/eligibility/{job}").status_code == 404


def test_only_a_completed_review_lets_the_matcher_say_eligible(app, admin):
    oid = first_open_scholarship(app)
    make_ready(app, oid)
    profile, _ = validate_profile(PROFILE)
    with app.app_context():
        before = next(r for r in engine.match(profile, [oid]))
        assert before["status"] == K.LIKELY and before["status"] != K.ELIGIBLE
    post_review(admin, oid, completion="in_progress", age_policy="none")
    with app.app_context():
        assert next(r for r in engine.match(profile, [oid]))["status"] == K.LIKELY
    post_review(admin, oid)
    with app.app_context():
        after = next(r for r in engine.match(profile, [oid]))
        assert after["status"] == K.ELIGIBLE and after["confidence"]["unknown"] == 0
    # the admin undoing the review takes the claim back
    post_review(admin, oid, completion="pending")
    with app.app_context():
        assert next(r for r in engine.match(profile, [oid]))["status"] == K.LIKELY


def test_a_stated_age_limit_blocks_a_student_outside_it(app, admin):
    oid = first_open_scholarship(app)
    make_ready(app, oid)
    post_review(admin, oid, age_policy="limited", age_min="18", age_max="24")
    old, _ = validate_profile(dict(PROFILE, age_range="35plus"))
    mid, _ = validate_profile(dict(PROFILE, age_range="18-24"))
    with app.app_context():
        assert next(r for r in engine.match(old, [oid]))["status"] == K.NOT_ELIGIBLE
        assert next(r for r in engine.match(mid, [oid]))["status"] == K.ELIGIBLE


def test_deleting_a_listing_removes_its_review_row(app):
    oid = first_open_scholarship(app)
    conn = db(app)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("INSERT INTO eligibility_review (opportunity_id, completion, age_policy) VALUES (?, 'in_progress', 'unknown')", (oid,))
    conn.execute("DELETE FROM opportunities WHERE id = ?", (oid,))
    conn.commit()
    assert conn.execute("SELECT COUNT(*) FROM eligibility_review").fetchone()[0] == 0


def test_table_rejects_invalid_values_at_the_database_level(app):
    conn = db(app)
    oid = first_open_scholarship(app)
    for sql in ("INSERT INTO eligibility_review (opportunity_id, completion) VALUES (%d, 'finished')" % oid,
                "INSERT INTO eligibility_review (opportunity_id, age_policy) VALUES (%d, 'sometimes')" % oid,
                "INSERT INTO eligibility_review (opportunity_id, age_min) VALUES (%d, 999)" % oid):
        with pytest.raises(Exception):
            conn.execute(sql)
        conn.rollback()


def test_missing_fields_helper_names_exactly_what_is_absent(app):
    with app.app_context():
        o = next(x for x in __import__("app.db", fromlist=["query"]).query("SELECT * FROM opportunities WHERE kind = 'scholarship' LIMIT 1"))
        names = R.missing(dict(o) | {"eligible_countries": "", "language_req": "unknown", "min_marks": "", "official_source_url": ""}, R.default())
    assert {"Eligible nationalities (or ALL)", "Language requirement", "Minimum marks (or confirm none)", "Official source URL", "Age limit (or confirm none)"} <= set(names)
