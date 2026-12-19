"""Phase 3 (the parts that need no new facts): deadline tabs by type, All-subjects badge, one clear level filter."""
import pytest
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
    assert "More specific level (optional)" in html and "Exact level" not in html
