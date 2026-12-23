"""Deduplication round (seed/listing_corrections_u5.json: filler lines removed, 57 template-heavy listings rewritten) (seed/listing_corrections_u5.json): the file is well formed, only touches the
fields it should, respects SEO length limits, and applies once and never over an admin's edit."""
import json
from pathlib import Path

import pytest

from app import create_app
from app import opportunities as O
from app import taxonomy as T
from app.bootstrap import CORRECTABLE, apply_listing_corrections
from app.db import execute, query

ROOT = Path(__file__).resolve().parent.parent
U2 = ROOT / "seed" / "listing_corrections_u5.json"
SEED = ROOT / "seed" / "opportunities.json"
ROWS = json.loads(U2.read_text(encoding="utf-8"))
FIELDS = {"meta_title", "meta_description", "summary", "overview", "eligibility", "required_documents",
          "application_procedure", "important_dates", "organization_info", "faq", "applicant_notes", "salary_text"}


def test_file_is_well_formed():
    assert len({r["slug"] for r in ROWS}) >= 100
    seen = set()
    for r in ROWS:
        assert set(r) == {"slug", "field", "old", "new"}
        assert r["field"] in CORRECTABLE and r["field"] in FIELDS
        assert r["old"] != r["new"] and r["new"].strip()
        assert (r["slug"], r["field"]) not in seen
        seen.add((r["slug"], r["field"]))


def test_seo_text_fits_search_results_and_has_no_filler():
    for r in ROWS:
        if r["field"] == "meta_title":
            assert len(r["new"]) <= 60, r["new"]
        if r["field"] == "meta_description":
            assert 100 <= len(r["new"]) <= 165, (len(r["new"]), r["new"])
    text = " ".join(r["new"] for r in ROWS).lower()
    for filler in ("ultimate guide", "unlock", "delve", "game-changer", "in today's", "look no further", "embark"):
        assert filler not in text, filler


def test_the_repeated_filler_is_gone_from_every_listing():
    seed = json.loads(SEED.read_text(encoding="utf-8"))
    blob = {x["slug"]: json.dumps(x, ensure_ascii=False) for x in seed}
    for needle in ("Visa and work-permit sponsorship: Not specified by the official source",
                   "Inria's diversity policy",
                   "Closing date: Not specified by the official source.",
                   "The official page lists the documents to submit"):
        assert [s for s, b in blob.items() if needle in b] == [], needle
    assert [x["slug"] for x in seed if (x.get("overview") or "").lstrip().startswith("The role:")] == []
    assert [x["slug"] for x in seed if (x.get("summary") or "").lstrip().startswith("Master's scholarship from")] == []


def test_no_listing_is_mostly_text_shared_with_other_listings():
    import re
    from collections import defaultdict
    seed = json.loads(SEED.read_text(encoding="utf-8"))
    fields = ("summary", "overview", "eligibility", "required_documents", "application_procedure", "important_dates",
              "organization_info", "faq", "applicant_notes")

    def sentences(x):
        for f in fields:
            for s in re.split(r"(?<=[.!?])\s+|\n", x.get(f) or ""):
                s = re.sub(r"^\d+\.\s*", "", s.strip(" -*").strip())
                if s:
                    yield s
    where = defaultdict(set)
    for x in seed:
        for s in sentences(x):
            if len(s.split()) >= 6:
                where[s].add(x["slug"])
    too_shared = []
    for x in seed:
        words = shared = 0
        for s in sentences(x):
            n = len(s.split())
            words += n
            if n >= 6 and len(where[s]) >= 4:
                shared += n
        if words and shared / words > 0.2:
            too_shared.append((x["slug"], round(shared / words, 2)))
    assert too_shared == []


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    return create_app({"TESTING": True})


def _save_with_old_values(app, slug):
    """A listing that holds exactly the exported ("old") text, as the live site does."""
    kind = next(x["kind"] for x in json.loads(SEED.read_text(encoding="utf-8")) if x["slug"] == slug)
    item = next(x for x in json.loads(SEED.read_text(encoding="utf-8")) if x["kind"] == kind and x["slug"] != slug)
    item = dict(item, slug=slug, title="Test " + slug[:30], deadline_date="2999-12-15")
    for r in ROWS:
        if r["slug"] == slug and r["field"] in item:
            item[r["field"]] = r["old"]
    if "education_levels" in item:
        item["education_levels"] = T.join_multi(item["education_levels"], T.codes(T.EDU_LEVELS))
    if "funding_types" in item:
        item["funding_types"] = T.join_multi(item["funding_types"], T.codes(T.FUNDING_TYPES))
    for k, v in list(item.items()):
        if isinstance(v, list):
            item[k] = "," + ",".join(str(i) for i in v) + "," if v else ""
    O.save(item)
    for r in ROWS:   # the live database holds the seed text exactly as written, so put the exported text back byte for byte
        if r["slug"] == slug:
            execute(f"UPDATE opportunities SET {r['field']} = ? WHERE slug = ?", (r["old"], slug))


def test_applies_once_and_never_over_an_admin_edit(app):
    slugs = sorted({r["slug"] for r in ROWS})
    with app.app_context():
        for s in slugs[:2]:
            _save_with_old_values(app, s)
        edited = slugs[1]
        execute("UPDATE opportunities SET summary = ? WHERE slug = ?", ("Edited by an admin.", edited))
        n = apply_listing_corrections()
        assert n > 0
        for r in ROWS:
            if r["slug"] == slugs[0]:
                assert query(f"SELECT {r['field']} AS v FROM opportunities WHERE slug = ?", (r["slug"],), one=True)["v"] == r["new"], r["field"]
        assert query("SELECT summary AS v FROM opportunities WHERE slug = ?", (edited,), one=True)["v"] == "Edited by an admin."
        assert apply_listing_corrections() == 0
