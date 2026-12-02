"""AI write-ups for imported listings: the checks on the answer, saving, limits, the weekly post and the API request."""
from datetime import timedelta

import pytest

from app import aiwrite as W
from app import autoimport as AI
from app.db import execute, query
from app.utils import iso_utc, utcnow
from tests.test_app import app, client  # noqa: F401

LATER = (utcnow().date() + timedelta(days=90))
PAGE = (f"The Example Foundation Master's Award supports students from developing countries. Applications close on "
        f"{LATER.strftime('%d %B %Y')}. The award covers tuition and a monthly living allowance of 1,200 euros for 24 months. "
        "Applicants need a bachelor's degree and two reference letters. Apply through the online portal. " * 3)
GOOD = {
    "is_opportunity": True,
    "summary": "A foundation award for master's students from developing countries, covering tuition and a monthly allowance.",
    "overview": "The Example Foundation offers an award for master's study.\n\nIt supports students from developing countries and covers tuition and living costs.",
    "eligibility": "- A bachelor's degree\n- Two reference letters",
    "funding_coverage": "Tuition and a living allowance of 1,200 euros a month for 24 months.",
    "required_documents": "- Two reference letters",
    "application_procedure": "Apply through the online portal.",
    "important_dates": f"Applications close on {LATER.strftime('%d %B %Y')}.",
    "deadline_date": LATER.isoformat(),
    "deadline_quote": f"Applications close on {LATER.strftime('%d %B %Y')}",
    "education_levels": ["masters"], "funding_types": ["fully_funded"],
}


def make_import(title="Example Foundation Master's Award", url="https://foundation.example.org/award", status="published", created=None):
    data = {"kind": "scholarship", "title": title, "organization": "Example Foundation", "is_worldwide": 1, "summary": "Short excerpt of the feed.",
            "overview": "Short excerpt.", "official_source_url": url, "status": status, "source_type": "import", "verification_status": "awaiting"}
    from app import opportunities as O
    oid = O.save(data)
    if created:
        execute("UPDATE opportunities SET created_at = ? WHERE id = ?", (created, oid))
    return oid


def row(oid):
    return query("SELECT * FROM opportunities WHERE id = ?", (oid,), one=True)


def test_good_answer_passes_and_bad_numbers_are_dropped():
    src = W._norm(PAGE)
    ok = W.validate(dict(GOOD), PAGE)
    assert ok["deadline_date"] == LATER.isoformat() and ok["education_levels"] == ["masters"]
    bad = dict(GOOD, funding_coverage="Tuition and 5,000 euros a month for 36 months.")
    out = W.validate(bad, PAGE)
    assert out["funding_coverage"] == "" and out["summary"]            # the invented amount is dropped, the rest stays
    assert W.numbers_grounded("a monthly 1,200 euros", src) and not W.numbers_grounded("a monthly 9,999 euros", src)


def test_answer_is_refused_when_not_about_the_opportunity_or_too_thin():
    assert W.validate(dict(GOOD, is_opportunity=False), PAGE) is None
    assert W.validate(dict(GOOD, overview="Too short."), PAGE) is None
    assert W.validate("not a dict", PAGE) is None


def test_deadline_needs_a_quote_from_the_page_that_matches():
    assert W.validate(dict(GOOD, deadline_quote="Applications close on 1 January 2030"), PAGE)["deadline_date"] is None
    assert W.validate(dict(GOOD, deadline_date=(LATER + timedelta(days=1)).isoformat()), PAGE)["deadline_date"] is None
    assert W.validate(dict(GOOD, deadline_quote=""), PAGE)["deadline_date"] is None


def test_links_in_the_answer_are_removed():
    out = W.validate(dict(GOOD, application_procedure="Apply at https://evil.example/login now."), PAGE)
    assert "http" not in out["application_procedure"]


def test_write_listing_saves_fields_and_keeps_the_not_checked_notice(app, monkeypatch):
    monkeypatch.setattr(W, "page_text", lambda url: PAGE)
    monkeypatch.setattr(W, "ask_claude", lambda listing, text: dict(GOOD))
    with app.app_context():
        oid = make_import()
        assert W.write_listing(row(oid)) == "ok"
        r = row(oid)
        assert r["eligibility"].startswith("- A bachelor") and r["education_levels"] == ",masters," and r["funding_types"] == ",fully_funded,"
        assert r["deadline_date"] == LATER.isoformat() and r["deadline_utc"] and r["ai_written_at"]
        assert r["verification_status"] == "awaiting" and "written by AI" in r["verification_notes"]


def test_failures_are_counted_and_stop_after_three_tries(app, monkeypatch):
    monkeypatch.setattr(W, "page_text", lambda url: (_ for _ in ()).throw(ValueError("blocked")))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    with app.app_context():
        oid = make_import()
        for _ in range(4):
            W.enrich_imports()
        assert row(oid)["ai_attempts"] == 3 and row(oid)["ai_written_at"] is None


