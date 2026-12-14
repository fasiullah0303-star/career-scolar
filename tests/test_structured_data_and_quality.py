"""Structured data on every kind of page, the validator that checks it, and the content-quality checks."""
import json
import re

import pytest

from app import quality as Q
from app.db import execute, query
from tests.test_app import add_closed_listing, app, client, csrf_from, login  # noqa: F401  (shared fixtures)

SITE = "https://example.org"


def graph(client, path):
    html = client.get(path).get_data(as_text=True)
    blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
    nodes = [n for b in blocks for n in b.get("@graph", [b])]
    return html, nodes


def types(nodes):
    return [n["@type"] for n in nodes]


def clone(app, base_sql, **changes):
    """Insert a copy of an existing listing with some columns changed; returns its slug."""
    with app.app_context():
        base = query(base_sql, one=True)
        d = {c: base[c] for c in base.keys() if c != "id"}
        d.update(changes)
        execute(f"INSERT INTO opportunities ({','.join(d)}) VALUES ({','.join('?' * len(d))})", list(d.values()))
    return changes.get("slug")


# ---------------------------------------------------------------- what each kind of page says about itself

def test_home_describes_the_organisation_and_the_site(client):
    _, nodes = graph(client, "/")
    org = next(n for n in nodes if n["@type"] == "Organization")
    site = next(n for n in nodes if n["@type"] == "WebSite")
    assert org["@id"] == f"{SITE}/#organization" and org["url"] == f"{SITE}/" and org["logo"]["url"].endswith("/static/img/logo-512.png")
    assert org["founder"]["name"] and "description" in org
    assert site["publisher"] == {"@id": org["@id"]} and site["potentialAction"]["@type"] == "SearchAction"
    assert all(u.startswith("https://") for u in org.get("sameAs", []))


def test_a_scholarship_is_a_webpage_never_a_job(client):
    path = "/scholarships/relic-erasmus-mundus-joint-master-in-responsible-leadership-in-cultura"
    _, nodes = graph(client, path)
    assert "JobPosting" not in types(nodes)
    page = next(n for n in nodes if n["@type"] == "WebPage")
    assert page["url"] == SITE + path and page["breadcrumb"] == {"@id": f"{SITE}{path}#breadcrumb"}
    assert page["lastReviewed"] == "2026-11-30" or re.match(r"\d{4}-\d{2}-\d{2}$", page["lastReviewed"])
    crumbs = next(n for n in nodes if n["@type"] == "BreadcrumbList")
    assert crumbs["@id"] == f"{SITE}{path}#breadcrumb" and crumbs["itemListElement"][-1]["item"] == SITE + path


def test_internships_are_not_job_postings_but_real_open_jobs_are(client):
    rows = query_rows(client)
    saw_job = saw_internship = False
    for path, category in rows:
        _, nodes = graph(client, path)
        if category == "internship":
            assert "JobPosting" not in types(nodes), path
            saw_internship = True
        elif "JobPosting" in types(nodes):
            posting = next(n for n in nodes if n["@type"] == "JobPosting")
            assert posting["validThrough"] >= "2026" and posting["datePosted"] and posting["hiringOrganization"]["name"]
            saw_job = True
    assert saw_job and saw_internship


def query_rows(client):
    """(path, job_category) of the first few job pages, internships included."""
    app_ = client.application
    with app_.app_context():
        rows = query("SELECT slug, job_category FROM opportunities WHERE kind = 'job' AND status = 'published' ORDER BY id")
    internships = [r for r in rows if r["job_category"] == "internship"][:3]
    others = [r for r in rows if r["job_category"] != "internship"][:25]
    return [(f"/jobs/{r['slug']}", r["job_category"]) for r in internships + others]


def test_a_closed_listing_never_carries_a_job_posting(app, client):
    slug = clone(app, "SELECT * FROM opportunities WHERE kind = 'job' AND job_category = 'faculty' AND status = 'published' ORDER BY id LIMIT 1",
                 slug="closed-faculty-test", title="Closed Faculty Test", dedupe_key="closed-faculty-test", source_type="manual",
                 deadline_date="2020-01-31", deadline_utc="2020-01-31T12:00:00Z", deadline_time="", deadline_tz="", recurring=0)
    _, nodes = graph(client, f"/jobs/{slug}")
    assert "JobPosting" not in types(nodes) and "WebPage" in types(nodes)


