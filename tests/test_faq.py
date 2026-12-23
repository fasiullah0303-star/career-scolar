"""Priority 4: FAQs answer from each listing's own facts, say the same in the page and its JSON-LD, and are never one-word."""
import html as htmllib
import json
from pathlib import Path
import re

import pytest

from app import bootstrap
from app import opportunities as O
from app.db import execute, query
from app.utils import iso_utc
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

CORR = json.loads((bootstrap.SEED_DIR / "listing_corrections_p2.json").read_text(encoding="utf-8"))


def listings(app, where="status = 'published'"):
    with app.app_context():
        return [O.enrich(r) for r in query(f"SELECT * FROM opportunities WHERE {where} ORDER BY id")]


def words(text):
    return len(re.findall(r"\w+", text))


def test_no_listing_answers_a_question_in_three_words_or_fewer(app):
    short = [(e["slug"], q, a) for e in listings(app) for q, a in e["faq_all"] if words(a) <= 3]
    assert short == []


def test_every_question_has_an_answer_and_none_is_repeated_on_one_page(app):
    for e in listings(app):
        qs = [q.strip().lower() for q, _ in e["faq_all"]]
        assert len(qs) == len(set(qs)), e["slug"]
        assert all(q.strip() and a.strip() for q, a in e["faq_all"]), e["slug"]


def test_a_bare_date_deadline_answer_becomes_a_sentence_from_the_same_stored_date(app):
    with app.app_context():
        row = query("SELECT * FROM opportunities WHERE status = 'published' AND deadline_date IS NOT NULL AND deadline_utc > ? ORDER BY id LIMIT 1",
                    (iso_utc(),), one=True)
        long_form = O.parse_date(row["deadline_date"]).strftime("%-d %B %Y")
        execute("UPDATE opportunities SET faq = ? WHERE id = ?", (f"Q: What is the deadline?\nA: {long_form}.", row["id"]))
        e = O.enrich(query("SELECT * FROM opportunities WHERE id = ?", (row["id"],), one=True))
    answer = dict(e["faq_all"])["What is the deadline?"]
    assert answer.startswith(f"The deadline is {e['deadline_human']}") and "confirm it on the official page" in answer


def test_a_bare_date_that_is_not_the_stored_deadline_is_left_alone(app):
    with app.app_context():
        row = query("SELECT * FROM opportunities WHERE status = 'published' AND deadline_date IS NOT NULL AND deadline_utc > ? ORDER BY id LIMIT 1",
                    (iso_utc(),), one=True)
        execute("UPDATE opportunities SET faq = 'Q: What is the deadline?\nA: 1 January 2099.' WHERE id = ?", (row["id"],))
        e = O.enrich(query("SELECT * FROM opportunities WHERE id = ?", (row["id"],), one=True))
    assert dict(e["faq_all"])["What is the deadline?"] == "1 January 2099."      # a conflicting hand-written date is never overwritten


def test_how_to_apply_is_the_listings_own_first_steps_not_a_generic_pointer(app):
    seen = set()
    for e in listings(app):
        for topic, q, a in O.derived_faqs(e):
            if topic != "apply":
                continue
            steps = O._procedure_steps(e["application_procedure"])
            assert steps and plain_start(steps[0]) in a, e["slug"]            # built from the stored steps
            assert "lists the steps we hold" not in a                          # the old generic sentence is gone
            assert not (e["kind"] == "job" and "students" in q), e["slug"]     # a professorship is not applied for by "students"
            seen.add(a)
    assert len(seen) > 300                                                     # answers differ from page to page


def plain_start(step):
    return O.plain_text(step, 300).rstrip(".…")[:40]


def test_a_listing_with_no_stored_steps_gets_no_generic_apply_question(app):
    with app.app_context():
        row = query("SELECT * FROM opportunities WHERE status = 'published' AND application_url != '' AND deadline_utc > ? ORDER BY id LIMIT 1", (iso_utc(),), one=True)
        execute("UPDATE opportunities SET application_procedure = '', faq = '' WHERE id = ?", (row["id"],))
        e = O.enrich(query("SELECT * FROM opportunities WHERE id = ?", (row["id"],), one=True))
    assert not any("apply" in q.lower() for q, _ in e["faq_all"])


def test_pay_is_asked_only_when_the_source_states_it(app):
    for e in listings(app, "status = 'published' AND kind = 'job'"):
        for topic, q, a in O.derived_faqs(e):
            if topic == "pay":
                assert e["salary_verified"] and e["salary_text"] and a.startswith("As stated by the source: "), e["slug"]


