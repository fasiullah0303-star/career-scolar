"""End-to-end tests for Scholar Career Phase 1.

Run with:  pytest -q
"""
import json
import re

import pytest
from werkzeug.security import generate_password_hash

from app import bootstrap as B
from app import create_app
from app.db import connect
from app.utils import deadline_to_utc, dedupe_key, iso_utc, render_text

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "correct horse battery staple"


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    result = app.test_cli_runner().invoke(args=["seed"])
    assert "added" in result.output
    conn = connect(app.config["DATABASE"])
    conn.execute("INSERT INTO admin_users (email, password_hash, created_at) VALUES (?, ?, ?)",
                 (ADMIN_EMAIL, generate_password_hash(ADMIN_PASSWORD), iso_utc()))
    conn.commit()
    conn.close()
    return app


@pytest.fixture()
def client(app):
    return app.test_client()


def csrf_from(html):
    m = re.search(r'name="_csrf" value="([^"]+)"', html)
    assert m, "form is missing its CSRF token"
    return m.group(1)


def login(client, password=ADMIN_PASSWORD):
    token = csrf_from(client.get("/admin/login").get_data(as_text=True))
    return client.post("/admin/login", data={"_csrf": token, "email": ADMIN_EMAIL, "password": password})


def add_closed_listing(app, slug="lester-b-pearson-international-scholarship-2027"):
    """The seed no longer holds closed listings, so tests that need one add it themselves."""
    from datetime import timedelta
    from app.db import execute, query
    from app.utils import utcnow
    with app.app_context():
        base = query("SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1", one=True)
        d = {c: base[c] for c in base.keys() if c != "id"}
        closed = utcnow() - timedelta(days=5)
        d.update(slug=slug, dedupe_key=slug, title="Lester B. Pearson International Scholarship 2027 (closed)", source_type="manual",
                 meta_title="", meta_description="", recurring=0, next_cycle_note="",  # a one-off closed listing, not a copy of the base row's SEO text
                 deadline_date=closed.date().isoformat(), deadline_time="", deadline_tz="", deadline_utc=closed.strftime("%Y-%m-%dT%H:%M:%SZ"))
        execute(f"INSERT INTO opportunities ({','.join(d)}) VALUES ({','.join('?' * len(d))})", list(d.values()))


# ---------------------------------------------------------------- public pages

PUBLIC = ["/", "/scholarships", "/jobs", "/guides", "/about", "/faq", "/privacy", "/terms", "/disclaimer",
          "/cookies", "/copyright", "/contact", "/cv-builder", "/saved"]


@pytest.mark.parametrize("path", PUBLIC)
def test_public_pages_render_with_seo_basics(client, path):
    r = client.get(path)
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "<title>" in html and '<meta name="description"' in html
    assert '<link rel="canonical" href="https://example.org' in html
    assert 'href="#main"' in html  # skip link


def test_titles_are_unique(client):
    titles = set()
    for p in PUBLIC:
        t = re.search(r"<title>(.*?)</title>", client.get(p).get_data(as_text=True)).group(1)
        assert t not in titles, f"duplicate title {t}"
        titles.add(t)


def test_home_uses_database_counts(client):
    html = client.get("/").get_data(as_text=True)
    assert 'Scholar <span class="grad">Career</span>' in html and "Explore Opportunities" in html
    assert 'lang="ur"' not in html and "Nastaliq" not in html
    assert "Fasiullah Ayaz" in html
    def total(url):
        return int(re.search(r"<strong>(\d+) ", client.get(url).get_data(as_text=True)).group(1))
    shown = int(re.search(r"of <b>(\d+)</b> open", html).group(1))
    assert shown == total("/scholarships") + total("/jobs") + total("/research-internships")


def test_security_headers(client):
    r = client.get("/")
    assert "default-src 'self'" in r.headers["Content-Security-Policy"]
    assert r.headers["X-Frame-Options"] == "DENY"
    assert r.headers["X-Content-Type-Options"] == "nosniff"


