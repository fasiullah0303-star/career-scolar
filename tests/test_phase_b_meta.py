"""Phase B: every listing has its own SEO title and description, written by hand, never cut, never invented."""
import html as htmllib
import json
import logging
import re

from app import bootstrap as B
from app.db import execute, query
from app.public import TITLE_MAX, fit_title
from app.utils import plain_text
from tests import google_guard as GG
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

SEED = json.loads((B.SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))
BASE = json.loads(GG.BASELINE.read_text(encoding="utf-8"))
DESC_MAX = 155


def head(html, pattern):
    m = re.search(pattern, html, re.S)
    assert m, pattern
    return htmllib.unescape(m.group(1)).strip()


# ---------------------------------------------------------------- the wording itself

def test_every_seed_listing_has_a_title_and_a_description_that_fit():
    for x in SEED:
        t, d = x["meta_title"], x["meta_description"]
        assert 20 <= len(t) <= TITLE_MAX, (x["slug"], len(t), t)
        assert 60 <= len(d) <= DESC_MAX, (x["slug"], len(d), d)
        assert "…" not in t and "…" not in d and not t.endswith("..."), x["slug"]


def test_titles_and_descriptions_are_unique():
    titles = [x["meta_title"] for x in SEED]
    descs = [x["meta_description"] for x in SEED]
    assert len(set(titles)) == len(titles)
    assert len(set(descs)) == len(descs)


def test_every_description_names_the_programme_or_its_subject():
    # a description is not a template filler: it shares real words with the listing it describes
    for x in SEED:
        words = {w for w in re.findall(r"[A-Za-z]{4,}", (x["title"] + " " + x["organization"]).lower())}
        d = x["meta_description"].lower()
        assert any(w in d for w in words), (x["slug"], x["meta_description"])


def test_deadline_in_the_description_is_the_listing_deadline():
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    checked = 0
    for x in SEED:
        if x.get("deadline_date") and re.search(r"Apply by|Closes|Deadline", x["meta_description"]):
            _y, mo, d = x["deadline_date"].split("-")
            assert f"{int(d)} {months[int(mo) - 1]}" in x["meta_description"], (x["slug"], x["deadline_date"], x["meta_description"])
            checked += 1
    assert checked >= 140


def test_recurring_notes_are_plain_and_factual():
    flagged = [x for x in SEED if x.get("recurring")]
    assert len(flagged) >= 25
    for x in flagged:
        note = x["next_cycle_note"]
        assert 20 <= len(note) <= 160 and "guarantee" not in note.lower(), x["slug"]


# ---------------------------------------------------------------- what the pages show

def test_listing_pages_use_the_written_title_and_description_verbatim(client):
    for x in SEED[::9]:
        path = ("/jobs/" if x["kind"] == "job" else "/scholarships/") + x["slug"]
        r = client.get(path)
        if r.status_code != 200:
            continue
        page = r.get_data(as_text=True)
        assert head(page, r"<title>(.*?)</title>") == x["meta_title"], x["slug"]
        assert head(page, r'<meta name="description" content="([^"]*)"') == x["meta_description"], x["slug"]
        assert head(page, r'<meta property="og:title" content="([^"]*)"') == x["meta_title"], x["slug"]


def test_no_listing_page_title_or_description_is_cut(client):
    cut = []
    for x in SEED:
        path = ("/jobs/" if x["kind"] == "job" else "/scholarships/") + x["slug"]
        r = client.get(path)
        if r.status_code != 200:  # a listing already past its deadline is never loaded
            continue
        page = r.get_data(as_text=True)
        t = head(page, r"<title>(.*?)</title>")
        d = head(page, r'<meta name="description" content="([^"]*)"')
        if t.endswith("…") or d.endswith("…") or len(t) > TITLE_MAX or len(d) > 158:
            cut.append((x["slug"], t, d))
    assert not cut, cut[:3]


# ---------------------------------------------------------------- databases seeded before Phase B

def blank_out(app):
    with app.app_context():
        execute("UPDATE opportunities SET meta_title = '', meta_description = '', recurring = 0, next_cycle_note = ''")
        execute("DELETE FROM settings WHERE key = 'seed_seo_pack'")


def test_apply_seo_wording_fills_blank_fields_only(app):
    blank_out(app)
    with app.app_context():
        execute("UPDATE opportunities SET meta_title = 'My own title', meta_description = 'My own description.' WHERE slug = ?",
                (SEED[0]["slug"],))
        before = query("SELECT slug, updated_at, title, summary, deadline_utc FROM opportunities ORDER BY id")
        n = B.apply_seo_wording()
        after = query("SELECT slug, updated_at, title, summary, deadline_utc FROM opportunities ORDER BY id")
        loaded = query("SELECT COUNT(*) AS n FROM opportunities", one=True)["n"]
        assert n == len([x for x in SEED if query("SELECT 1 FROM opportunities WHERE slug = ?", (x["slug"],), one=True)]) and loaded >= 170
        assert [tuple(r) for r in before] == [tuple(r) for r in after]  # nothing but the SEO fields changes
        owner = query("SELECT meta_title, meta_description FROM opportunities WHERE slug = ?", (SEED[0]["slug"],), one=True)
        assert (owner["meta_title"], owner["meta_description"]) == ("My own title", "My own description.")
        second = query("SELECT meta_title, meta_description FROM opportunities WHERE slug = ?", (SEED[1]["slug"],), one=True)
        assert second["meta_title"] == SEED[1]["meta_title"] and second["meta_description"] == SEED[1]["meta_description"]
        assert B.apply_seo_wording() == 0  # a second run has nothing left to do