def test_faq_json_ld_is_exactly_the_visible_faq(app):
    client = app.test_client()
    rows = listings(app)
    for e in rows[::6]:
        html = client.get(e["path"]).get_data(as_text=True)
        graph = []
        for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
            data = json.loads(raw)
            graph += data.get("@graph", [data])
        faq = next((n for n in graph if n.get("@type") == "FAQPage"), None)
        ld = [(x["name"], x["acceptedAnswer"]["text"]) for x in faq["mainEntity"]] if faq else []
        assert ld == e["faq_all"], e["slug"]
        visible = re.search(r'<div class="faq">(.*?)</div></section>', html, re.S)
        flat = re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", visible.group(1) if visible else "")))
        for q, a in e["faq_all"]:                                                  # every question and its whole answer is in the page text
            assert re.sub(r"\s+", " ", q) in flat and re.sub(r"\s+", " ", a) in flat, (e["slug"], q)


# ---------------------------------------------------------------- the reviewed data corrections (seed/listing_corrections_p2.json)

def test_corrections_only_touch_faq_and_never_a_listing_that_is_missing(app):
    slugs = {r["slug"] for r in listings(app, "1 = 1")}
    assert {r["field"] for r in CORR} == {"faq"}
    assert {r["slug"] for r in CORR} <= slugs and len(CORR) == len({r["slug"] for r in CORR})


def test_corrections_keep_every_existing_question_and_only_add_or_extend_answers():
    for r in CORR:
        old, new = O.parse_faq(r["old"]), O.parse_faq(r["new"])
        assert [q for q, _ in old] == [q for q, _ in new][:len(old)], r["slug"]        # same questions, same order; extras only at the end
        for (q, a_old), (_q, a_new) in zip(old, new):
            assert a_new == a_old or a_new.rstrip(".").lower().startswith(a_old.rstrip(".").lower()) or words(a_old) <= 3, (r["slug"], q)


def test_corrections_apply_to_a_database_seeded_before_them_and_never_overwrite_an_edit(app):
    with app.app_context():
        # put the database back to the text it had before this round
        for r in CORR:
            execute("UPDATE opportunities SET faq = ? WHERE slug = ?", (r["old"], r["slug"]))
        edited = CORR[0]["slug"]
        execute("UPDATE opportunities SET faq = ? WHERE slug = ?", (CORR[0]["old"] + "\nQ: Added by the owner?\nA: Yes, in the admin panel.", edited))
        changed = bootstrap.apply_listing_corrections()
        assert changed >= len(CORR) - 1
        assert query("SELECT faq FROM opportunities WHERE slug = ?", (edited,), one=True)["faq"].endswith("in the admin panel.")   # kept
        final = {}   # a later round may rewrite the same FAQ again (seed/listing_corrections_u*.json): the last value wins
        for path in sorted((Path(__file__).resolve().parent.parent / "seed").glob("listing_corrections*.json")):
            for row in json.loads(path.read_text(encoding="utf-8")):
                if row["field"] == "faq":
                    final[row["slug"]] = row["new"]
        for r in CORR[1:]:
            assert query("SELECT faq FROM opportunities WHERE slug = ?", (r["slug"],), one=True)["faq"] == final[r["slug"]]
        assert bootstrap.apply_listing_corrections() == 0                                                                       # idempotent


def test_the_three_uq_awards_and_four_lund_vacancies_stay_separate_and_each_says_how_it_differs(app):
    uq = [e for e in listings(app) if e["slug"].startswith("university-of-queensland-") and "scholarship-2027" in e["slug"]]
    lund = [e for e in listings(app) if e["slug"].startswith("lund-university-phd-sociology-of-law")]
    assert len(uq) == 3 and len(lund) == 4
    assert len({e["official_source_url"] for e in uq}) == 3 and len({e["official_source_url"] for e in lund}) == 4
    for e in uq:
        a = dict(e["faq_all"])["How does this award differ from UQ's other automatic fee reductions for international students?"]
        assert e["funding_coverage"].split("%")[0] + "%" in a and "must not hold another UQ scholarship" in a
    answers = {dict(e["faq_all"])["What is this doctoral project about?"] for e in lund}
    assert len(answers) == 4                                                       # each page says what its own project is
    for e in lund:
        assert "Are there other MINARET doctoral positions at Lund?" in dict(e["faq_all"])