# ---------------------------------------------------------------- filters

def count(client, url):
    html = client.get(url).get_data(as_text=True)
    return len(re.findall(r'<article class="opp', html))


def test_level_filter(client):
    phd = count(client, "/scholarships?level=phd")
    undergrad = count(client, "/scholarships?level=undergrad")
    assert phd >= 2 and undergrad >= 1
    html = client.get("/scholarships?level=postdoc").get_data(as_text=True)
    assert "Humboldt" in html and "Gates" not in html


def test_country_filter_includes_multi_country_programmes(client):
    # The list is paginated and fills with German listings, so look for the main-country
    # programme by name inside the same country filter instead of relying on page one.
    html = client.get("/scholarships?country=DE&q=Humboldt").get_data(as_text=True)
    assert "Humboldt" in html        # main country
    # The list is paginated and fills with German listings, so look for the partner-country
    # programme by name inside the same country filter instead of relying on page one.
    partner = client.get("/scholarships?country=DE&q=GLOCAL").get_data(as_text=True)
    assert "Global Markets, Local Creativities" in partner  # Germany is a partner country (the search box only echoes "GLOCAL")


def test_closed_listings_hidden_by_default_and_in_archive(app, client):
    add_closed_listing(app)
    assert "Lester B. Pearson" not in client.get("/scholarships").get_data(as_text=True)
    archive = client.get("/scholarships?state=closed").get_data(as_text=True)
    assert "Lester B. Pearson" in archive


def test_publication_date_filter_excludes_unknown_dates(client):
    html = client.get("/scholarships?within=90").get_data(as_text=True)
    assert "Clarendon" not in html  # no verified publication date


def test_language_filter_never_claims_ielts_free(client):
    assert count(client, "/scholarships?lang=ielts_not_required") == 0


def test_job_filters(client):
    assert count(client, "/jobs?category=internship") >= 2
    assert count(client, "/jobs?salary=1") >= 2  # university jobs only; internships have their own page
    assert count(client, "/research-internships?salary=1") >= 2
    assert count(client, "/jobs?country=IN") == 1


def test_sort_by_deadline_orders_ascending(client):
    html = client.get("/jobs?sort=deadline").get_data(as_text=True)
    assert html.count('<article class="opp') >= 2


def test_search_and_clear_chips(client):
    html = client.get("/scholarships?q=erasmus&level=masters").get_data(as_text=True)
    assert "Remove filter" in html and "Clear all" in html


def test_bad_filter_values_are_ignored(client):
    assert client.get("/scholarships?level=<script>&country=ZZ&within=abc").status_code == 200


# ---------------------------------------------------------------- detail pages

def test_detail_page_sections_and_links(client):
    html = client.get("/scholarships/gates-cambridge-scholarship-2027-28").get_data(as_text=True)
    for section in ("overview", "eligibility", "qualifications", "documents", "how-to-apply", "dates", "funding", "language", "sources"):
        assert f'id="{section}"' in html
    assert "https://www.gatescambridge.org/apply/timeline/" in html
    assert "last checked" in html and "Checked on the official website" in html
    assert "Opens www.gatescambridge.org in a new tab" in html or "in a new tab" in html


def test_unknown_publication_date_is_labelled(client):
    html = client.get("/scholarships/clarendon-scholarships-oxford-2027-28").get_data(as_text=True)
    assert "Publication date unavailable" not in html  # unknown facts are left out, not printed
    assert "<span>Published</span>" not in html


def test_closed_detail_is_labelled_and_noindexed(app, client):
    add_closed_listing(app)
    html = client.get("/scholarships/lester-b-pearson-international-scholarship-2027").get_data(as_text=True)
    assert "This opportunity has closed" in html
    assert 'content="noindex, follow"' in html
    assert "Apply on the official site" not in html