def test_enrich_needs_a_key_the_switch_and_respects_the_daily_limit(app, monkeypatch):
    monkeypatch.setattr(W, "page_text", lambda url: PAGE)
    monkeypatch.setattr(W, "ask_claude", lambda listing, text: dict(GOOD))
    with app.app_context():
        ids = [make_import(f"Example Award number {i}", f"https://foundation.example.org/a{i}") for i in range(4)]
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        assert "ANTHROPIC_API_KEY" in W.enrich_imports()[0]
        monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
        AI.put_setting("ai_write_per_run", "2")
        W.enrich_imports()
        assert sum(1 for i in ids if row(i)["ai_written_at"]) == 2
        AI.put_setting("ai_write_enabled", "no")
        assert W.enrich_imports() == []
        assert sum(1 for i in ids if row(i)["ai_written_at"]) == 2


def test_manual_listings_are_never_rewritten(app, monkeypatch):
    monkeypatch.setattr(W, "page_text", lambda url: PAGE)
    monkeypatch.setattr(W, "ask_claude", lambda listing, text: dict(GOOD))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    with app.app_context():
        before = query("SELECT id, overview FROM opportunities WHERE source_type != 'import'")
        W.enrich_imports()
        assert [dict(r) for r in before] == [dict(r) for r in query("SELECT id, overview FROM opportunities WHERE source_type != 'import'")]


def test_weekly_summary_post(app, client):
    with app.app_context():
        execute("UPDATE opportunities SET created_at = ?", (iso_utc(utcnow() - timedelta(days=60)),))  # the seeded listings are old
        assert W.weekly_digest() is None                       # fewer than three new listings: nothing to say
        for i in range(3):
            make_import(f"Fresh award number {i}", f"https://foundation.example.org/f{i}", created=iso_utc())
        slug = W.weekly_digest()
        assert slug and W.weekly_digest() is None              # once a week
    html = client.get(f"/guides/{slug}").get_data(as_text=True)
    assert "Fresh award number 1" in html and "Not checked yet" in html and 'href="/scholarships/fresh-award-number-1"' in html
    with app.app_context():
        assert W.prune_digests() == 0
        execute("UPDATE guides SET published_at = ? WHERE slug = ?", (iso_utc(utcnow() - timedelta(days=40)), slug))
        assert W.prune_digests() == 1


def test_run_all_writes_and_reports(app, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setattr(W, "page_text", lambda url: PAGE)
    monkeypatch.setattr(W, "ask_claude", lambda listing, text: dict(GOOD))
    monkeypatch.setattr(AI, "fetch", lambda url: b"""<rss><channel><title>Foundation</title><item><title>Master's Award for developing countries</title>
        <link>https://foundation.example.org/award1</link><description>Applications are open now for master's students everywhere.</description></item></channel></rss>""")
    with app.app_context():
        AI.put_setting("import_feeds", "scholarship | https://foundation.example.org/feed")
        text = AI.run_all()
        assert "Added 1" in text and "AI write-ups: 1 of 1 written" in text
        assert query("SELECT eligibility FROM opportunities WHERE source_type = 'import'", one=True)["eligibility"]


class _Resp:
    def __init__(self, text, stop="end_turn"):
        self.stop_reason = stop
        self.content = [type("B", (), {"type": "text", "text": text})()]


def test_request_shape_and_fallback_when_the_beta_parameters_are_rejected(monkeypatch):
    import anthropic
    import httpx2 as httpx
    calls = []

    class Messages:
        def create(self, **kw):
            calls.append(("plain", kw)); return _Resp('{"is_opportunity": false}')

    class BetaMessages:
        def create(self, **kw):
            calls.append(("beta", kw))
            raise anthropic.BadRequestError("nope", response=httpx.Response(400, request=httpx.Request("POST", "https://x")), body=None)

    class Fake:
        def __init__(self, **kw): self.messages = Messages(); self.beta = type("B", (), {"messages": BetaMessages()})()

    monkeypatch.setattr(anthropic, "Anthropic", Fake)
    monkeypatch.delenv("AI_WRITER_MODEL", raising=False)
    out = W.ask_claude({"title": "T", "organization": "O", "kind": "scholarship", "job_category": ""}, "PAGE TEXT")
    assert out == {"is_opportunity": False} and [c[0] for c in calls] == ["beta", "plain"]
    kw = calls[1][1]
    assert kw["model"] == "claude-opus-5-5" and kw["output_config"]["format"]["type"] == "json_schema"
    assert "<official_page_text>\nPAGE TEXT\n</official_page_text>" in kw["messages"][0]["content"]
    assert calls[0][1]["fallbacks"] == "default" and "temperature" not in kw and "tool_choice" not in kw
    monkeypatch.setenv("AI_WRITER_MODEL", "claude-haiku-5-5")
    assert W.model_name() == "claude-haiku-5-5"


def test_a_refused_or_cut_off_answer_is_an_error(monkeypatch):
    import anthropic

    class Fake:
        def __init__(self, **kw):
            self.beta = type("B", (), {"messages": type("M", (), {"create": staticmethod(lambda **k: _Resp("{}", "refusal"))})()})()
    monkeypatch.setattr(anthropic, "Anthropic", Fake)
    with pytest.raises(ValueError):
        W.ask_claude({"title": "T", "organization": "O", "kind": "job", "job_category": ""}, "x")
