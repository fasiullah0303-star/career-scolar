"""Phase A: closed pages are kept (recurring ones stay indexable) and JobPosting is only for genuine vacancies."""
import json
import re
from datetime import timedelta

from app import public as P
from app.db import execute, query
from app.utils import iso_utc, utcnow
from tests import google_guard as GG
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

GENUINE = ["assistant-professor-finance-tenure-track", "lee-kuan-yew-postdoctoral-fellowship-lky-pdf",
           "postdoctoral-researcher-in-condensed-matter-theory-argonne-national-la"]


def ld_types(html):
    out = []
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        data = json.loads(block)
        for node in data.get("@graph", [data]):
            out.append(node)
    return out


def jobposting(html):
    return [n for n in ld_types(html) if n.get("@type") == "JobPosting"]


def robots_of(html):
    m = re.search(r'<meta name="robots" content="([^"]+)"', html)
    return m.group(1) if m else ""


def close_listing(app, slug, recurring=0, note="", source="manual", verification="verified"):
    with app.app_context():
        base = query("SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1", one=True)
        d = {c: base[c] for c in base.keys() if c != "id"}
        closed = utcnow() - timedelta(days=5)
        d.update(slug=slug, dedupe_key=slug, title=f"Example Closed Programme {slug}", source_type=source, verification_status=verification,
                 deadline_date=closed.date().isoformat(), deadline_time="", deadline_tz="",
                 deadline_utc=closed.strftime("%Y-%m-%dT%H:%M:%SZ"), recurring=recurring, next_cycle_note=note,
                 meta_title="", meta_description="")
        execute(f"INSERT INTO opportunities ({','.join(d)}) VALUES ({','.join('?' * len(d))})", list(d.values()))


def sitemap_urls(client):
    return set(re.findall(r"<loc>https://example\.org(/[^<]*)</loc>", client.get("/sitemap.xml").get_data(as_text=True)))


# ---------------------------------------------------------------- closed pages

def test_a_closed_one_off_listing_stays_online_but_noindexed_and_out_of_the_sitemap(app, client):
    close_listing(app, "closed-one-off")
    r = client.get("/scholarships/closed-one-off")
    assert r.status_code == 200
    assert "noindex" in robots_of(r.get_data(as_text=True))
    assert "This opportunity has closed" in r.get_data(as_text=True)
    assert "/scholarships/closed-one-off" not in sitemap_urls(client)


def test_a_closed_recurring_programme_stays_indexable_with_a_next_call_note(app, client):
    note = "This scholarship usually opens again in August."
    close_listing(app, "closed-every-year", recurring=1, note=note)
    r = client.get("/scholarships/closed-every-year")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "noindex" not in robots_of(html)
    assert "This call has closed. " + note in html and "This opportunity has closed" not in html
    desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
    assert "has closed" in desc and "usually opens again in August" in desc
    assert "/scholarships/closed-every-year" in sitemap_urls(client)
    assert not jobposting(html) and 'rel="canonical"' in html


def test_a_closed_recurring_programme_without_a_note_says_to_check_the_official_page(app, client):
    close_listing(app, "closed-every-year-2", recurring=1)
    html = client.get("/scholarships/closed-every-year-2").get_data(as_text=True)
    assert "check the official page for the next call" in html.lower()


def test_unchecked_imports_stay_out_of_the_sitemap_even_when_recurring(app, client):
    close_listing(app, "closed-import", recurring=1, source="import", verification="awaiting")
    assert "/scholarships/closed-import" not in sitemap_urls(client)
    assert "noindex" in robots_of(client.get("/scholarships/closed-import").get_data(as_text=True))


def test_closed_listings_never_appear_in_open_lists_or_counts(app, client):
    close_listing(app, "closed-every-year-3", recurring=1)
    assert "closed-every-year-3" not in client.get("/scholarships").get_data(as_text=True)
    assert "closed-every-year-3" not in client.get("/deadlines").get_data(as_text=True)


