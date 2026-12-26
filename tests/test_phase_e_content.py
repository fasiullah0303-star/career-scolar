"""Phase E: new guides built on facts the listings state, and plain editorial rules about updates, labels and corrections."""
import json
import re

from app import bootstrap as B
from tests import google_guard as GG
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

GUIDES = json.loads((B.SEED_DIR / "guides.json").read_text(encoding="utf-8"))
SEED = {x["slug"]: x for x in json.loads((B.SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))}
BASE = json.loads(GG.BASELINE.read_text(encoding="utf-8"))
NEW = ["how-to-apply-for-scholarships-abroad-step-by-step", "scholarships-without-ielts-what-no-ielts-really-means",
       "how-to-find-scholarships-a-method-that-starts-from-official-sources",
       "summer-research-internships-abroad-timeline-for-international-students",
       "admission-offers-and-scholarship-deadlines-how-they-fit-together", "scholarships-after-intermediate-fsc-a-levels-or-class-12"]
MONTHS = "January February March April May June July August September October November December".split()


def guide(slug):
    return next(g for g in GUIDES if g["slug"] == slug)


def test_the_new_guides_are_in_the_seed_and_unique():
    slugs = [g["slug"] for g in GUIDES]
    assert len(slugs) == len(set(slugs)) == 33 and set(NEW) <= set(slugs)
    assert len({g["title"] for g in GUIDES}) == 33
    for s in NEW:
        g = guide(s)
        assert g["published_at"].startswith("2026-12-07") and g["author_note"]
        assert 60 <= len(g["meta_description"]) <= 155 and 40 <= len(g["summary"]) <= 260
        assert len(g["title"]) <= 80


def test_every_internal_link_in_the_new_guides_opens(client):
    """What a reader can click must open. A listing whose call has closed and left the site is shown as plain text
    (O.link_only_live_listings), so the check reads each guide page as it is built, not the stored text."""
    import html as htmllib
    seen = set()
    for s in NEW:
        page = client.get(f"/guides/{s}")
        assert page.status_code == 200, s
        article = re.search(r'<div class="prose" data-article>(.*?)</div>', page.get_data(as_text=True), re.S).group(1)
        for path in re.findall(r'href="(/[^"]*)"', article):
            path = htmllib.unescape(path)
            if path not in seen:
                seen.add(path)
                assert client.get(path).status_code == 200, (s, path)
    assert len(seen) >= 30


def test_dates_in_the_summer_guide_are_the_listing_deadlines():
    body = guide("summer-research-internships-abroad-timeline-for-international-students")["body"]
    checked = 0
    for line in body.splitlines():
        m = re.search(r": (\d{1,2}) (%s) (\d{4})\." % "|".join(MONTHS), line)
        slugs = re.findall(r"\]\(/(?:jobs|internships)/([^)]+)\)", line)
        if m and slugs:
            iso = f"{m.group(3)}-{MONTHS.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}"
            for slug in slugs:                      # a line may name several programmes that share one date
                assert SEED[slug]["deadline_date"] == iso, (slug, line)
                checked += 1
    # Purdue, ETH and UTRIP are no longer linked (their listings have closed and the site hides closed pages), so the
    # guide states their dates in plain text; those dates must still be the listings' deadlines.
    for slug, spoken, iso in (
            ("purdue-summer-undergraduate-research-fellowship-surf-2027", "Purdue Summer Undergraduate Research Fellowship: 15 December 2026", "2026-12-15"),
            ("eth-zurich-student-summer-research-fellowship-2027", "ETH Zurich Student Summer Research Fellowship: 16 December 2026", "2026-12-16"),
            ("utrip-university-of-tokyo-research-internship-program-2027", "UTRIP, University of Tokyo: 25 December 2026 (closed for this cycle)", "2026-12-25")):
        assert spoken in body and f"/jobs/{slug}" not in body and f"/internships/{slug}" not in body
        assert SEED[slug]["deadline_date"] == iso
    assert checked == 11