def test_guides_hubs_tools_and_policy_pages_describe_themselves(client):
    expect = {"/scholarships": ["CollectionPage", "BreadcrumbList", "ItemList"], "/jobs": ["CollectionPage", "BreadcrumbList", "ItemList"],
              "/research-internships": ["CollectionPage", "BreadcrumbList", "ItemList"], "/guides": ["CollectionPage", "BreadcrumbList", "ItemList"],
              "/countries": ["CollectionPage", "BreadcrumbList", "ItemList"], "/cv-builder": ["WebPage", "BreadcrumbList", "WebApplication"],
              "/about": ["AboutPage", "BreadcrumbList"], "/contact": ["ContactPage", "BreadcrumbList"], "/privacy": ["WebPage", "BreadcrumbList"],
              "/fully-funded-scholarships": ["CollectionPage", "ItemList", "BreadcrumbList"]}
    for path, want in expect.items():
        _, nodes = graph(client, path)
        for t in want:
            assert t in types(nodes), (path, t)
    _, nodes = graph(client, "/guides/writing-a-statement-of-purpose")
    assert {"Article", "BreadcrumbList"} <= set(types(nodes))
    assert "ld+json" not in client.get("/scholarships?country=PK").get_data(as_text=True)  # filtered lists stay quiet


def test_hub_item_list_counts_all_results_not_only_the_first_page(client):
    _, nodes = graph(client, "/scholarships")
    lst = next(n for n in nodes if n["@type"] == "ItemList")
    assert lst["numberOfItems"] >= len(lst["itemListElement"]) > 0


def test_social_tags_include_a_twitter_image_and_image_alt(client):
    html = client.get("/").get_data(as_text=True)
    assert re.search(r'<meta name="twitter:image" content="https://example\.org/[^"]+">', html)
    assert 'property="og:image:alt"' in html


# ---------------------------------------------------------------- every indexable page passes the checker

def test_every_page_in_the_sitemap_passes_the_quality_checker(app, client):
    with app.app_context():
        found = Q.site_issues(client, SITE)
    assert [i for i in found if i["severity"] in (Q.ERROR, Q.WARN)] == []


def test_checking_the_site_does_not_add_to_view_counts(app, client):
    with app.app_context():
        before = query("SELECT SUM(view_count) AS n FROM opportunities", one=True)["n"]
        Q.site_issues(client, SITE, limit=60)
        assert query("SELECT SUM(view_count) AS n FROM opportunities", one=True)["n"] == before


# ---------------------------------------------------------------- the validator catches real mistakes

def ld(*nodes):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": list(nodes)}) + "</script>"


GOOD_JOB = {"@type": "JobPosting", "title": "Lecturer", "description": "A post.", "datePosted": "2026-11-01", "validThrough": "2030-01-01T00:00:00Z",
            "hiringOrganization": {"@type": "Organization", "name": "X"}, "jobLocation": {"@type": "Place"}}


def codes(html, allow_job=False):
    return {i["code"] for i in Q.jsonld_issues(html, SITE + "/x", allow_jobposting=allow_job)}


def test_validator_accepts_a_correct_job_posting():
    assert codes(ld(GOOD_JOB), allow_job=True) == set()


def test_validator_rejects_an_expired_job_posting():
    assert "jobposting_expired" in codes(ld({**GOOD_JOB, "validThrough": "2020-01-01T00:00:00Z"}), allow_job=True)


def test_validator_rejects_a_job_posting_on_a_page_that_is_not_a_job():
    assert "jobposting_not_a_job" in codes(ld(GOOD_JOB), allow_job=False)


def test_validator_rejects_a_job_posting_with_a_missing_or_future_date():
    assert "jobposting_field" in codes(ld({k: v for k, v in GOOD_JOB.items() if k != "datePosted"}), allow_job=True)
    assert "jobposting_date" in codes(ld({**GOOD_JOB, "datePosted": "2999-01-01"}), allow_job=True)


