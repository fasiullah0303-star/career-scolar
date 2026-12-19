"""Job and research-internship topic pages: right listings, indexed only with enough of them, linked from the listings."""
import re

from app import growth as GR
from app.db import execute, query
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

PAGES = {
    "lecturer-and-faculty-jobs": "faculty", "postdoc-and-research-positions": "postdoc",
    "research-assistant-and-associate-jobs": None, "university-administrative-jobs": "administration", "summer-research-programs": "internship",
}


def sitemap(client):
    return set(re.findall(r"<loc>https://example\.org(/[^<]*)</loc>", client.get("/sitemap.xml").get_data(as_text=True)))


def listing_paths(page):
    return re.findall(r'<h3><a href="(/(?:jobs|internships)/[^"]+)"', page)


def robots(page):
    m = re.search(r'<meta name="robots" content="([^"]+)"', page)
    return m.group(1) if m else ""


def test_each_topic_page_is_indexable_and_in_the_sitemap(client):
    urls = sitemap(client)
    for slug in PAGES:
        page = client.get("/" + slug).get_data(as_text=True)
        assert "noindex" not in robots(page), slug
        assert "/" + slug in urls, slug
        assert len(re.findall(r"<h1[ >]", page)) == 1 and "Common questions" in page, slug


def test_each_page_lists_only_listings_that_belong_on_it(app, client):
    with app.app_context():
        category = {r["slug"]: r["job_category"] for r in query("SELECT slug, job_category FROM opportunities WHERE kind = 'job'")}
        title = {r["slug"]: r["title"].lower() for r in query("SELECT slug, title FROM opportunities WHERE kind = 'job'")}
    for slug, want in PAGES.items():
        paths = listing_paths(client.get("/" + slug).get_data(as_text=True))
        assert paths, slug
        for path in paths:
            s = path.rsplit("/", 1)[1]
            if slug == "research-assistant-and-associate-jobs":
                assert category[s] != "internship" and any(t in title[s] for t in ("research assistant", "research associate", "research officer")), s
            else:
                assert category[s] == want, (slug, s)


def test_no_scholarship_and_no_internship_on_the_job_pages(client):
    for slug in ("lecturer-and-faculty-jobs", "postdoc-and-research-positions", "research-assistant-and-associate-jobs", "university-administrative-jobs"):
        page = client.get("/" + slug).get_data(as_text=True)
        assert "/scholarships/" not in " ".join(listing_paths(page))
        assert "Research internship" not in " ".join(re.findall(r'class="opp-kind">([^<]*)<', page))


def test_structured_data_of_a_topic_page_lists_only_job_pages(client):
    page = client.get("/lecturer-and-faculty-jobs").get_data(as_text=True)
    block = re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S).group(1)
    urls = re.findall(r'"url": "(https://example\.org/[^"]+)"', block)
    assert any(("/jobs/" in u or "/internships/" in u) for u in urls) and not any("/scholarships/" in u for u in urls)
    assert '"@type": "FAQPage"' in block and '"@type": "CollectionPage"' in block and "JobPosting" not in block


def test_a_page_with_too_few_open_listings_is_kept_out_of_search_and_the_sitemap(app, client):
    with app.app_context():
        execute("UPDATE opportunities SET status = 'pending' WHERE job_category = 'administration'")
    page = client.get("/university-administrative-jobs").get_data(as_text=True)
    assert client.get("/university-administrative-jobs").status_code == 200
    assert "noindex" in robots(page) and "/university-administrative-jobs" not in sitemap(client)
    assert 'href="/jobs"' in page and "All university jobs" in page          # the empty state points at the jobs hub
    assert "/university-administrative-jobs" not in client.get("/llms.txt").get_data(as_text=True)


def test_a_job_links_to_its_topic_page_and_a_scholarship_does_not(app, client):
    with app.app_context():
        job = query("SELECT slug FROM opportunities WHERE job_category = 'faculty' AND status = 'published' LIMIT 1", one=True)["slug"]
        schol = query("SELECT slug FROM opportunities WHERE kind = 'scholarship' AND status = 'published' LIMIT 1", one=True)["slug"]
    assert 'href="/lecturer-and-faculty-jobs"' in client.get(f"/jobs/{job}").get_data(as_text=True)
    page = client.get(f"/scholarships/{schol}").get_data(as_text=True)
    assert not any(f'href="/{s}"' in page.split('class="hub-links"')[-1].split("</section>")[0] for s in PAGES)


def test_the_new_pages_are_named_in_llms_txt_and_the_explore_chips(client):
    text = client.get("/llms.txt").get_data(as_text=True)
    chips = client.get("/fully-funded-scholarships").get_data(as_text=True)
    for slug in PAGES:
        assert f"https://example.org/{slug})" in text, slug
        assert f'href="/{slug}"' in chips, slug


def test_every_page_guide_exists():
    import json
    from app import bootstrap
    guides = {g["slug"] for g in json.loads((bootstrap.SEED_DIR / "guides.json").read_text(encoding="utf-8"))}
    for slug, spec in GR.LANDINGS.items():
        for g in spec.get("guides", []):
            assert g in guides, (slug, g)
