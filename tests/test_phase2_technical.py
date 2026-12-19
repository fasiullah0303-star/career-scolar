"""Phase 2 secondary fixes: favicon, Organization and JobPosting data, deadlines calendar, cache validators, www redirect."""
import json
import re
import struct

import pytest

from app import opportunities as O
from app import public as P
from app.db import execute, query
from app.utils import iso_utc
from tests.test_app import app, client  # noqa: F401  (shared fixtures)


def ld_graph(html):
    out = []
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        data = json.loads(raw)
        out += data.get("@graph", [data])
    return out


def set_setting(app, key, value):
    with app.app_context():
        execute("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (key, value))


def png_size(data):
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", data[16:24])


# ---------------------------------------------------------------- favicon

def test_favicon_ico_is_a_valid_icon_with_png_images(client):
    r = client.get("/favicon.ico")
    assert r.status_code == 200 and r.mimetype == "image/x-icon" and "max-age" in r.headers["Cache-Control"]
    data = r.get_data()
    reserved, kind, count = struct.unpack("<HHH", data[:6])
    assert (reserved, kind) == (0, 1) and count >= 1
    for n in range(count):
        w, h, _c, _r, _planes, _bits, size, offset = struct.unpack("<BBBBHHII", data[6 + 16 * n:22 + 16 * n])
        assert png_size(data[offset:offset + size]) == (w or 256, h or 256)


def test_every_kind_of_public_page_points_at_working_icons(app, client):
    with app.app_context():
        s = query("SELECT slug FROM opportunities WHERE kind = 'scholarship' AND status = 'published' LIMIT 1", one=True)["slug"]
        j = query("SELECT slug FROM opportunities WHERE kind = 'job' AND status = 'published' LIMIT 1", one=True)["slug"]
        g = query("SELECT slug FROM guides WHERE status = 'published' LIMIT 1", one=True)["slug"]
    pages = ["/", "/about", "/contact", "/cookies", "/privacy", "/deadlines", "/scholarships", "/jobs", "/guides", "/countries",
             f"/scholarships/{s}", f"/jobs/{j}", f"/guides/{g}", "/fully-funded-scholarships", "/admin/login", "/no-such-page-at-all"]
    for path in pages:
        html = client.get(path).get_data(as_text=True)
        hrefs = re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*href="([^"]+)"', html)
        assert "/favicon.ico" in hrefs, path
        assert any(h.startswith("/static/img/favicon.svg") for h in hrefs), path
        if not path.startswith("/admin"):
            assert any(h.startswith("/static/img/apple-touch-icon.png") for h in hrefs), path
        for h in hrefs:
            assert client.get(h).status_code == 200, (path, h)


def test_touch_icon_and_logo_are_real_square_pngs(client):
    assert png_size(client.get("/static/img/apple-touch-icon.png").get_data()) == (180, 180)
    assert png_size(client.get("/static/img/logo-512.png").get_data()) == (512, 512)


# ---------------------------------------------------------------- Organization

def org(client):
    return next(n for n in ld_graph(client.get("/").get_data(as_text=True)) if n.get("@type") == "Organization")


def test_organization_has_a_png_logo_and_only_real_contact_data(app, client):
    o = org(client)
    assert o["name"] == "Scholar Career" and o["url"] == "https://example.org/"
    assert o["logo"]["url"] == "https://example.org/static/img/logo-512.png" and (o["logo"]["width"], o["logo"]["height"]) == (512, 512)
    assert o["contactPoint"] == {"@type": "ContactPoint", "contactType": "customer support", "url": "https://example.org/contact"}
    assert "sameAs" not in o and "email" not in o["contactPoint"]      # no profile or email is configured, so none is invented


def test_organization_uses_settings_the_owner_entered_and_ignores_bad_ones(app, client):
    set_setting(app, "contact_email", "hello@example.org")
    set_setting(app, "owner_name", "A. Owner")
    set_setting(app, "facebook_url", "https://www.facebook.com/example")
    set_setting(app, "telegram_url", "http://t.me/not-https")          # plain http is not a usable profile address
    o = org(client)
    assert o["contactPoint"]["email"] == "hello@example.org" and o["founder"]["name"] == "A. Owner"
    assert o["sameAs"] == ["https://www.facebook.com/example"]
    set_setting(app, "contact_email", "not an email")
    assert "email" not in org(client)["contactPoint"]


# ---------------------------------------------------------------- JobPosting pay and reference

