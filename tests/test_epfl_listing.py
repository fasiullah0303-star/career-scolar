"""EPFL Master Excellence Fellowship: only facts the official EPFL pages state (rechecked 16 Dec 2026)."""
import json
import re
from pathlib import Path

import pytest

from app import create_app
from app.bootstrap import apply_listing_corrections
from app.db import connect, query

SLUG = "epfl-master-excellence-fellowships-2027"
SEED = Path(__file__).resolve().parent.parent / "seed" / "opportunities.json"
R5 = Path(__file__).resolve().parent.parent / "seed" / "listing_corrections_r5.json"


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    # the seed skips listings whose deadline has passed (EPFL's was 15 Dec 2026), so load the seed record with a future date
    from app import opportunities as O
    item = next(x for x in json.loads(SEED.read_text(encoding="utf-8")) if x["slug"] == SLUG)
    item["deadline_date"] = "2999-12-15"
    from app import taxonomy as T
    with app.app_context():
        item["education_levels"] = T.join_multi(item["education_levels"], T.codes(T.EDU_LEVELS))
        item["funding_types"] = T.join_multi(item["funding_types"], T.codes(T.FUNDING_TYPES))
        O.save(item)
    return app


def test_seed_file_itself_is_clean():
    item = next(x for x in json.loads(SEED.read_text(encoding="utf-8")) if x["slug"] == SLUG)
    text = json.dumps(item)
    assert "31 March" not in text and "Round 2" not in text and "need a visa" not in text and "CHF 10,000" in text


def page(app):
    return app.test_client().get(f"/scholarships/{SLUG}").get_data(as_text=True)


def test_page_has_no_second_round_or_visa_advice_and_states_the_amount(app):
    html = re.sub(r"\s+", " ", page(app))
    for gone in ("31 March", "Round 2", "second round", "15 April", "need a visa"):
        assert gone not in html, gone
    assert "CHF 10,000 per semester" in html and "15 December" in html and "late March" in html


def test_closed_status_and_dates_do_not_contradict(app):
    with app.app_context():
        r = query("SELECT deadline_note, important_dates, verification_notes, last_verified_at FROM opportunities WHERE slug = ?", (SLUG,), one=True)
    assert "31 March" not in (r["deadline_note"] + r["important_dates"])
    assert "notification, not an application deadline" in r["important_dates"]
    assert r["last_verified_at"].startswith("2026-12-16") and "second fellowship round" in r["verification_notes"]


def test_existing_database_is_corrected_exactly_once_and_admin_edits_are_kept(app):
    rows = json.loads(R5.read_text(encoding="utf-8"))
    assert {r["field"] for r in rows} >= {"overview", "important_dates", "funding_coverage", "deadline_note", "verification_notes"}
    with connect(app.config["DATABASE"]) as db:       # put the database back to what an older deployment holds
        for r in rows:
            db.execute(f"UPDATE opportunities SET {r['field']} = ? WHERE slug = ?", (r["old"], SLUG))
        db.execute("UPDATE opportunities SET eligibility = ? WHERE slug = ?", ("Edited by an admin.", SLUG))
    with app.app_context():
        changed = apply_listing_corrections()
        assert changed == len(rows) - 1   # every field except the one an admin edited
        again = apply_listing_corrections()
        r = query("SELECT * FROM opportunities WHERE slug = ?", (SLUG,), one=True)
    assert "31 March" not in r["important_dates"] and "CHF 10,000" in r["funding_coverage"]
    assert r["eligibility"] == "Edited by an admin."
    assert again == 0


def test_a_field_an_admin_has_edited_is_never_overwritten(app):
    rows = json.loads(R5.read_text(encoding="utf-8"))
    with connect(app.config["DATABASE"]) as db:
        db.execute("UPDATE opportunities SET important_dates = ? WHERE slug = ?", ("Admin wording", SLUG))
    with app.app_context():
        apply_listing_corrections()
        assert query("SELECT important_dates FROM opportunities WHERE slug = ?", (SLUG,), one=True)[0] == "Admin wording"
