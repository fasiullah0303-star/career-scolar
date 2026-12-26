"""Each comparison table is linked from the landing pages that cover the same ground, not only from /compare."""
import re

import pytest

from app import compare as CP
from app import create_app
from app import growth as GR


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    assert "added" in app.test_cli_runner().invoke(args=["seed"]).output
    return app


@pytest.fixture()
def client(app):
    return app.test_client()


def test_the_mapping_only_names_real_landing_pages_and_real_tables():
    for landing, tables in CP.RELATED_TO_LANDING.items():
        assert landing in GR.LANDINGS, landing
        assert tables and len(set(tables)) == len(tables)
        for slug in tables:
            assert slug in CP.COMPARISONS, (landing, slug)


def test_every_table_is_linked_from_at_least_one_landing_page():
    linked = {slug for tables in CP.RELATED_TO_LANDING.values() for slug in tables}
    assert linked == set(CP.COMPARISONS), set(CP.COMPARISONS) - linked


def test_landing_pages_show_their_tables_and_the_links_open(app, client):
    shown = 0
    for landing in CP.RELATED_TO_LANDING:
        r = client.get("/" + landing, follow_redirects=False)
        if r.status_code != 200:      # an audience page with too few listings redirects; nothing to check there
            continue
        page = r.get_data(as_text=True)
        with app.app_context():
            expected = CP.related_for_landing(landing)
        for path, title in expected:
            assert f'href="{path}"' in page, (landing, path)
            assert client.get(path).status_code == 200
            shown += 1
        if expected:
            assert 'id="lc-title"' in page
    assert shown >= 5


def test_pages_without_a_table_have_no_empty_section(client):
    page = client.get("/phd-scholarships").get_data(as_text=True)
    assert 'id="lc-title"' not in page
    page = client.get("/opportunities-in/germany").get_data(as_text=True)
    assert 'id="lc-title"' not in page


def test_a_table_that_is_not_indexable_is_not_linked(app, monkeypatch):
    real = CP.build

    def thin(slug):
        page = real(slug)
        if page:
            page = dict(page, n_rows=0)
        return page
    monkeypatch.setattr(CP, "build", thin)
    with app.app_context():
        assert CP.related_for_landing("scholarships-in-europe") == []
