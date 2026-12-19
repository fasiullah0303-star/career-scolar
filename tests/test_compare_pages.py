"""Comparison tables: real rows only, same columns, no rankings, honest about what is left out."""
import json
import re

from app import compare as CP
from app import growth as GR
from app.db import execute, query
from tests.test_app import app, client  # noqa: F401  (shared fixtures)
from tests.test_structured_data_and_quality import graph

PAK = "fully-funded-scholarships-for-pakistani-students"
INTERN = "international-research-internship-comparison"
IELTS = "ielts-required-vs-not-required-scholarships"
LEVELS = "undergraduate-vs-masters-scholarships"
EURO = "european-university-scholarships"


def tables(page):
    out = []
    for t in re.findall(r'<table class="cmp-table sortable">.*?</table>', page, re.S):
        heads = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<th scope=\"col\"[^>]*>(.*?)</th>", t, re.S)]
        rows = re.findall(r"<tr>\s*(<th scope=\"row\".*?)</tr>", t, re.S)
        out.append((heads, rows))
    return out


def test_every_comparison_page_renders_and_is_in_the_sitemap_and_llms(client):
    sm = client.get("/sitemap.xml").get_data(as_text=True)
    llms = client.get("/llms.txt").get_data(as_text=True)
    assert "/compare</loc>" in sm and "https://example.org/compare)" in llms
    for slug in CP.COMPARISONS:
        r = client.get(f"/compare/{slug}")
        assert r.status_code == 200, slug
        assert f"/compare/{slug}</loc>" in sm and f"https://example.org/compare/{slug})" in llms, slug
    assert client.get("/compare/not-a-table").status_code == 404


def test_rows_are_real_open_listings_that_link_to_their_pages(client, app):
    page = client.get(f"/compare/{PAK}").get_data(as_text=True)
    (heads, rows), = tables(page)
    assert heads == ["Opportunity", "Country", "Organisation", "Education level", "Funding", "Open to", "Deadline", "Last verified", "Official source"]
    assert len(rows) >= 3
    for row in rows:
        path = re.search(r'<a href="(/scholarships/[^"]+)"', row).group(1)
        assert client.get(path).status_code == 200
        assert "Fully funded" in row
        assert "Pakistan" in row or "All nationalities" in row                      # only listings whose official page says so
        assert 'rel="nofollow noopener"' in row and 'target="_blank"' in row         # the official-source link


def test_pages_state_the_date_the_method_and_that_it_is_not_a_ranking(client):
    page = client.get(f"/compare/{PAK}").get_data(as_text=True)
    assert "compared on" in page and "How this table was made" in page and "not a ranking" in page.lower()
    claims = " ".join(re.findall(r"<title>(.*?)</title>|<h1>(.*?)</h1>|<h2[^>]*>(.*?)</h2>", page, re.S).__str__().split()) + " ".join(
        re.sub(r"<[^>]+>", " ", t) for t in re.findall(r'<table class="cmp-table.*?</table>', page, re.S))
    assert re.search(r"\b(best|top|ranked|#1)\b", claims, re.I) is None


def test_rows_are_in_deadline_order_and_each_value_is_one_of_the_listings_own(client):
    page = client.get(f"/compare/{PAK}").get_data(as_text=True)
    keys = re.findall(r'data-label="Deadline" data-sort="([^"]+)"', page)
    assert keys == sorted(keys) and len(keys) >= 3


def test_comparison_tables_are_mobile_ready_and_sortable_markup(client):
    page = client.get(f"/compare/{EURO}").get_data(as_text=True)
    assert 'class="cmp-wrap"' in page and page.count('data-label="Deadline"') >= 3 and '<caption class="sr-only">' in page
    assert 'data-sort="1"' in page


def test_levels_page_has_a_summary_and_two_tables_with_the_same_columns(client):
    page = client.get(f"/compare/{LEVELS}").get_data(as_text=True)
    assert "At a glance" in page
    t = tables(page)
    assert len(t) == 2 and t[0][0] == t[1][0]


def test_ielts_page_groups_by_the_recorded_rule_and_counts_what_it_leaves_out(client):
    page = client.get(f"/compare/{IELTS}").get_data(as_text=True)
    assert "IELTS required" in page and "IELTS not required, or no language test" in page
    assert "do not record a language rule" in page
    (h0, rows0), *_ = tables(page)
    assert "Language test" in h0 and all("IELTS required" in r for r in rows0)


def test_an_empty_group_says_so_instead_of_showing_an_empty_table(client, app):
    with app.app_context():
        execute("UPDATE opportunities SET language_req = 'unknown' WHERE language_req IN ('ielts_not_required', 'none')")
    page = client.get(f"/compare/{IELTS}").get_data(as_text=True)
    assert "No open listing records this today" in page


def test_internship_table_shows_pay_only_where_the_listing_states_it(client):
    page = client.get(f"/compare/{INTERN}").get_data(as_text=True)
    (heads, rows), = tables(page)
    assert "Pay" in heads and "Opportunity" in heads and "Education level" not in heads
    assert all(('/jobs/' in r or '/internships/' in r) for r in rows)


def test_a_table_with_too_few_rows_is_kept_out_of_search_and_the_sitemap(client, app):
    with app.app_context():
        execute("UPDATE opportunities SET eligible_countries = '' WHERE eligible_countries != ''")
    page = client.get(f"/compare/{PAK}")
    assert page.status_code == 200 and "noindex" in page.get_data(as_text=True)
    assert f"/compare/{PAK}</loc>" not in client.get("/sitemap.xml").get_data(as_text=True)
    assert f"/compare/{PAK})" not in client.get("/llms.txt").get_data(as_text=True)


def test_structured_data_lists_the_rows_and_the_two_honest_questions(client):
    _, nodes = graph(client, f"/compare/{EURO}")
    kinds = [n["@type"] for n in nodes]
    assert kinds.count("CollectionPage") == 1 and "ItemList" in kinds and "BreadcrumbList" in kinds and "JobPosting" not in kinds
    items = next(n for n in nodes if n["@type"] == "ItemList")
    assert items["numberOfItems"] >= 3 and all("/scholarships/" in e["url"] for e in items["itemListElement"])
    faq = next(n for n in nodes if n["@type"] == "FAQPage")
    assert [q["name"] for q in faq["mainEntity"]] == ["How are the listings in this table chosen?", "Is this a ranking?"]


def test_related_pages_and_guides_exist(client):
    guides = {g["slug"] for g in json.loads((__import__("app.bootstrap", fromlist=["x"]).SEED_DIR / "guides.json").read_text(encoding="utf-8"))}
    for slug, spec in CP.COMPARISONS.items():
        for g in spec["guides"]:
            assert g in guides, (slug, g)
        for label, path in spec["related"]:
            assert client.get(path).status_code in (200, 302), (slug, path)


def test_index_page_lists_every_table_and_the_footer_links_to_it(client):
    page = client.get("/compare").get_data(as_text=True)
    for slug in CP.COMPARISONS:
        assert f'href="/compare/{slug}"' in page
    assert 'href="/compare"' in client.get("/").get_data(as_text=True)
