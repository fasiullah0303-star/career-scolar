"""Search-engine basics: title length, and unchecked imported listings kept out of search results."""
import html
import re

import pytest

from app import autoimport as AI
from app.db import execute, query
from app.public import TITLE_MAX, fit_title
from tests.test_app import app, client, csrf_from, login  # noqa: F401  (shared fixtures and helpers)

SLUG = "gates-cambridge-scholarship-2027-28"
PATH = f"/scholarships/{SLUG}"


def robots_of(html):
    m = re.search(r'<meta name="robots" content="([^"]+)"', html)
    return m.group(1) if m else ""


def sitemap_paths(client):
    return re.findall(r"<loc>https://example\.org(/[^<]*)</loc>", client.get("/sitemap.xml").get_data(as_text=True))


def mark_import(app, status="awaiting"):
    with app.app_context():
        execute("UPDATE opportunities SET source_type = 'import', verification_status = ? WHERE slug = ?", (status, SLUG))


def test_fit_title_keeps_short_titles_untouched():
    assert fit_title("Scholarships | Scholar Career") == "Scholarships | Scholar Career"


def test_fit_title_swaps_a_long_organisation_for_the_site_name():
    t = fit_title("Gates Cambridge Scholarship 2027–28 | Gates Cambridge Trust, University of Cambridge")
    assert t == "Gates Cambridge Scholarship 2027–28 | Scholar Career"


def test_fit_title_drops_the_tail_when_the_name_alone_is_long():
    head = "Scholarships and university jobs in United Kingdom (10 open)"
    t = fit_title(head + " | Scholar Career")
    assert t == head and len(t) <= TITLE_MAX


def test_fit_title_drops_a_long_bracket_before_cutting_words():
    t = fit_title("CERN Summer Student Programme 2027 (Member and Non-Member State) | CERN")
    assert t == "CERN Summer Student Programme 2027 | Scholar Career"


def test_fit_title_cuts_a_very_long_name_at_a_word():
    t = fit_title("A very long scholarship name that goes on and on and on and on and on and on for ever | Org")
    assert len(t) <= TITLE_MAX and t.endswith("…") and " " not in t[-3:]


def test_generated_titles_fit_on_every_sitemap_page(client):
    too_long = {}
    for path in sitemap_paths(client):
        title = html.unescape(re.search(r"<title>(.*?)</title>", client.get(path).get_data(as_text=True), re.S).group(1).strip())
        if len(title) > TITLE_MAX:
            too_long[path] = title
    assert not too_long, too_long


def test_checked_listing_is_indexable_and_in_the_sitemap(client):
    assert "noindex" not in robots_of(client.get(PATH).get_data(as_text=True))
    assert PATH in sitemap_paths(client)


def test_unchecked_imported_listing_is_kept_out_of_search_results_but_still_opens(app, client):
    mark_import(app)
    r = client.get(PATH)
    assert r.status_code == 200
    assert "noindex" in robots_of(r.get_data(as_text=True))
    assert PATH not in sitemap_paths(client)


def test_listing_joins_search_results_once_it_is_checked(app, client):
    mark_import(app, "verified")
    assert "noindex" not in robots_of(client.get(PATH).get_data(as_text=True))
    assert PATH in sitemap_paths(client)


def test_by_hand_listing_is_not_hidden_even_if_unchecked(app, client):
    with app.app_context():
        execute("UPDATE opportunities SET source_type = 'manual', verification_status = 'awaiting' WHERE slug = ?", (SLUG,))
    assert "noindex" not in robots_of(client.get(PATH).get_data(as_text=True))
    assert PATH in sitemap_paths(client)


def test_owner_can_let_unchecked_imports_be_listed(app, client):
    mark_import(app)
    with app.app_context():
        AI.put_setting("import_index_unchecked", "yes")
    assert "noindex" not in robots_of(client.get(PATH).get_data(as_text=True))
    assert PATH in sitemap_paths(client)


def test_admin_switch_is_saved(app, client):
    login(client)
    page = client.get("/admin/automation").get_data(as_text=True)
    assert 'name="import_index_unchecked"' in page and "only after I check them" in page
    data = {"_csrf": csrf_from(page), "import_enabled": "yes", "import_publish": "yes", "import_feeds": "", "import_google_queries": "",
            "expire_delete_days": "7", "expire_scope": "imported", "import_keep_days": "45", "ai_write_enabled": "yes",
            "ai_write_per_run": "10", "weekly_digest": "yes", "import_index_unchecked": "yes"}
    assert client.post("/admin/automation", data=data).status_code == 302
    with app.app_context():
        assert AI.setting("import_index_unchecked") == "yes"
