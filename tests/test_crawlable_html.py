"""What a crawler that does not run JavaScript receives: the first HTML response of every kind of page.

AI assistants' crawlers and many search crawlers read only the server's HTML. These tests fetch pages with the Flask
test client (which never runs any script) and check that the facts a student needs are already in that HTML."""
import re

import pytest

from app import quality as Q
from app.db import query
from app.public import STATIC_PAGES
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

SITE = "https://example.org"
RELIC = "relic-erasmus-mundus-joint-master-in-responsible-leadership-in-cultura"
AALTO = "staff-scientist-aalto-university-rotor-laboratory"


def html(client, path):
    r = client.get(path)
    assert r.status_code == 200, path
    return r.get_data(as_text=True)


def visible(page):
    page = re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))


def first_listing(app, kind):
    with app.app_context():
        r = query("SELECT slug FROM opportunities WHERE kind = ? AND status = 'published' ORDER BY id LIMIT 1", (kind,), one=True)
    return f"/{'scholarships' if kind == 'scholarship' else 'jobs'}/{r['slug']}"


def listing_paths(app):
    return [f"/scholarships/{RELIC}", f"/jobs/{AALTO}", first_listing(app, "scholarship"), first_listing(app, "job")]


def static_paths():
    return ["/", "/scholarships", "/jobs", "/research-internships", "/guides", "/countries", "/compare", "/cv-builder",
            "/deadlines", "/blog", "/career-guides", "/contact", "/photo-credits"] + [f"/{n}" for n in STATIC_PAGES]


def test_every_kind_of_page_has_the_head_and_one_h1_in_its_first_html(app, client):
    with app.app_context():
        guide = query("SELECT slug FROM guides WHERE status = 'published' ORDER BY id LIMIT 1", one=True)["slug"]
    paths = static_paths() + listing_paths(app) + [f"/guides/{guide}", "/compare/pakistan-students"]
    for path in paths:
        r = client.get(path)
        if r.status_code != 200:
            continue                       # a landing or comparison page that does not exist yet is not part of this check
        page = r.get_data(as_text=True)
        bad = [i for i in Q.page_issues(path, page, SITE, noindex_ok="noindex" in page) if i["severity"] == Q.ERROR]
        assert not bad, (path, bad)
        assert re.search(r"<html[^>]+lang=", page), path


def test_listing_pages_carry_the_facts_in_the_server_html(app, client):
    for path in listing_paths(app):
        page = html(client, path)
        text = visible(page)
        assert 'class="opp-summary' in page, path                    # the quick summary box
        for label in ("Deadline", "Official application link", "Last verified"):
            assert label in text, (path, label)
        assert "Eligibility" in text, path
        assert "Official sources and application link" in text, path
        assert re.search(r'<a [^>]*href="https?://[^"]+"[^>]*rel="[^"]*noopener', page), path   # a real outbound source link, safe rel
        assert "<noscript>" not in page or "enable JavaScript" not in visible(page), path


def test_listing_json_ld_parses_and_never_makes_a_scholarship_a_job(app, client):
    for path in listing_paths(app):
        page = html(client, path)
        blocks, problems = Q.extract_jsonld(page)
        assert blocks and not problems, (path, problems)
        types = {n.get("@type") for b in blocks for n in Q._nodes(b)}
        if path.startswith("/scholarships/"):
            assert "JobPosting" not in types, path
        assert {"BreadcrumbList"} <= types, path


def test_comparison_and_landing_pages_have_their_table_in_the_server_html(client):
    page = html(client, "/compare")
    assert "<a " in page and "/compare/" in page
    index = re.findall(r'href="(/compare/[^"]+)"', page)
    assert index
    for path in index[:6]:
        r = client.get(path)
        assert r.status_code == 200, path
        body = r.get_data(as_text=True)
        assert "<table" in body and "<th" in body and "<tbody" in body, path
        assert re.search(r"data-sort|<caption", body), path
        assert Q.extract_jsonld(body)[0], path


def test_the_cv_builder_and_policy_pages_have_real_text_without_javascript(client):
    assert len(visible(html(client, "/cv-builder"))) > 800
    for name in STATIC_PAGES:
        assert len(visible(html(client, f"/{name}"))) > 400, name


def test_the_whole_sitemap_passes_the_page_checks_with_no_errors(app, client):
    with app.app_context():
        errors = [i for i in Q.site_issues(client, SITE) if i["severity"] == Q.ERROR]
    assert not errors, errors[:5]
