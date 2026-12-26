"""The four research guides link to each other, and every guide link points at a guide that exists."""
import json
import re
from pathlib import Path

SEED = Path(__file__).resolve().parent.parent / "seed" / "guides.json"
PROPOSAL = "writing-a-research-proposal"
RELATED = ["writing-a-statement-of-purpose", "finding-a-phd-supervisor-and-writing-the-first-email",
           "building-a-research-profile-orcid-google-scholar", "choosing-referees-and-reference-letters"]


def _guides():
    return {g["slug"]: g for g in json.loads(SEED.read_text(encoding="utf-8"))}


def test_proposal_guide_links_to_related_guides():
    body = _guides()[PROPOSAL]["body"]
    for slug in RELATED:
        assert f"](/guides/{slug})" in body
    assert "](/phd-scholarships)" in body


def test_three_guides_link_back_to_the_proposal_guide_and_carry_the_old_hash():
    guides = _guides()
    for slug in RELATED[:3]:
        assert f"](/guides/{PROPOSAL})" in guides[slug]["body"]
    for slug in [PROPOSAL] + RELATED[:3]:
        assert re.fullmatch(r"[0-9a-f]{64}", guides[slug]["previous_sha256"])


def test_every_guide_link_in_every_guide_exists():
    guides = _guides()
    for slug, g in guides.items():
        for target in re.findall(r"\]\(/guides/([a-z0-9-]+)\)", g["body"]):
            assert target in guides, f"{slug} links to missing guide {target}"
