"""The About page, the FAQ and the Matcher landing page describe the site honestly and completely.

These checks keep the text to facts the site can show: a link that opens, a tool that exists, a label that is
printed on listings. They also stop the page from drifting into claims nobody can verify.
"""
import re

import pytest

from app import create_app
from app.db import connect


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    result = app.test_cli_runner().invoke(args=["seed"])
    assert "added" in result.output
    return app


@pytest.fixture()
def client(app):
    return app.test_client()


def _text(client, path):
    html = client.get(path).get_data(as_text=True)
    start = html.find("prose legal") if "prose legal" in html else html.find("<main")
    end = html.find("</main>")
    body = html[start:end]
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
    return html, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))


def test_about_covers_what_the_site_is_and_has(client):
    html, text = _text(client, "/about")
    assert client.get("/about").status_code == 200
    for heading in ("Who runs it", "What you can find here", "How a listing is made", "How the tools help",
                    "If you are looking for a scholarship", "If you are looking for a job or an internship",
                    "What is different about this site", "What this site doesn't do", "Contact", "Advertising"):
        assert heading in text, heading
    for tool in ("Scholarship Matcher", "Scholar Manager", "CV Builder", "Scholar AI", "deadlines calendar", "comparison tables"):
        assert tool in text, tool
    for label in ("Checked on the official website", "Some details not published yet", "Not checked yet"):
        assert label in text, label
    assert len(text.split()) >= 900


def test_about_links_all_open(client):
    html, _ = _text(client, "/about")
    body = html[html.find("prose legal"):html.find("</main>")]
    links = sorted(set(re.findall(r'<a [^>]*href="(/[^"#]*)"', body)))
    assert len(links) >= 12
    for link in links:
        assert client.get(link).status_code == 200, link


def test_about_makes_only_claims_the_site_can_show(client):
    _, text = _text(client, "/about")
    low = text.lower()
    # No invented superiority, guarantees or hidden-method claims.
    for phrase in ("best site", "number one", "no. 1", "#1 ", "guaranteed", "100% accurate", "100% human", "no ai", "not written by ai",
                   "written by humans", "trusted by", "millions", "thousands of students", "award-winning", "as seen on"):
        assert phrase not in low, phrase
    # It says honestly that AI tools are used, and it does not name an invented person or credential.
    assert "AI tools" in text
    assert not re.search(r"\b(ph\.?d\.? from|graduate of|years of experience|certified)\b", low)
    # Tools it describes must keep their stated limits.
    assert "does not count it in your favour" in text
    assert "not a prediction that you will win" in text
    assert "Grades needed" in text


def test_about_does_not_promise_things_the_site_does_not_do(client):
    _, text = _text(client, "/about")
    assert "doesn't submit applications for you" in text
    assert "never asks for money" in text
    assert "no pop-up, redirect or push-notification adverts" in text.lower()


def test_no_pop_up_advert_claim_matches_the_pages(client):
    for path in ("/", "/about", "/scholarships", "/jobs"):
        html = client.get(path).get_data(as_text=True).lower()
        for host in ("monetag", "propeller", "popads", "onclick-ad", "adcash"):
            assert host not in html, (path, host)


def test_about_uses_the_owner_name_from_settings_and_no_other_person(client, app):
    html = client.get("/about").get_data(as_text=True)
    assert "My name is Fasiullah Ayaz" in html
    conn = connect(app.config["DATABASE"])
    conn.execute("UPDATE settings SET value = '' WHERE key = 'owner_name'")
    conn.commit()
    conn.close()
    again = client.get("/about").get_data(as_text=True)
    assert "My name is the editor" in again  # falls back to a plain role, never a made-up name
    assert "Fasiullah Ayaz" not in again.split('<div class="prose legal">')[1].split("</main>")[0]


def test_about_has_a_visible_date_that_feeds_the_sitemap(client):
    assert "Last updated: 26 December 2026" in client.get("/about").get_data(as_text=True)
    assert re.search(r"/about</loc><lastmod>2026-12-26</lastmod>", client.get("/sitemap.xml").get_data(as_text=True))


def test_faq_explains_who_it_is_for_jobs_help_difference_and_ai(client):
    _, text = _text(client, "/faq")
    for q in ("Who is Scholar Career for?", "How does the site help me find a job or an internship?",
              "What is different about Scholar Career?", "Are the listings and guides written by AI?"):
        assert q in text, q
    assert "AI tools help with research and first drafts" in text
    assert "I can only describe this site, not others" in text


def test_editorial_page_says_ai_tools_are_used_and_facts_come_from_official_pages(client):
    html, text = _text(client, "/editorial")
    assert "AI tools help with research and first drafts of listings and guides" in text
    assert "Last updated: 26 December 2026" in html


def test_matcher_landing_says_who_it_helps_and_what_it_cannot_do(client):
    _, text = _text(client, "/scholarship-matcher")
    assert "Who it helps, and what it can't do" in text
    assert "It can't tell you whether you will win" in text and "doesn't apply for you" in text
    assert "shown as unknown" in text
