"""Builds the SEO titles and descriptions for every listing in seed/opportunities.json.

For each listing it writes meta_title (<= 60 characters, never cut) and meta_description (<= 155 characters,
never cut), plus recurring / next_cycle_note for the programmes that repeat. Everything is taken from the
listing's own fields (title, organisation, country, level, funding, deadline). Nothing is invented.

Rules give a first draft; HAND holds the wording written by a person for flagship listings and for every
name that does not fit in 60 characters. Run:  python seo-research/tools/build_meta_pack.py [--write] [--report]
--write updates seed/opportunities.json (only the four SEO keys). New databases get them when seeded; databases
seeded earlier receive them, for blank fields only, through bootstrap.apply_seo_pack.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "seed" / "opportunities.json"

TITLE_MAX, DESC_MAX = 60, 155
COUNTRY = {"GB": "UK", "US": "USA", "CH": "Switzerland", "DE": "Germany", "NL": "Netherlands", "SE": "Sweden", "FI": "Finland",
           "DK": "Denmark", "FR": "France", "IT": "Italy", "ES": "Spain", "AT": "Austria", "BE": "Belgium", "NO": "Norway",
           "IE": "Ireland", "HK": "Hong Kong", "JP": "Japan", "SG": "Singapore", "CN": "China", "TW": "Taiwan", "KR": "South Korea",
           "SA": "Saudi Arabia", "AE": "UAE", "QA": "Qatar", "IN": "India", "PK": "Pakistan", "TR": "Türkiye", "HU": "Hungary",
           "CA": "Canada", "AU": "Australia", "IL": "Israel", "RS": "Serbia"}
LEVEL = {"undergrad": "bachelor's", "bs": "bachelor's", "inter1": None, "inter2": None, "masters": "master's", "ms": "master's",
         "mphil": "MPhil", "phd": "PhD", "postdoc": "postdoctoral"}
FUND = {"fully_funded": "fully funded", "partially_funded": "partial funding", "tuition_waiver": "tuition waiver",
        "research": "research funding", "government": None, "merit": None, "need": "need-based", "university": None}

# --------------------------------------------------------------------------------------------------------
# Written by hand: slug -> (meta_title, meta_description). Used wherever present.
HAND = {}

# recurring programmes (slug -> note). A closed page of these stays indexable; the note is shown after the deadline.
ANNUAL = "This scholarship is offered in annual rounds. The next round has not been announced on the official page yet; check it for dates."
RECURRING = {}


def human(d):
    y, m, dd = d.split("-")
    return f"{int(dd)} {['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][int(m)-1]} {y}"


def first_part(org):
    """Text before the first comma that is not inside brackets."""
    depth, out = 0, []
    for ch in org:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0:
            break
        out.append(ch)
    return "".join(out).strip()


def short_org(org):
    first = first_part(org)
    m = re.search(r"\(([A-Za-z][A-Za-z0-9/&+\- ]{1,14})\)\s*$", first)
    if m and len(first) > 26:
        return m.group(1).strip()
    first = re.sub(r"\s*\([^)]*\)\s*$", "", first).strip() if len(first) > 34 else first
    return first


def clean_title(t):
    t = re.sub(r"\s*\((?:Reference|Ref\.?|Req ID|Job Code|Vacancy notice no\.?)[^)]*\)", "", t)
    t = re.sub(r",?\s*Req ID \d+", "", t)
    t = re.sub(r"\s*\((?:m/f/d|f/m/d)\)", "", t)
    return re.sub(r"\s+", " ", t).strip(" ,;")


def draft_title(x):
    core = clean_title(x["title"])
    org = short_org(x["organization"])
    for cand in (f"{core} | {org}", f"{core} | Scholar Career", core):
        if len(cand) <= TITLE_MAX:
            return cand
    return None


def when(x):
    if x.get("deadline_date"):
        return human(x["deadline_date"])
    return None


def draft_description(x):
    kind = x["kind"]
    core = clean_title(x["title"])
    org = short_org(x["organization"])
    country = COUNTRY.get(x.get("country_code") or "", "")
    d = when(x)
    place = f"{org}, {country}" if country and country.lower() not in org.lower() else org
    if kind == "scholarship":
        lv = [LEVEL[c] for c in (x.get("education_levels") or []) if LEVEL.get(c)]
        lv = list(dict.fromkeys(lv))
        fund = [FUND[c] for c in (x.get("funding_types") or []) if FUND.get(c)]
        bits = []
        if fund:
            bits.append(fund[0])
        if lv:
            bits.append(("for " + " and ".join(lv[:2]) + " study") if len(lv) <= 2 else "for " + ", ".join(lv[:-1]) + " and " + lv[-1] + " study")
        what = " ".join(bits)
        consortium = "consortium" in org.lower()
        lead = core if (consortium or org.lower() in core.lower()) else f"{core} at {place}"
        text = lead + (f": {what}." if what else ".")
        tail_d = f" Deadline {d}." if d else " See the official page for the deadline."
        for tail in (" Eligibility, funding details and how to apply.", " Eligibility and how to apply.", " How to apply."):
            if len(text + tail_d + tail) <= DESC_MAX:
                return text + tail_d + tail
        return text + tail_d
    intern = x.get("job_category") == "internship"
    tail_d = f" Apply by {d}." if d else " See the official page for dates."
    text = f"{core}, {place}." if not intern else f"{core} ({country})." if country else f"{core}."
    for tail in (" Eligibility, programme details and how to apply on the official page.", " Eligibility, dates and how to apply.", " How to apply."):
        if len(text + tail_d + tail) <= DESC_MAX:
            return text + tail_d + tail
    return text + tail_d


def build(items):
    out, todo = {}, []
    for x in items:
        slug = x["slug"]
        title = HAND.get(slug, (None, None))[0] or draft_title(x)
        desc = HAND.get(slug, (None, None))[1] or draft_description(x)
        if not title or len(title) > TITLE_MAX:
            todo.append((slug, "TITLE", x["title"], title))
            title = title or ""
        if len(desc) > DESC_MAX:
            todo.append((slug, "DESC", x["title"], desc))
        rec = RECURRING.get(slug)
        out[slug] = {"meta_title": title, "meta_description": desc, "recurring": 1 if rec else 0, "next_cycle_note": rec or ""}
    return out, todo


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    import meta_hand  # hand-written wording, one row per listing, keyed by position in the seed file
    items = json.loads(SEED.read_text(encoding="utf-8"))
    for pos, prefix, title, desc in meta_hand.ROWS:
        if not items[pos]["title"].startswith(prefix):
            sys.exit(f"meta_hand row {pos} does not match the seed listing at that position ({items[pos]['title'][:40]!r})")
        HAND[items[pos]["slug"]] = (title, desc)
    for pos, note in meta_hand.RECURRING.items():
        RECURRING[items[pos]["slug"]] = note
    built, todo = build(items)
    if "--report" in sys.argv or "--write" not in sys.argv:
        for x in items:
            b = built[x["slug"]]
            print(f"{len(b['meta_title']):2} {b['meta_title']}\n{len(b['meta_description']):3} {b['meta_description']}\n")
        print("NEEDS HAND-WRITING:", len(todo))
        for t in todo:
            print(" ", t)
    if "--write" in sys.argv:
        if todo:
            sys.exit(f"{len(todo)} entries still need hand-written wording; nothing written")
        for x in items:
            b = built[x["slug"]]
            x["meta_title"], x["meta_description"] = b["meta_title"], b["meta_description"]
            if b["recurring"]:
                x["recurring"], x["next_cycle_note"] = 1, b["next_cycle_note"]
            else:
                x.pop("recurring", None)
                x.pop("next_cycle_note", None)
        SEED.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("wrote", SEED.name, len(items))
