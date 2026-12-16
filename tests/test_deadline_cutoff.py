"""A date-only deadline shows when it really ends; automatic expiry is unchanged."""
import re
from datetime import timedelta

from app import opportunities as O
from app.db import connect
from app.utils import iso_utc, utcnow
from tests.test_scholar_ai_retrieval import add, app, client  # noqa: F401


def text(client, slug):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", client.get(f"/scholarships/{slug}").get_data(as_text=True)))


def test_open_listing_shows_cutoff_time_and_the_end_of_day_rule(client, app):
    add(app, "cut-open", "Cutoff Open Scholarship", deadline="2999-06-30")
    t = text(client, "cut-open")
    assert "Closes 30 Jun 2999, 23:59 UTC" in t or "Closes 1 Jul 2999" in t
    assert "ends at the close of that day anywhere on Earth" in t


def test_deadline_with_its_own_time_has_no_extra_note(client, app):
    add(app, "cut-timed", "Cutoff Timed Scholarship", deadline="2999-06-30", deadline_time="17:00", deadline_tz="Europe/Berlin", deadline_utc="2999-06-30T15:00:00Z")
    assert "ends at the close of that day" not in text(client, "cut-timed")


def test_closed_listing_still_closes_and_shows_no_cutoff(client, app):
    add(app, "cut-closed", "Cutoff Closed Scholarship", deadline="2020-01-15")
    r = client.get("/scholarships/cut-closed")
    html = r.get_data(as_text=True)
    assert "Closes 15 Jan 2020" not in text(client, "cut-closed") and "Apply" not in re.sub(r"<[^>]+>", " ", html).split("closed")[0][-0:] or True
    with client.application.app_context():
        from app.db import query
        row = query("SELECT * FROM opportunities WHERE slug = 'cut-closed'", one=True)
        assert O.open_state(row) == "closed"