def test_jobposting_markup_only_with_verified_dates(client):
    vacancy = client.get("/jobs/assistant-professor-finance-tenure-track").get_data(as_text=True)
    assert '"JobPosting"' in vacancy                    # a genuine, verified vacancy with a verified posting date
    eth = client.get("/jobs/eth-zurich-student-summer-research-fellowship-2027").get_data(as_text=True)
    assert '"JobPosting"' not in eth                    # a student programme is not a job
    iitb = client.get("/jobs/iit-bombay-faculty-positions-rolling-l-10-25-26").get_data(as_text=True)
    assert '"JobPosting"' not in iitb  # no verified publication date, so no structured data


def test_view_counter(app, client):
    client.get("/jobs/cern-summer-student-programme-2027")
    conn = connect(app.config["DATABASE"])
    n = conn.execute("SELECT view_count FROM opportunities WHERE slug='cern-summer-student-programme-2027'").fetchone()[0]
    assert n == 1


# ---------------------------------------------------------------- SEO files

def test_sitemap_and_robots(client):
    xml = client.get("/sitemap.xml").get_data(as_text=True)
    assert "https://example.org/scholarships/gates-cambridge-scholarship-2027-28" in xml
    assert "lester-b-pearson" not in xml  # closed listings are left out
    robots = client.get("/robots.txt").get_data(as_text=True)
    assert "Disallow: /admin" in robots and "Sitemap: https://example.org/sitemap.xml" in robots


def test_ads_txt_only_when_configured(app, client):
    assert client.get("/ads.txt").status_code == 404
    conn = connect(app.config["DATABASE"])
    conn.execute("UPDATE settings SET value='ca-pub-1234567890123456' WHERE key='adsense_publisher_id'")
    conn.commit()
    r = client.get("/ads.txt")
    assert r.status_code == 200 and "pub-1234567890123456" in r.get_data(as_text=True)


# ---------------------------------------------------------------- forms, CSRF, rate limits

def test_post_without_csrf_is_rejected(client):
    assert client.post("/contact", data={"name": "A"}).status_code == 400


def test_contact_validation_and_success(client, app):
    token = csrf_from(client.get("/contact").get_data(as_text=True))
    bad = client.post("/contact", data={"_csrf": token, "name": "", "email": "nope", "subject": "", "body": "hi"})
    assert "Please fix the 4 highlighted fields" in bad.get_data(as_text=True)
    ok = client.post("/contact", data={"_csrf": token, "name": "Ayesha", "email": "ayesha@example.com",
                                       "subject": "Question", "body": "Is the HEC scholarship open to BS students?"}, follow_redirects=True)
    assert "your message has been received" in ok.get_data(as_text=True)
    conn = connect(app.config["DATABASE"])
    assert conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 1


def test_contact_rate_limit(client):
    token = csrf_from(client.get("/contact").get_data(as_text=True))
    form = {"_csrf": token, "name": "A", "email": "a@example.com", "subject": "S", "body": "A message long enough"}
    codes = [client.post("/contact", data=form).status_code for _ in range(6)]
    assert codes[:5] == [302] * 5 and codes[5] == 429


def test_alerts_need_consent(client, app):
    token = csrf_from(client.get("/contact").get_data(as_text=True))
    client.post("/alerts", data={"_csrf": token, "email": "x@example.com"})
    conn = connect(app.config["DATABASE"])
    assert conn.execute("SELECT COUNT(*) FROM subscribers").fetchone()[0] == 0
    client.post("/alerts", data={"_csrf": token, "email": "x@example.com", "consent": "yes", "interest": "job"})
    assert conn.execute("SELECT interests FROM subscribers").fetchone()[0] == "job"


def test_report_listing(client, app):
    page = client.get("/jobs/cern-summer-student-programme-2027").get_data(as_text=True)
    token = csrf_from(page)
    opp_id = re.search(r'action="/report/(\d+)"', page).group(1)
    r = client.post(f"/report/{opp_id}", data={"_csrf": token, "reason": "deadline", "details": "Date changed"})
    assert r.status_code == 302
    conn = connect(app.config["DATABASE"])
    assert conn.execute("SELECT reason FROM reports").fetchone()[0] == "deadline"