@pytest.mark.parametrize("text, expected", [
    ("EUR 2,300 gross per month", {"currency": "EUR", "value": {"value": 2300, "unitText": "MONTH"}}),
    ("From EUR 2,788 gross per month", {"currency": "EUR", "value": {"minValue": 2788, "unitText": "MONTH"}}),
    ("EUR 3,706 to EUR 5,760 gross per month for a full-time contract (38 hours), Scale 10", {"currency": "EUR", "value": {"minValue": 3706, "maxValue": 5760, "unitText": "MONTH"}}),
    ("GBP 43,099 to GBP 59,390 per annum, depending on relevant experience", {"currency": "GBP", "value": {"minValue": 43099, "maxValue": 59390, "unitText": "YEAR"}}),
    ("USD 25.5 per hour", {"currency": "USD", "value": {"value": 25.5, "unitText": "HOUR"}}),
])
def test_clear_pay_text_becomes_base_salary(text, expected):
    got = P._base_salary({"salary_verified": 1, "salary_text": text})
    assert got["@type"] == "MonetaryAmount" and got["currency"] == expected["currency"]
    assert got["value"] == {"@type": "QuantitativeValue", **expected["value"]}


@pytest.mark.parametrize("text", [
    "NZ$94,181 to NZ$113,616 (Lecturer scale under the collective agreement)",                       # no unit stated
    "EUR 3,204 at the start to EUR 4,051 in the fourth year, gross per month",                        # two stages, not a range
    "NZ$94,181 to NZ$113,616 for Lecturer; NZ$119,586 to NZ$149,806 for Senior Lecturer",             # several scales
    "Salary NOT SHOWN (page says attractive remuneration); research grant of up to S$180,000",
    "EUR 5,760 to EUR 3,706 gross per month",                                                          # reversed
    "XXX 2,300 gross per month", "Competitive salary", "",
])
def test_unclear_pay_text_is_not_marked_up(text):
    assert P._base_salary({"salary_verified": 1, "salary_text": text}) is None


def test_unverified_pay_is_never_marked_up():
    assert P._base_salary({"salary_verified": 0, "salary_text": "EUR 2,300 gross per month"}) is None


def test_reference_number_only_when_the_listing_quotes_one():
    assert P._job_reference({"important_dates": "Closing date 5 Jan. Reference number PA2026/3472.", "overview": ""}) == "PA2026/3472"
    assert P._job_reference({"important_dates": "", "overview": "Reference number 2026/716 on the advert"}) == "2026/716"
    assert P._job_reference({"important_dates": "See the vacancy notices page", "overview": "A reference letter is needed"}) is None


def test_job_posting_marks_up_pay_on_real_listings_and_never_claims_direct_apply(app, client):
    seen = {"salary": 0, "plain": 0, "identifier": 0}
    with app.app_context():
        rows = [O.enrich(r) for r in query("SELECT * FROM opportunities WHERE kind = 'job' AND status = 'published' ORDER BY id")]
    for e in rows:
        posting = P._job_posting(e)
        if not posting:
            continue
        assert "directApply" not in posting                                  # whether the form is on the employer's own page is not recorded
        if "baseSalary" in posting:
            seen["salary"] += 1
            assert e["salary_verified"] and e["salary_text"]
            html = client.get(e["path"]).get_data(as_text=True)
            node = next(n for n in ld_graph(html) if n.get("@type") == "JobPosting")
            assert node["baseSalary"] == posting["baseSalary"]
            flat = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
            assert re.sub(r"\s+", " ", e["salary_text"]).split(",")[0][:30] in flat    # the page shows the same pay
        else:
            seen["plain"] += 1
        if "identifier" in posting:
            seen["identifier"] += 1
            assert posting["identifier"]["value"] in (e["important_dates"] or "") + (e["overview"] or "")
    assert seen["salary"] >= 15 and seen["plain"] > 0


# ---------------------------------------------------------------- deadlines calendar

def test_light_enrich_skips_only_the_expensive_parts_of_a_row(app):
    with app.app_context():
        row = query("SELECT * FROM opportunities WHERE status = 'published' ORDER BY id LIMIT 1", one=True)
        full, light = O.enrich(row), O.enrich(row, light=True)
    assert set(full) - set(light) == {"quick_answer", "summary_rows", "apply_glance", "faq_all", "funding_facts", "funding_label", "funding_rows"}
    assert all(full[k] == light[k] for k in light)


