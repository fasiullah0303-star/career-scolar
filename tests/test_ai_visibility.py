"""AI search visibility: crawler rules in robots.txt, llms.txt, AI-bot log lines."""
import logging
import re
from urllib import robotparser

from app import create_app, seo
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

SEARCH_BOTS = [n for n, _ in seo.AI_SEARCH_CRAWLERS]
TRAINING_BOTS = [n for n, _ in seo.AI_TRAINING_CRAWLERS]
PRIVATE = ["/admin", "/admin/login", "/api/suggest", "/saved", "/unsubscribe/abc", "/calendar/5.ics"]
PUBLIC = ["/", "/scholarships", "/jobs", "/research-internships", "/guides", "/cv-builder", "/about", "/contact"]


def parse(text):
    rp = robotparser.RobotFileParser()
    rp.parse(text.splitlines())
    return rp


def make_app(monkeypatch, tmp_path, **env):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    application = create_app({"TESTING": True})
    application.test_cli_runner().invoke(args=["seed"])
    return application


# ---------------------------------------------------------------- robots.txt

def test_every_ai_search_bot_may_read_public_pages_and_none_may_read_private_ones(client):
    rp = parse(client.get("/robots.txt").get_data(as_text=True))
    for bot in SEARCH_BOTS + ["*", "Googlebot"]:
        for path in PUBLIC:
            assert rp.can_fetch(bot, path), (bot, path)
        for path in PRIVATE:
            assert not rp.can_fetch(bot, path), (bot, path)


def test_every_group_repeats_the_private_paths(client):
    """A bot with its own group ignores the '*' group, so each group must close the private areas itself."""
    text = client.get("/robots.txt").get_data(as_text=True)
    groups = [g for g in re.split(r"\n\s*\n", text) if "User-agent:" in g]
    assert len(groups) == 3
    for g in groups:
        for path, _why in seo.PRIVATE_PATHS:
            assert f"Disallow: {path}" in g.splitlines(), (g.splitlines()[0], path)


def test_training_crawlers_are_allowed_by_default_as_before(client):
    rp = parse(client.get("/robots.txt").get_data(as_text=True))
    for bot in TRAINING_BOTS:
        assert rp.can_fetch(bot, "/scholarships") and not rp.can_fetch(bot, "/admin/login"), bot


def test_owner_can_block_training_crawlers_without_touching_search(monkeypatch, tmp_path):
    application = make_app(monkeypatch, tmp_path, AI_TRAINING_CRAWLERS="block")
    text = application.test_client().get("/robots.txt").get_data(as_text=True)
    rp = parse(text)
    for bot in TRAINING_BOTS:
        assert not rp.can_fetch(bot, "/") and not rp.can_fetch(bot, "/scholarships"), bot
    for bot in SEARCH_BOTS + ["*"]:
        assert rp.can_fetch(bot, "/scholarships"), bot
    assert text.rstrip().endswith("Sitemap: https://example.org/sitemap.xml")


def test_unknown_value_for_the_switch_keeps_the_default(monkeypatch, tmp_path):
    application = make_app(monkeypatch, tmp_path, AI_TRAINING_CRAWLERS="maybe")
    assert application.config["AI_TRAINING_CRAWLERS"] == "allow"


def test_robots_keeps_the_sitemap_as_its_last_line_and_the_old_rules(client):
    text = client.get("/robots.txt").get_data(as_text=True)
    assert text.rstrip().endswith("Sitemap: https://example.org/sitemap.xml")
    for line in ("User-agent: *", "Disallow: /admin", "Disallow: /api/", "Disallow: /saved", "Disallow: /unsubscribe/",
                 "Disallow: /calendar/", "Allow: /"):
        assert line in text.splitlines(), line


# ---------------------------------------------------------------- llms.txt

def test_llms_txt_follows_the_format_and_only_names_pages_that_exist(client):
    r = client.get("/llms.txt")
    assert r.status_code == 200 and r.mimetype == "text/plain"
    lines = r.get_data(as_text=True).splitlines()
    assert lines[0] == "# Scholar Career" and lines[2].startswith("> ")
    text = "\n".join(lines)
    for h in ("## Scholarships", "## University jobs", "## Research internships", "## Guides", "## Tools",
              "## Content verification policy", "## About and policies"):
        assert h in lines, h
    links = re.findall(r"\]\((https://example\.org[^)]*)\)", text)
    assert len(links) > 20
    sitemap = set(re.findall(r"<loc>([^<]+)</loc>", client.get("/sitemap.xml").get_data(as_text=True)))
    for url in links:
        assert client.get(url.replace("https://example.org", "")).status_code == 200, url
        if url.rstrip("/").split("/")[-1] not in ("scholarships", "jobs", "research-internships", "guides", "countries", "deadlines"):
            assert url in sitemap, url  # nothing in llms.txt that the sitemap does not list (hubs excepted)
    for must in ("/cv-builder", "/about", "/contact", "/editorial"):
        assert f"https://example.org{must})" in text, must


def test_llms_txt_makes_no_promise_about_ai_systems(client):
    text = client.get("/llms.txt").get_data(as_text=True).lower()
    for phrase in ("guarantee indexing", "guaranteed to be cited", "will be recommended", "boost your ranking"):
        assert phrase not in text


# ---------------------------------------------------------------- AI bot log

def test_ai_crawler_visits_are_logged_without_personal_data(client, caplog):
    with caplog.at_level(logging.INFO):
        client.get("/scholarships", headers={"User-Agent": "Mozilla/5.0 (compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot)"})
        client.get("/jobs?country=PK", headers={"User-Agent": "Mozilla/5.0; PerplexityBot/1.0"})
        client.get("/", headers={"User-Agent": "Mozilla/5.0 Chrome/126 Safari/537"})
        client.get("/", headers={"User-Agent": "Mozilla/5.0 (compatible; bingbot/2.0)"})
    lines = [r.getMessage() for r in caplog.records if "ai_bot_visit" in r.getMessage()]
    assert lines == ["ai_bot_visit bot=oai-searchbot status=200 path=/scholarships",
                     "ai_bot_visit bot=perplexitybot status=200 path=/jobs"]


def test_front_end_events_send_only_public_facts():
    """site.js pushes ai_referral and apply_click to the dataLayer; nothing personal goes into them."""
    from pathlib import Path
    js = (Path(__file__).resolve().parent.parent / "app" / "static" / "js" / "site.js").read_text(encoding="utf-8")
    body = js[js.index("function analyticsEvents()"):]
    assert 'event: "ai_referral"' in body and 'event: "apply_click"' in body
    for name in ("chatgpt.com", "perplexity.ai", "gemini.google.com", "copilot.microsoft.com"):
        assert name in body
    for forbidden in ("document.cookie", "localStorage", "email", "password", "input", "FormData"):
        assert forbidden not in body, forbidden