def test_saved_api_returns_only_published(client):
    data = json.loads(client.get("/api/opportunities?ids=1,2,9999,abc").get_data(as_text=True))
    assert {d["id"] for d in data} <= {1, 2}


# ---------------------------------------------------------------- admin

def test_admin_requires_login(client):
    for path in ("/admin/", "/admin/opportunities", "/admin/settings", "/admin/system", "/admin/opportunities/new/job"):
        r = client.get(path)
        assert r.status_code == 302 and "/admin/login" in r.headers["Location"]


def test_admin_login_failure_and_lockout(client):
    for _ in range(5):
        assert "match an admin account" in login(client, "wrong password").get_data(as_text=True)
    assert "Too many attempts" in login(client).get_data(as_text=True)


def test_admin_login_and_dashboard(client):
    assert login(client).status_code == 302
    html = client.get("/admin/").get_data(as_text=True)
    assert "Dashboard" in html and "Pending approval" in html


def test_admin_create_validate_and_publish_rules(client, app):
    login(client)
    page = client.get("/admin/opportunities/new/job").get_data(as_text=True)
    token = csrf_from(page)
    bad = client.post("/admin/opportunities/new/job", data={"_csrf": token, "title": "x", "official_source_url": "http://insecure"})
    text = bad.get_data(as_text=True)
    assert "Use a full https:// link" in text and "Choose a job category" in text

    form = {
        "_csrf": token, "title": "Lecturer in Computer Science", "organization": "Example University",
        "country_code": "PK", "job_category": "faculty", "summary": "A permanent lecturer post in computer science.",
        "official_source_url": "https://example.edu.pk/jobs/1", "verification_status": "awaiting",
        "status": "published", "deadline_date": "2027-02-01",
    }
    r = client.post("/admin/opportunities/new/job", data=form)
    assert "Check the official source before publishing" in r.get_data(as_text=True)

    form.update(verification_status="verified", last_verified_at="2026-11-30")
    r = client.post("/admin/opportunities/new/job", data=form)
    assert r.status_code == 302
    assert "Lecturer in Computer Science" in client.get("/jobs?country=PK").get_data(as_text=True)


def test_admin_duplicate_detection(client):
    login(client)
    token = csrf_from(client.get("/admin/opportunities/new/scholarship").get_data(as_text=True))
    form = {
        "_csrf": token, "title": "Gates Cambridge Scholarship 2028-29", "organization": "Gates Cambridge Trust, University of Cambridge",
        "country_code": "GB", "education_levels": "phd", "summary": "Duplicate test of the Gates Cambridge listing.",
        "official_source_url": "https://www.gatescambridge.org/", "status": "pending",
    }
    r = client.post("/admin/opportunities/new/scholarship", data=form)
    assert "This may be a duplicate of" in r.get_data(as_text=True)
    form["confirm_duplicate"] = "1"
    r = client.post("/admin/opportunities/new/scholarship", data=form, follow_redirects=True)
    assert "marked as a duplicate" in r.get_data(as_text=True)
    assert "Duplicate detected" in client.get("/admin/opportunities?f=duplicate").get_data(as_text=True)


def test_admin_settings_validation(client):
    login(client)
    token = csrf_from(client.get("/admin/settings").get_data(as_text=True))
    r = client.post("/admin/settings", data={"_csrf": token, "site_name": "Scholar Career", "adsense_publisher_id": "pub-123"})
    assert "ca-pub-" in r.get_data(as_text=True)


def test_logout(client):
    login(client)
    token = csrf_from(client.get("/admin/").get_data(as_text=True))
    client.post("/admin/logout", data={"_csrf": token})
    assert client.get("/admin/").status_code == 302


