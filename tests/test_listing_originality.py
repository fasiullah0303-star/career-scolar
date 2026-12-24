"""Sentences reworded in our own words (seed/listing_corrections_u7.json): the file is well formed, the seed holds the same
text, every number, date, amount and link of the old wording survives, nothing was cut short, and the correction applies
once without touching an admin's edit."""
import collections
import html as htmllib
import json
import re
from pathlib import Path

import pytest

from app import create_app
from app import opportunities as O
from app import taxonomy as T
from app.bootstrap import CORRECTABLE, apply_listing_corrections
from app.db import execute, query

ROOT = Path(__file__).resolve().parent.parent
ROWS = json.loads((ROOT / "seed" / "listing_corrections_u7.json").read_text(encoding="utf-8"))
SEED = json.loads((ROOT / "seed" / "opportunities.json").read_text(encoding="utf-8"))
BY_SLUG = {x["slug"]: x for x in SEED}
FACTS = re.compile(r"\d[\d.,]*\d|\d|https?://\S+|www\.\S+[a-z]|[\w.+-]+@[\w-]+\.[\w.]+")


def _facts(text):
    return collections.Counter(t.rstrip(".,") for t in FACTS.findall(text))


def test_file_is_well_formed():
    assert len(ROWS) >= 150
    seen = set()
    for r in ROWS:
        assert set(r) == {"slug", "field", "old", "new"}
        assert r["field"] in CORRECTABLE
        assert r["slug"] in BY_SLUG, r["slug"]
        assert (r["slug"], r["field"]) not in seen
        seen.add((r["slug"], r["field"]))
        assert r["old"] and r["new"] and r["old"] != r["new"]
        assert r["new"] == r["new"].strip() and "  " not in r["new"]


def test_the_seed_holds_the_same_text():
    for r in ROWS:
        assert BY_SLUG[r["slug"]][r["field"]] == r["new"], (r["slug"], r["field"])


def test_no_number_date_amount_or_link_was_lost():
    for r in ROWS:
        lost = _facts(r["old"]) - _facts(r["new"])
        assert not lost, (r["slug"], r["field"], dict(lost))


def test_nothing_was_cut_short_or_padded():
    for r in ROWS:
        a, b = len(r["old"].split()), len(r["new"].split())
        assert 0.8 <= b / a <= 1.3, (r["slug"], r["field"], a, b)
        # list items and Q/A prefixes keep their shape
        assert r["old"].count("\n- ") == r["new"].count("\n- ")
        assert r["old"].startswith("- ") == r["new"].startswith("- ")
        assert r["old"].startswith("A: ") == r["new"].startswith("A: ")


def test_no_filler_or_marketing_words_were_added():
    for r in ROWS:
        for w in ("unlock", "ultimate", "world-class", "prestigious", "dream", "life-changing"):
            assert w not in r["new"].lower() or w in r["old"].lower(), (r["slug"], w)


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    return create_app({"TESTING": True})


def _save_as_it_was(row, slug):
    """A listing that holds exactly what the live site held before this round: the old wording."""
    item = dict(BY_SLUG[row["slug"]], slug=slug, deadline_date="2999-12-15")
    item["title"] = "Test " + slug[:30]
    for k, v in list(item.items()):
        if isinstance(v, list):
            item[k] = "," + ",".join(str(i) for i in v) + "," if v else ""
    item["education_levels"] = item.get("education_levels", "")
    O.save(item)
    execute(f"UPDATE opportunities SET {row['field']} = ? WHERE slug = ?", (row["old"], slug))


def test_applies_once_shows_on_the_page_and_never_over_an_admin_edit(app):
    scholarship_rows = [r for r in ROWS if BY_SLUG[r["slug"]]["kind"] == "scholarship" and r["field"] == "overview"]
    first, second = scholarship_rows[0], scholarship_rows[1]
    with app.app_context():
        _save_as_it_was(first, first["slug"])
        _save_as_it_was(second, second["slug"])
        execute("UPDATE opportunities SET overview = ? WHERE slug = ?", ("Set by an admin", second["slug"]))
        assert apply_listing_corrections() >= 1
        got = lambda s: query("SELECT overview AS v FROM opportunities WHERE slug = ?", (s,), one=True)["v"]
        assert got(first["slug"]) == first["new"]
        assert got(second["slug"]) == "Set by an admin"
        assert apply_listing_corrections() == 0
    page = htmllib.unescape(app.test_client().get(f"/scholarships/{first['slug']}").get_data(as_text=True))
    flat = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
    assert first["new"].split(". ")[0][:80] in flat
