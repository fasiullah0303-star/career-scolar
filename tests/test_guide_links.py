"""Guides must not link to listing pages that do not exist. (A link under the wrong section, such as /jobs/ for an
internship, is redirected by the site, so only the slug is checked.) Only the seed is read, so the test does not depend
on today's date or on which listings have expired."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDES = json.loads((ROOT / "seed" / "guides.json").read_text(encoding="utf-8"))
LISTINGS = {x["slug"]: x for x in json.loads((ROOT / "seed" / "opportunities.json").read_text(encoding="utf-8"))}


def test_every_listing_link_in_a_guide_points_to_a_real_listing():
    problems = []
    for g in GUIDES:
        for sec, slug in re.findall(r"\]\(/(scholarships|jobs|internships)/([a-z0-9-]+)\)", g["body"]):
            if slug not in LISTINGS:
                problems.append((g["slug"], sec, slug))
    assert problems == []