def test_admin_form_saves_recurring_and_note():
    from werkzeug.datastructures import MultiDict
    from app.admin import _form_to_data
    data, _errors = _form_to_data(MultiDict({"recurring": "1", "next_cycle_note": " Opens every August. "}), "scholarship")
    assert data["recurring"] == 1 and data["next_cycle_note"] == "Opens every August."
    data, _errors = _form_to_data(MultiDict({}), "scholarship")
    assert data["recurring"] == 0 and data["next_cycle_note"] == ""


# ---------------------------------------------------------------- JobPosting

def test_genuine_vacancies_keep_their_jobposting_with_only_real_values(client):
    for slug in GENUINE:
        html = client.get("/jobs/" + slug).get_data(as_text=True)
        posts = jobposting(html)
        assert len(posts) == 1, slug
        p = posts[0]
        assert p["datePosted"] and p["validThrough"] and p["hiringOrganization"]["name"]
        addr = p["jobLocation"]["address"]
        assert addr["addressCountry"] and addr.get("addressLocality", "x") != ""   # never an empty locality


def test_student_programmes_and_internships_never_get_jobposting(app, client):
    with app.app_context():
        rows = query("SELECT slug FROM opportunities WHERE kind = 'job' AND job_category = 'internship' AND status = 'published'")
    assert len(rows) >= 30
    for r in rows:
        assert not jobposting(client.get("/jobs/" + r["slug"]).get_data(as_text=True)), r["slug"]


def test_the_jobposting_helper_demands_every_condition(app):
    base = {"kind": "job", "job_category": "postdoc", "state": "open", "verification_status": "verified", "published_date": "2026-11-01",
            "deadline_utc": "2027-01-10T23:59:00Z", "country_code": "DE", "city": "", "title": "T", "overview": "O", "summary": "S",
            "organization": "Org", "employment_types": ",full_time,"}
    assert P._job_posting(base)["employmentType"] == ["FULL_TIME"]
    assert "addressLocality" not in P._job_posting(base)["jobLocation"]["address"]
    for key, value in (("kind", "scholarship"), ("job_category", "internship"), ("state", "closed"), ("verification_status", "awaiting"),
                       ("published_date", None), ("deadline_utc", None), ("country_code", None)):
        assert P._job_posting({**base, key: value}) is None, key


def test_posting_count_on_the_seed_is_ten(app, client):
    # Counted over the launch seed (the first 171 entries). Listings added later are checked by their own batch render checks.
    import json
    from app import bootstrap as B
    launch = {x["slug"] for x in json.loads((B.SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))[:171]}
    with app.app_context():
        rows = query("SELECT slug FROM opportunities WHERE kind = 'job' AND status = 'published'")
    n = sum(1 for r in rows if r["slug"] in launch and jobposting(client.get("/jobs/" + r["slug"]).get_data(as_text=True)))
    assert n == 10


# ---------------------------------------------------------------- Google integrations stay untouched

def test_google_tags_are_identical_on_closed_and_recurring_pages(app, client):
    close_listing(app, "closed-google-check", recurring=1, note="Opens every year.")
    close_listing(app, "closed-google-check-2")
    reference = GG.fingerprint(client.get("/scholarships/gates-cambridge-scholarship-2027-28").get_data(as_text=True))
    for slug in ("closed-google-check", "closed-google-check-2"):
        r = client.get("/scholarships/" + slug)
        fp = GG.fingerprint(r.get_data(as_text=True), r.headers.get("Content-Security-Policy", ""))
        assert fp["gtm_loader"] == reference["gtm_loader"] and fp["gtm_noscript"] == reference["gtm_noscript"]
        assert fp["meta_google"] == reference["meta_google"] and fp["ids"] == reference["ids"] == {"GTM-PD6ZQF8P": 1, "ca-pub-6620264685340583": 1}