def test_recurring_flag_is_applied_once_and_never_overrides_the_owner(app):
    blank_out(app)
    slug = next(x["slug"] for x in SEED if x.get("recurring"))
    other = [x["slug"] for x in SEED if x.get("recurring") and x["slug"] != slug][0]
    with app.app_context():
        execute("UPDATE opportunities SET next_cycle_note = 'Owner wrote this.' WHERE slug = ?", (other,))
        B.apply_seo_wording()
        row = query("SELECT recurring, next_cycle_note FROM opportunities WHERE slug = ?", (slug,), one=True)
        assert row["recurring"] == 1 and row["next_cycle_note"].startswith("This scholarship is offered")
        mine = query("SELECT recurring, next_cycle_note FROM opportunities WHERE slug = ?", (other,), one=True)
        assert mine["recurring"] == 0 and mine["next_cycle_note"] == "Owner wrote this."


def test_apply_seo_pack_runs_once_per_pack_value(app):
    blank_out(app)
    log = logging.getLogger("t")
    with app.app_context():
        B.apply_seo_pack(log)
        assert query("SELECT value FROM settings WHERE key = 'seed_seo_pack'", one=True)["value"] == B.SEO_PACK
        assert query("SELECT COUNT(*) AS n FROM opportunities WHERE meta_title = ''", one=True)["n"] == 0
        execute("UPDATE opportunities SET meta_title = '' WHERE slug = ?", (SEED[2]["slug"],))  # the owner clears a title on purpose
        B.apply_seo_pack(log)
        assert query("SELECT meta_title FROM opportunities WHERE slug = ?", (SEED[2]["slug"],), one=True)["meta_title"] == ""


def test_start_up_applies_the_pack_to_an_old_database(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "old.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    from app import create_app
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    blank_out(app)
    with app.app_context():
        B.apply_seo_pack(logging.getLogger("t"))
        n = query("SELECT COUNT(*) AS n FROM opportunities WHERE meta_title <> '' AND meta_description <> ''", one=True)["n"]
        assert n >= len(SEED) - 5  # listings that were already past their deadline were never loaded


# ---------------------------------------------------------------- generated titles and descriptions of other pages

def test_fit_title_prefers_a_natural_break_over_a_cut_word():
    t = fit_title("Scholarships for students from developing countries: a complete guide to every funding option | X")
    assert t == "Scholarships for students from developing countries"
    t = fit_title("A very long scholarship name that goes on and on and on and on and on and on for ever | Org")
    assert t.endswith("…") and len(t) <= TITLE_MAX  # no natural break: the old behaviour is kept


def test_plain_text_ends_on_a_sentence_when_it_can():
    text = ("Apply early and keep every document ready. The committee reads each file twice and decides in March. "
            "Late files are never read by anyone at all.")
    out = plain_text(text, 110)
    assert out.endswith("March.") and "…" not in out
    assert plain_text("word " * 80, 60).endswith("…")              # no sentence end: cut at a word and mark it
    assert plain_text("See e.g. the long list of programmes that are open to students from many countries around the world", 40).endswith("…")
    assert plain_text("Short text.", 160) == "Short text."


# ---------------------------------------------------------------- Google integrations are untouched

def test_google_tags_are_identical_on_listing_pages_after_the_new_wording(client):
    want = BASE["default"]["/scholarships/gates-cambridge-scholarship-2027-28"][1]
    for slug in ("gates-cambridge-scholarship-2027-28", SEED[40]["slug"], SEED[120]["slug"]):
        for prefix in ("/scholarships/", "/jobs/"):
            r = client.get(prefix + slug)
            if r.status_code == 200:
                want_fp = dict(want)
                fp = GG.fingerprint(r.get_data(as_text=True), r.headers.get("Content-Security-Policy", ""))
                # a listing may link to a Google Form as its application page; that is content, not an integration
                fp.pop("google_hosts"), want_fp.pop("google_hosts", None)
                assert fp == want_fp, (prefix, slug)
                assert not re.findall(r'<script[^>]+src="https?://(?!www\.googletagmanager\.com)[^"]*google', r.get_data(as_text=True))
    assert query_ids(client.get("/scholarships/gates-cambridge-scholarship-2027-28").get_data(as_text=True)) == {"GTM-PD6ZQF8P": 2, "ca-pub-6620264685340583": 1}


def query_ids(page):
    ids = GG.IDS.findall(page)
    return {i: ids.count(i) for i in sorted(set(ids))}