def test_deadlines_page_still_lists_every_open_listing_with_a_deadline_or_none(app, client):
    html = client.get("/deadlines").get_data(as_text=True)
    with app.app_context():
        dated = query("SELECT slug, kind, job_category FROM opportunities WHERE status = 'published' AND deadline_utc IS NOT NULL AND deadline_utc >= ?", (iso_utc(),))
        undated = query("SELECT slug, kind, job_category FROM opportunities WHERE status = 'published' AND deadline_utc IS NULL")
    assert len(dated) > 300
    for r in list(dated) + list(undated):
        assert f'href="/{"scholarships" if r["kind"] == "scholarship" else ("internships" if r["job_category"] == "internship" else "jobs")}/{r["slug"]}"' in html, r["slug"]
    assert f"All {len(dated)} open" in re.sub(r"\s+", " ", html)


# ---------------------------------------------------------------- cache validators

def test_public_html_gets_a_validator_and_answers_a_repeat_with_304(client):
    r = client.get("/about")
    etag = r.headers["ETag"]
    assert etag.startswith('W/"') and r.headers["Cache-Control"] == "no-cache"
    again = client.get("/about", headers={"If-None-Match": etag})
    assert again.status_code == 304 and again.get_data() == b""
    assert client.get("/about", headers={"If-None-Match": 'W/"something-else"'}).status_code == 200


def test_a_changed_page_gets_a_new_validator(app, client):
    with app.app_context():
        slug = query("SELECT slug FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1", one=True)["slug"]
    first = client.get(f"/scholarships/{slug}").headers["ETag"]
    with app.app_context():
        execute("UPDATE opportunities SET summary = summary || ' Extra sentence.' WHERE slug = ?", (slug,))
    second = client.get(f"/scholarships/{slug}")
    assert second.headers["ETag"] != first and client.get(f"/scholarships/{slug}", headers={"If-None-Match": first}).status_code == 200


def test_admin_and_api_paths_are_never_given_a_cacheable_validator(client):
    r = client.get("/admin/login")
    assert r.headers["Cache-Control"] == "no-store" and "ETag" not in r.headers
    assert "ETag" not in client.get("/api/saved?ids=1").headers


def test_a_response_that_sets_a_cookie_is_not_given_a_validator(app):
    @app.route("/__sets_cookie")
    def sets_cookie():
        from flask import make_response
        resp = make_response("<html><body>hi</body></html>")
        resp.set_cookie("x", "1")
        return resp
    r = app.test_client().get("/__sets_cookie")
    assert "ETag" not in r.headers and "Cache-Control" not in r.headers


def test_static_files_and_other_chosen_cache_headers_are_unchanged(client):
    assert client.get("/static/img/favicon.svg?v=abc").headers["Cache-Control"] == "public, max-age=31536000, immutable"
    assert client.get("/llms.txt").headers["Cache-Control"] == "public, max-age=3600"
    sm = client.get("/sitemap.xml")
    assert sm.headers["ETag"].startswith('W/"') and client.get("/sitemap.xml", headers={"If-None-Match": sm.headers["ETag"]}).status_code == 304
    assert "ETag" in client.get("/robots.txt").headers


# ---------------------------------------------------------------- www -> canonical host

def test_www_host_gets_one_permanent_redirect_to_the_canonical_host_keeping_path_and_query(client):
    r = client.get("/scholarships?level=phd&page=2", headers={"Host": "www.example.org"})
    assert r.status_code == 301 and r.headers["Location"] == "https://example.org/scholarships?level=phd&page=2"
    assert client.get("/", headers={"Host": "www.example.org"}).headers["Location"] == "https://example.org/"
    assert client.get("/jobs", headers={"Host": "example.org"}).status_code == 200


def test_www_redirect_is_for_reads_only_and_other_hosts_are_untouched(client):
    assert client.post("/subscribe", headers={"Host": "www.example.org"}).status_code != 301
    assert client.get("/jobs", headers={"Host": "staging.example.net"}).status_code == 200


def test_no_www_redirect_when_the_site_is_not_a_public_https_address(tmp_path, monkeypatch):
    from app import create_app
    monkeypatch.setenv("SECRET_KEY", "k"); monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db")); monkeypatch.setenv("SITE_URL", "http://localhost:5000")
    c = create_app({"TESTING": True}).test_client()
    assert c.get("/jobs", headers={"Host": "www.localhost"}).status_code != 301