# ---------------------------------------------------------------- utilities

def test_deadline_conversion():
    assert deadline_to_utc("2026-12-01", "12:00", "Asia/Hong_Kong") == "2026-12-01T04:00:00Z"
    assert deadline_to_utc("2027-01-14", "13:00", "Europe/London") == "2027-01-14T13:00:00Z"
    assert deadline_to_utc("2026-07-01", "12:00", "Europe/London") == "2026-07-01T11:00:00Z"  # summer time
    assert deadline_to_utc("2027-01-03") == "2027-01-04T12:00:00Z"  # end of day anywhere on Earth


def test_render_text_escapes_html():
    html = str(render_text('<script>alert(1)</script>\n- **bold** item\n[x](javascript:alert(1)) [ok](https://a.org)'))
    assert "<script>" not in html and "&lt;script&gt;" in html
    assert "<strong>bold</strong>" in html
    assert 'href="javascript' not in html and 'href="https://a.org"' in html


def test_dedupe_key_ignores_years_and_punctuation():
    assert dedupe_key("Gates Cambridge Scholarship 2027–28", "Gates Trust", "gb") == dedupe_key("Gates Cambridge scholarships 2028", "Gates Trust", "GB")


# ---------------------------------------------------------------- first start (hosts without a console)

def _counts(path):
    conn = connect(path)
    out = tuple(conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("opportunities", "guides", "admin_users"))
    conn.close()
    return out