def test_the_examples_in_the_other_guides_match_the_listings():
    nl = guide("how-to-find-scholarships-a-method-that-starts-from-official-sources")["body"]
    for slug, date, spoken in (("nl-scholarship-at-radboud-university-2027-28", "2027-01-31", "Radboud University closes on 31 January 2027"),
                               ("nl-scholarship-at-the-university-of-groningen-2027-28", "2027-02-01", "Groningen on 1 February"),
                               ("nl-scholarship-at-utrecht-university-master-s-2027", "2027-02-01", "Utrecht University on 1 February"),
                               ("nl-scholarship-at-the-university-of-twente-2027-28", "2027-04-01", "Twente on 1 April"),
                               ("nl-scholarship-at-wageningen-university-and-research-2027", "2027-05-01", "Research on 1 May")):
        assert SEED[slug]["deadline_date"] == date and spoken in nl, slug
    assert "€5,000 for the first year" in SEED["nl-scholarship-at-the-university-of-twente-2027-28"]["funding_coverage"] or \
        "5,000" in SEED["nl-scholarship-at-the-university-of-twente-2027-28"]["summary"]
    after = guide("scholarships-after-intermediate-fsc-a-levels-or-class-12")["body"]
    # The guide quotes the launch seed (the first 171 entries); listings added later do not change that count.
    scholarships = [x for x in list(SEED.values())[:171] if x["kind"] == "scholarship"]
    undergrad = [x for x in scholarships if {"undergrad", "bs"} & set(x.get("education_levels") or [])]
    assert (len(undergrad), len(scholarships)) == (7, 74) and "seven of the first 74 scholarships" in after
    assert SEED["mit-undergraduate-financial-aid-regular-action-2027"]["deadline_date"] == "2027-01-04"


def test_language_examples_quote_the_listings():
    body = guide("scholarships-without-ielts-what-no-ielts-really-means")["body"]
    for slug in re.findall(r"\]\(/(?:jobs|scholarships)/([^)]+)\)", body):
        assert slug in SEED, slug
    assert "not required for the Research Internship" in SEED["oist-research-internship-fall-2027-round"]["language_details"]
    assert "Medium of Instruction Certificate" in SEED["tsinghua-university-global-research-program-2027"]["language_details"]
    assert "past 8 years" in SEED["utrip-university-of-tokyo-research-internship-program-2027"]["language_details"]
    assert "Ireland, New Zealand, UK or USA" in SEED["the-master-mind-scholarship-2027-2028"]["language_details"]


def test_no_guide_promises_a_result():
    for s in NEW:
        text = guide(s)["body"].lower()
        assert not re.search(r"\byou will (win|get|receive) (a|the) scholarship\b|guaranteed (admission|scholarship)\b(?! results)", text), s


def test_new_guides_render_with_article_and_breadcrumb_data_and_google_tags(client):
    want = {k: v for k, v in BASE["default"]["/guides/scholarship-document-checklist"][1].items() if k != "google_hosts"}
    for s in NEW:
        r = client.get(f"/guides/{s}")
        assert r.status_code == 200
        page = r.get_data(as_text=True)
        kinds = [n["@type"] for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S) for n in json.loads(b)["@graph"]]
        assert kinds.count("Article") == 1 and kinds.count("BreadcrumbList") == 1, s
        fp = GG.fingerprint(page, r.headers.get("Content-Security-Policy", ""))
        fp.pop("google_hosts")
        assert fp == want, s
        assert f"/guides/{s}" in re.findall(r"<loc>https://example\.org(/[^<]*)</loc>", client.get("/sitemap.xml").get_data(as_text=True))


def test_editorial_page_states_the_update_label_and_correction_rules(client):
    page = client.get("/editorial").get_data(as_text=True)
    for text in ("Last updated: 26 December 2026", "How often listings are checked", "We do not claim that every open listing is re-checked every day",
                 "A listing stays online after its deadline", "We do not guess the date of the next call",
                 "only when its official source says so", "never infer it", "not recorded", "Corrections log",
                 "Nothing has been corrected since this log started on 7 December 2026"):
        assert text in page, text
    xml = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/editorial</loc><lastmod>2026-12-26</lastmod>" in xml


def test_google_tags_unchanged_on_the_editorial_page_and_ads_txt(client):
    r = client.get("/editorial")
    fp = GG.fingerprint(r.get_data(as_text=True), r.headers.get("Content-Security-Policy", ""))
    base = BASE["default"]["/about"][1]
    assert {k: v for k, v in fp.items() if k != "google_hosts"} == {k: v for k, v in base.items() if k != "google_hosts"}
    assert client.get("/ads.txt").status_code == 404
