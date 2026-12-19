"""Phase 3 (the parts that need no new facts): deadline tabs by type, All-subjects badge, one clear level filter."""
import pytest
from werkzeug.datastructures import MultiDict

from app import create_app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "t")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    a = create_app({"TESTING": True})
    a.test_cli_runner().invoke(args=["seed"])
    return a.test_client()


def test_deadline_tabs_filter_by_type_and_filtered_views_are_noindex(client):
    all_ = client.get("/deadlines").get_data(as_text=True)
    sch = client.get("/deadlines?kind=scholarship").get_data(as_text=True)
    job = client.get("/deadlines?kind=job").get_data(as_text=True)
    assert "Filter by type" in all_ and "/scholarships/" in sch
    assert "/scholarships/" not in job.split("Jump to month", 1)[1]
    assert "noindex" in sch and "noindex" not in all_
    assert client.get("/deadlines?kind=bogus").status_code == 200


def test_all_subjects_badge_and_level_legend(client):
    html = client.get("/scholarships?state=all&field=all+subjects").get_data(as_text=True)
    assert "All subjects" in html
    assert "Exact level" not in html and "More specific level" not in html and html.count("<legend>Degree level</legend>") == 1


# ------------------------------------------------------------ jobs and internships
def _apply_pack(client_app):
    from app import bootstrap
    with client_app.app_context():
        bootstrap.apply_listing_corrections()


@pytest.fixture()
def app2(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "t")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    a = create_app({"TESTING": True})
    a.test_cli_runner().invoke(args=["seed"])
    _apply_pack(a)
    return a


def test_phd_positions_have_their_own_category(app2):
    c = app2.test_client()
    html = c.get("/jobs?category=phd").get_data(as_text=True)
    assert "Doctoral (PhD) positions" in html and "PhD" in html
    assert 'value="phd"' in c.get("/jobs").get_data(as_text=True)


def test_work_mode_filter_and_old_remote_link(app2):
    c = app2.test_client()
    html = c.get("/jobs").get_data(as_text=True)
    assert "<legend>Work mode</legend>" in html and 'name="remote"' not in html
    for u in ("/jobs?mode=remote", "/jobs?mode=onsite", "/jobs?remote=1"):
        assert c.get(u).status_code == 200


def test_one_employer_does_not_fill_the_first_page(app2):
    from app import opportunities as O
    with app2.app_context():
        items, total, _ = O.search("job", MultiDict(), 1,
                                   extra=[("COALESCE(job_category, '') != 'internship'", [])])
    orgs = [o["organization"] for o in items]
    assert max(orgs.count(x) for x in set(orgs)) <= O.EMPLOYER_CAP


def test_internships_live_under_internships_with_redirects(app2):
    c = app2.test_client()
    assert c.get("/internships").status_code == 200
    r = c.get("/research-internships?country=DE")
    assert r.status_code == 301 and r.headers["Location"].startswith("/internships")
    from app import opportunities as O
    with app2.app_context():
        from app.db import query
        row = query("SELECT slug FROM opportunities WHERE kind='job' AND job_category='internship' AND status='published' LIMIT 1", one=True)
        job = query("SELECT slug FROM opportunities WHERE kind='job' AND job_category!='internship' AND status='published' LIMIT 1", one=True)
    r = c.get(f"/jobs/{row['slug']}")
    assert r.status_code == 301 and r.headers["Location"] == f"/internships/{row['slug']}"
    page = c.get(f"/internships/{row['slug']}")
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert f'href="https://example.org/internships/{row["slug"]}"' in html      # canonical
    assert 'href="/internships"' in html                                        # breadcrumb
    r = c.get(f"/internships/{job['slug']}")
    assert r.status_code == 301 and r.headers["Location"] == f"/jobs/{job['slug']}"
    assert "/internships/" + row["slug"] in c.get("/sitemap.xml").get_data(as_text=True) or "/internships" in c.get("/sitemap.xml").get_data(as_text=True)


def test_home_first_twelve_mix_all_three_types(app2):
    html = app2.test_client().get("/").get_data(as_text=True)
    first = html.split('data-cards', 1)[1][:80000]
    assert "/scholarships/" in first and "/jobs/" in first and "/internships/" in first


def test_live_filter_script_is_loaded_and_has_a_no_script_fallback(app2):
    html = app2.test_client().get("/scholarships").get_data(as_text=True)
    assert "js/live-filters.js" in html and "Show results" in html
