"""Writes `eligible_countries` into seed/opportunities.json from eligibility_hand.py, and the evidence table.

Every row must quote words that really occur in the listing; otherwise nothing is written.
Run:  python seo-research/tools/build_eligibility.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "seed" / "opportunities.json"
REPORT = ROOT / "seo-research" / "ELIGIBILITY-EVIDENCE.md"
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT))

import eligibility_hand as H  # noqa: E402
from app import countries as C  # noqa: E402


def main():
    items = json.loads(SEED.read_text(encoding="utf-8"))
    lines = ["# Nationality eligibility: evidence for each listing", "",
             "`eligible_countries` is filled only from words the listing itself states. Empty means *not recorded*, never *not eligible*.",
             "Edit `seo-research/tools/eligibility_hand.py`, run `python seo-research/tools/build_eligibility.py`, and this table is regenerated.", "",
             "| Listing | Status | Eligible | Words in the listing |", "|---|---|---|---|"]
    for x in items:
        x.pop("eligible_countries", None)
    for pos, prefix, codes, quote in H.ROWS:
        x = items[pos]
        if not x["title"].startswith(prefix):
            sys.exit(f"row {pos}: {x['title'][:40]!r} does not start with {prefix!r}")
        text = " ".join(str(x.get(k) or "") for k in ("summary", "overview", "eligibility", "language_details"))
        if quote not in text:
            sys.exit(f"row {pos} ({x['title'][:40]}): the quoted wording is not in the listing: {quote!r}")
        cs = codes.split()
        bad = [c for c in cs if c != "ALL" and c not in C.NAMES]
        if bad:
            sys.exit(f"row {pos}: unknown country code {bad}")
        x["eligible_countries"] = "," + ",".join(cs) + ","
        shown = "all nationalities" if cs == ["ALL"] else ", ".join(C.NAMES[c] for c in cs)
        lines.append(f"| {x['title'][:70]} | {x['verification_status']} | {shown} | “{quote}” |")
    SEED.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote eligible_countries for", len(H.ROWS), "listings")


main()