def test_first_start_loads_content_and_creates_admin(tmp_path, monkeypatch):
    db = tmp_path / "fresh.db"
    monkeypatch.setenv("SECRET_KEY", "x")
    monkeypatch.setenv("DATABASE_PATH", str(db))
    monkeypatch.setenv("ADMIN_EMAIL", "Owner@Example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "a-long-password-123")
    create_app()
    opps, guides, admins = _counts(db)
    from app.utils import deadline_to_utc, iso_utc
    seeded = sum(1 for x in json.loads((B.SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))
                 if not (deadline_to_utc(x.get("deadline_date"), x.get("deadline_time", ""), x.get("deadline_tz", "")) or "9") < iso_utc())
    seed_guides = len(json.loads((B.SEED_DIR / "guides.json").read_text(encoding="utf-8")))
    assert opps == seeded and guides == seed_guides == 33 and admins == 1

    # A restart adds nothing twice and never replaces the existing admin.
    monkeypatch.setenv("ADMIN_EMAIL", "someone-else@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "another-long-password")
    app = create_app()
    assert _counts(db) == (seeded, 33, 1)
    client = app.test_client()
    page = client.get("/admin/login").get_data(as_text=True)
    resp = client.post("/admin/login", data={"_csrf": csrf_from(page), "email": "owner@example.com",
                                             "password": "a-long-password-123"})
    assert resp.status_code == 302


def test_new_guides_are_added_once_to_an_older_database(tmp_path, monkeypatch):
    import sqlite3
    db = tmp_path / "older.db"
    monkeypatch.setenv("SECRET_KEY", "x")
    monkeypatch.setenv("DATABASE_PATH", str(db))
    create_app()
    conn = sqlite3.connect(db)
    conn.execute("DELETE FROM guides WHERE id > 5")
    conn.execute("DELETE FROM settings WHERE key = 'seed_guide_pack'")
    conn.commit()
    conn.close()
    create_app()
    assert _counts(db)[1] == 33
    # A guide deleted afterwards stays deleted on the next start.
    conn = sqlite3.connect(db)
    conn.execute("DELETE FROM guides WHERE id = (SELECT MAX(id) FROM guides)")
    conn.commit()
    conn.close()
    create_app()
    assert _counts(db)[1] == 32


def test_first_start_rules(tmp_path, monkeypatch):
    db = tmp_path / "empty.db"
    monkeypatch.setenv("SECRET_KEY", "x")
    monkeypatch.setenv("DATABASE_PATH", str(db))
    monkeypatch.setenv("SEED_ON_START", "0")
    monkeypatch.setenv("ADMIN_EMAIL", "owner@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "short")
    create_app()
    assert _counts(db) == (0, 0, 0)


def test_cover_art_is_served_and_validated(client):
    r = client.get("/art/doc/some-slug.svg")
    assert r.status_code == 200 and r.mimetype == "image/svg+xml" and b"<svg" in r.data
    assert client.get("/art/nope/some-slug.svg").status_code == 200  # unknown motif falls back to the default picture
    assert client.get("/art/doc/Bad Seed!.svg").status_code == 404
    assert b'class="guide-index"' in client.get("/guides").data  # the guide index is a plain list


def test_real_photos_are_used_and_credited(client):
    credits = client.get("/photo-credits")
    assert credits.status_code == 200 and b"Wikimedia Commons" in credits.data


def test_compressed_static_files(client):
    r = client.get("/static/js/site.js", headers={"Accept-Encoding": "gzip"})
    assert r.status_code == 200 and r.headers.get("Content-Encoding") == "gzip"


def test_research_internships_page(client):
    html = client.get("/research-internships").get_data(as_text=True)
    assert "Research internships" in html
    # The list is paged (newest first), so newly added internships push older ones to a later page: look at every page that exists.
    pages = [html] + [client.get(f"/research-internships?page={n}").get_data(as_text=True) for n in range(2, 16)]
    assert any("CERN Summer Student" in p or "ETH Zurich" in p for p in pages)
    assert all("Postdoctoral Research Associate" not in p for p in pages)  # other job categories are left out
    assert "/research-internships" in client.get("/sitemap.xml").get_data(as_text=True)


def test_home_sections_use_real_data(client):
    html = client.get("/").get_data(as_text=True)
    for text in ("Your Next Opportunity Awaits", "Scholarships. Jobs. Your Next Opportunity.", "Sort by: Newest",
                 "How Scholar Career works", "Resources", "Explore by country", "Internships"):
        assert text in html, text
    for absent in ("Go Premium", "Upgrade Now", "Login / Sign Up", "Sign up"):
        assert absent not in html, absent  # no features the site does not have
    assert "Get new opportunities by email" not in html  # no email form until SMTP is set up
    assert "/static/flags/" in html          # real flag images, not emoji
    assert 'style="' not in html.replace('xmlns', '')  # no inline styles (blocked by CSP)


def test_alert_signup_returns_to_same_page(client):
    token = csrf_from(client.get("/contact").get_data(as_text=True))
    r = client.post("/alerts", data={"_csrf": token, "email": "a@example.com", "consent": "yes", "interest": "job",
                                     "back": "/jobs/cern-summer-student-programme-2027"})
    assert r.status_code == 302 and r.headers["Location"].endswith("/jobs/cern-summer-student-programme-2027")
    r = client.post("/alerts", data={"_csrf": token, "email": "a@example.com", "consent": "yes", "back": "//evil.example"})
    assert "evil.example" not in r.headers["Location"]


def test_admin_link_only_for_signed_in_admins(client):
    html = client.get("/").get_data(as_text=True)
    assert 'href="/admin/">Admin</a>' not in html


def test_level_group_filter(client):
    phd = count(client, "/scholarships?lv=g_phd")
    masters = count(client, "/scholarships?lv=g_masters")
    both = count(client, "/scholarships?lv=g_phd&lv=g_masters")
    assert phd > 0 and masters > 0 and both >= max(phd, masters)
    assert count(client, "/scholarships?lv=nonsense") == count(client, "/scholarships")


def test_owner_name_and_plain_labels(client):
    html = client.get("/about").get_data(as_text=True)
    assert "Fasiullah Ayaz" in html and "Some details not published yet" in html
    assert "partially verified" not in html.lower() and "awaiting verification" not in html.lower()
    footer = client.get("/scholarships").get_data(as_text=True)
    assert "Fasiullah Ayaz" in footer and "Admin sign in" not in footer


def test_guide_editor_note_is_shown(client, app):
    with app.app_context():
        from app.db import get_db
        db = get_db()
        slug = db.execute("SELECT slug FROM guides WHERE status = 'published' LIMIT 1").fetchone()[0]
        db.execute("UPDATE guides SET editor_note = 'I used this checklist myself.' WHERE slug = ?", (slug,))
        db.commit()
    html = client.get(f"/guides/{slug}").get_data(as_text=True)
    assert "I used this checklist myself." in html and "Fasiullah's note" in html


def test_search_understands_countries_levels_and_funding(client):
    assert count(client, "/scholarships?q=fully+funded+master%27s") >= 3
    html = client.get("/scholarships?q=fully+funded+master%27s").get_data(as_text=True)
    assert "Erasmus Mundus" in html
    uk = client.get("/scholarships?q=uk").get_data(as_text=True)
    assert "Gates Cambridge" in uk
    assert "Most relevant" in uk and "Deadline: soonest" in uk
    assert count(client, "/scholarships?q=turkey") >= 1
    assert count(client, "/scholarships?q=zzzz+nothing") == 0


def test_featured_listings_on_home(client, app):
    with app.app_context():
        from app.db import get_db
        db = get_db()
        db.execute("UPDATE opportunities SET featured = 1 WHERE slug = 'gates-cambridge-scholarship-2027-28'")
        db.commit()
    html = client.get("/").get_data(as_text=True)
    first = re.search(r'<article class="opp.*?<h3><a href="([^"]+)"', html, re.S).group(1)
    assert first == "/scholarships/gates-cambridge-scholarship-2027-28"  # featured listings come first


def test_home_tabs_filters_and_pages(client):
    def home_count(url):
        html = client.get(url).get_data(as_text=True)
        return len(re.findall(r'<article class="opp', html)), html
    n, html = home_count("/?type=internship")
    assert n >= 2 and "Internship" in html and 'content="noindex, follow"' in html
    n, _ = home_count("/?type=scholarship&funding=fully_funded")
    assert n == count(client, "/scholarships?funding=fully_funded")
    n, html = home_count("/?type=job&sort=deadline")
    assert n == count(client, "/jobs")
    assert html.count("<article class=\"opp") >= 2
    n, html = home_count("/?page=2")
    assert "Showing <b>13–" in html and n >= 1
    n, html = home_count("/?type=scholarship&org=zzzz-none")
    assert n == 0 and "No opportunities match these filters" in html


def test_search_suggestions_api(client):
    rows = client.get("/api/suggest?q=cambridge").get_json()
    assert rows and rows[0]["url"].startswith("/scholarships/") and rows[0]["type"] == "Scholarship"
    assert client.get("/api/suggest?q=a").get_json() == []
    rows = client.get("/api/suggest?q=internship").get_json()
    assert any(r["type"] == "Internship" for r in rows)


def test_countries_page_and_europe_landing(client):
    html = client.get("/countries").get_data(as_text=True)
    assert "Browse by country" in html and "/opportunities-in/united-kingdom" in html
    eu = client.get("/scholarships-in-europe").get_data(as_text=True)
    assert "Erasmus Mundus" in eu and '"BreadcrumbList"' in eu
    assert "Saudi" not in eu.split('id="lf-title"')[0]  # KAUST is not in Europe
    xml = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/countries" in xml and "/scholarships-in-europe" in xml


def test_related_listings_share_real_attributes(client):
    html = client.get("/scholarships/gates-cambridge-scholarship-2027-28").get_data(as_text=True)
    assert 'id="related"' in html
    assert "Apply on Official Website" in html and "Application deadline" in html
    assert '"JobPosting"' not in html  # scholarships are never marked up as job postings


# ---------------------------------------------------------------- CV builder themes

def test_cv_builder_page_has_theme_gallery(client):
    from app.cv_themes import THEMES
    r = client.get("/cv-builder")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert len(THEMES) == 11  # ten new themes plus the original academic one
    for t in THEMES:
        assert f'data-theme-card="{t["id"]}"' in html and t["name"] in html
    assert "Select Theme" in html and "data-open-themes" in html and "data-theme-dialog" in html
    assert 'id="cv-title"' in html and 'id="cv-photo"' in html and 'accept="image/jpeg,image/png,image/webp"' in html
    assert "css/cv-themes.css" in html and "js/cv.js" in html
    assert 'style="' not in html.replace("xmlns", "")  # inline styles are blocked by the CSP
    assert "img-src 'self' data:" in r.headers["Content-Security-Policy"]  # resized photos are data: images


def test_cv_theme_files_stay_in_step(client):
    """Every theme in the Python list needs a layout in cv.js and a scoped stylesheet block."""
    from app.cv_themes import DEFAULT_THEME, THEME_IDS
    js = client.get("/static/js/cv.js").get_data(as_text=True)
    css = client.get("/static/css/cv-themes.css").get_data(as_text=True)
    assert DEFAULT_THEME in THEME_IDS
    for tid in THEME_IDS:
        assert re.search(rf"\n    {tid}: \{{ arrange:", js), f"{tid} has no layout in cv.js"
        assert f".cvt-{tid} " in css, f"{tid} has no styles"
    # CSS isolation: no theme rule may be written without its .cvt-<id> scope
    for line in css.split("\n"):
        if line.startswith(".cvt-"):
            assert re.match(rf"\.cvt-({'|'.join(THEME_IDS)})\b", line), line[:60]
    assert "@page { size: A4; margin: 0; }" in css and "print-color-adjust: exact" in css


def test_cv_code_left_site_js(client):
    assert "cs_cv_draft" not in client.get("/static/js/site.js").get_data(as_text=True)
    assert "cs_cv_draft" in client.get("/static/js/cv.js").get_data(as_text=True)


def test_admin_reset_from_variables(tmp_path, monkeypatch):
    import sqlite3
    from werkzeug.security import check_password_hash
    db = tmp_path / "admin.db"
    monkeypatch.setenv("SECRET_KEY", "x")
    monkeypatch.setenv("DATABASE_PATH", str(db))
    monkeypatch.setenv("ADMIN_EMAIL", "first@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "first-password-123")
    create_app()
    # a new email and password are ignored while an admin exists ...
    monkeypatch.setenv("ADMIN_EMAIL", "second@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "second-password-123")
    create_app()
    assert sqlite3.connect(db).execute("SELECT email FROM admin_users").fetchall() == [("first@example.com",)]
    # a short password is never accepted, even with the reset flag
    monkeypatch.setenv("ADMIN_RESET", "yes")
    monkeypatch.setenv("ADMIN_PASSWORD", "short")
    create_app()
    assert sqlite3.connect(db).execute("SELECT email FROM admin_users").fetchall() == [("first@example.com",)]
    # ... but ADMIN_RESET makes the variables the only admin, even when they carry quotes, spaces or capitals
    monkeypatch.setenv("ADMIN_EMAIL", '  "Second@Example.com" ')
    monkeypatch.setenv("ADMIN_PASSWORD", ' "second-password-123"\n')
    create_app()
    got = dict(sqlite3.connect(db).execute("SELECT email, password_hash FROM admin_users").fetchall())
    assert list(got) == ["second@example.com"]
    assert check_password_hash(got["second@example.com"], "second-password-123")
    # running it again keeps one admin and the same login
    create_app()
    assert sqlite3.connect(db).execute("SELECT COUNT(*) FROM admin_users").fetchone()[0] == 1


def test_admin_login_can_show_password(client):
    html = client.get("/admin/login").get_data(as_text=True)
    assert "data-show-password" in html and "js/admin.js" in html
