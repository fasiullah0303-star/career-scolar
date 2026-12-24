"""Country pages carry original, checked text (seed/country_guides.json) below the listing cards.

The file is written from each country's official pages. These tests keep it well formed, free of figures that go stale
and of text shared between countries, and check that the page shows it. They do not depend on today's date."""
import html as htmllib
import json
import re
from pathlib import Path

from app import growth as GR
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

ROOT = Path(__file__).resolve().parent.parent
GUIDES = json.loads((ROOT / "seed" / "country_guides.json").read_text(encoding="utf-8"))
SLUGS = ("australia austria belgium canada china denmark finland france germany hong-kong ireland italy japan netherlands "
         "new-zealand norway portugal singapore spain sweden switzerland taiwan united-kingdom united-states").split()
BANNED = ("unlock", "embark", "vibrant", "renowned", "world-class", "prestigious", "cutting-edge", "delve", "tapestry",
          "probably", "perhaps", "most likely", "hidden gem", "dream destination")


def words(g):
    return len(" ".join(" ".join(s["paragraphs"]) for s in g["sections"]).split())


def sentences(g):
    text = " ".join(" ".join(s["paragraphs"]) for s in g["sections"]) + " " + " ".join(f["a"] for f in g["faq"])
    return [s.strip().lower() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) >= 8]


def test_every_country_with_a_page_in_the_sitemap_has_a_guide():
    assert sorted(g["slug"] for g in GUIDES) == sorted(SLUGS)
    for g in GUIDES:
        assert GR.country_from_slug(g["slug"]), g["slug"]


def test_each_guide_has_the_agreed_shape_and_length():
    for g in GUIDES:
        assert len(g["sections"]) == 3 and len(g["faq"]) == 3 and 3 <= len(g["links"]) <= 5, g["slug"]
        assert 330 <= words(g) <= 520, (g["slug"], words(g))
        for s in g["sections"]:
            assert 12 <= len(s["heading"]) <= 80 and 1 <= len(s["paragraphs"]) <= 3, (g["slug"], s["heading"])
        for f in g["faq"]:
            assert f["q"].endswith("?") and 20 <= len(f["a"].split()) <= 90, (g["slug"], f["q"])
        for l in g["links"]:
            assert re.fullmatch(r"https://[^\s]+", l["url"]) and l["label"].strip(), (g["slug"], l)
        assert len({l["url"] for l in g["links"]}) == len(g["links"]), g["slug"]


def test_no_stale_figures_filler_or_personal_wording():
    for g in GUIDES:
        text = " ".join(" ".join(s["paragraphs"]) for s in g["sections"]) + " " + " ".join(f["q"] + " " + f["a"] for f in g["faq"])
        low = text.lower()
        assert not [b for b in BANNED if b in low], (g["slug"], [b for b in BANNED if b in low])
        assert not re.search(r"[€£$¥]\s?\d|\d+\s?(?:euro|euros|dollars|pounds|%|percent)\b|\b\d{1,3}(?:,\d{3})+\b", text), g["slug"]
        assert not re.search(r"[\w.]+@[\w-]+\.[a-z]{2,}", text) and "!" not in text and "—" not in text, g["slug"]
        assert not re.search(r"\b(I|I'm|I've|my|me)\b", text), g["slug"]


def test_no_sentence_is_shared_between_countries():
    seen = {}
    for g in GUIDES:
        for s in sentences(g):
            assert s not in seen or seen[s] == g["slug"], (s, seen.get(s), g["slug"])
            seen[s] = g["slug"]


def test_the_page_shows_the_guide_with_its_official_links_and_questions(client):
    for g in GUIDES:
        page = client.get("/opportunities-in/" + g["slug"]).get_data(as_text=True)
        flat = htmllib.unescape(re.sub(r"<[^>]+>", " ", page))
        assert "what to know before you apply" in flat, g["slug"]
        for s in g["sections"]:
            assert s["heading"] in flat and s["paragraphs"][0][:60] in flat, (g["slug"], s["heading"])
        for l in g["links"]:
            assert f'href="{l["url"]}"' in htmllib.unescape(page), (g["slug"], l["url"])
        for f in g["faq"]:
            assert f["q"] in flat, (g["slug"], f["q"])


def test_a_country_without_a_guide_still_renders(client):
    page = client.get("/opportunities-in/czechia")
    assert page.status_code == 200 and "what to know before you apply" not in page.get_data(as_text=True)