def test_validator_rejects_duplicate_types_broken_json_and_bad_breadcrumbs():
    crumb = {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                                                           {"@type": "ListItem", "position": 3, "name": "X", "item": SITE + "/x"}]}
    assert "breadcrumb_item" in codes(ld(crumb))
    assert "jsonld_duplicate" in codes(ld(crumb, crumb))
    assert "jsonld_invalid" in codes('<script type="application/ld+json">{"@context": </script>')
    assert "faq_field" in codes(ld({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": "Q?"}]}))
    assert "webpage_date" in codes(ld({"@type": "WebPage", "url": SITE + "/x", "name": "X", "dateModified": "2999-01-01"}))


def test_page_checker_finds_missing_basics():
    html = "<html><head><title>T</title></head><body><h2>x</h2><img src='a.png'></body></html>"
    found = {i["code"] for i in Q.page_issues("/x", html, SITE)}
    assert {"missing_description", "missing_canonical", "h1_count", "image_alt", "social_tag"} <= found


# ---------------------------------------------------------------- data checks never change anything

def test_data_checks_flag_real_problems_and_edit_nothing(app):
    clone(app, "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1",
          slug="dupe-a", title="Duplicate Check Award", organization="Org One", dedupe_key="dupe-a", official_source_url="", source_type="manual")
    clone(app, "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1",
          slug="dupe-b", title="Duplicate Check Award", organization="Org One", dedupe_key="dupe-b", source_type="manual",
          last_verified_at="2999-01-01T00:00:00Z", country_code=None, is_worldwide=0, is_remote=0, application_url="http://insecure.example")
    with app.app_context():
        snapshot = [tuple(r) for r in query("SELECT * FROM opportunities ORDER BY id")]
        found = Q.data_issues()
        codes_ = {i["code"] for i in found}
        assert {"duplicate_listing", "missing_source", "bad_date", "missing_country", "insecure_apply_link"} <= codes_
        assert [tuple(r) for r in query("SELECT * FROM opportunities ORDER BY id")] == snapshot  # read-only
    assert any(i["code"] == "missing_source" and i["id"] for i in found)


def test_a_closed_listing_is_not_reported_as_missing_a_deadline(app):
    add_closed_listing(app)
    with app.app_context():
        assert not [i for i in Q.data_issues() if i["code"] == "missing_deadline" and "pearson" in i["where"]]


def test_a_listing_without_any_date_is_queued_for_review_not_changed(app):
    clone(app, "SELECT * FROM opportunities WHERE kind = 'job' AND status = 'published' ORDER BY id LIMIT 1",
          slug="no-date-job", title="No Date Job", dedupe_key="no-date-job", source_type="manual", deadline_date=None, deadline_utc=None,
          deadline_time="", opens_date=None, rolling=0, recurring=0)
    with app.app_context():
        hit = [i for i in Q.data_issues() if i["code"] == "missing_deadline" and "no-date-job" in i["where"]]
        assert hit and hit[0]["severity"] == Q.REVIEW
        assert query("SELECT status FROM opportunities WHERE slug = 'no-date-job'", one=True)["status"] == "published"


# ---------------------------------------------------------------- command line and admin page

def test_quality_command_passes_on_the_seed_and_fails_when_an_error_exists(app):
    runner = app.test_cli_runner()
    ok = runner.invoke(args=["quality-check"])
    assert ok.exit_code == 0 and "0 errors" in ok.output, ok.output[-400:]
    clone(app, "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1",
          slug="broken-source", title="Broken Source Award", dedupe_key="broken-source", official_source_url="", source_type="manual")
    bad = runner.invoke(args=["quality-check", "--no-pages"])
    assert bad.exit_code == 1 and "missing_source" in bad.output
    assert runner.invoke(args=["quality-check", "--no-pages", "--fail-on", "never"]).exit_code == 0


def test_quality_page_is_for_admins_only_and_shows_the_checks(client):
    assert client.get("/admin/quality").status_code == 302
    login(client)
    page = client.get("/admin/quality").get_data(as_text=True)
    assert "Content quality" in page and "Nothing here changes a listing" in page and "rolling_with_deadline" in page
