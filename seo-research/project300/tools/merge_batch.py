#!/usr/bin/env python3
"""Validate a batch file and merge it into seed/opportunities.json (append only; existing entries are never touched).
Usage: merge_batch.py ../batches/batch01.json [--dry]
Checks: required fields, taxonomy codes, https URLs, future deadline, meta lengths, no duplicates (dupcheck), then appends and bumps LISTING_PACK."""
import json, re, sys, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(pathlib.Path(__file__).parent))
from app import taxonomy as T
from app import countries as C
import dupcheck
TODAY = datetime.date(2026, 12, 13)
REQ = ["kind", "slug", "title", "organization", "organization_type", "country_code", "summary", "overview", "eligibility", "required_documents",
       "application_procedure", "important_dates", "official_source_url", "verification_status", "verification_notes", "last_verified_at",
       "status", "meta_title", "meta_description", "faq", "applicant_notes", "language_details", "organization_info"]
def validate(it):
    p = []
    for k in REQ:
        if not it.get(k): p.append(f"missing {k}")
    if it.get("kind") == "job":
        for k in ("job_category", "qualification", "experience_level", "employment_types"):
            if not it.get(k): p.append(f"missing {k}")
        if it.get("job_category") not in T.codes(T.JOB_CATEGORIES): p.append("bad job_category")
    elif it.get("kind") == "scholarship":
        for k in ("education_levels", "funding_types", "language_req", "international_eligible", "funding_coverage", "field_of_study", "min_qualification"):
            if not it.get(k): p.append(f"missing {k}")
        for lv in it.get("education_levels", []):
            if lv not in T.codes(T.EDU_LEVELS): p.append(f"bad level {lv}")
        for f in it.get("funding_types", []):
            if f not in T.codes(T.FUNDING_TYPES): p.append(f"bad funding {f}")
        if it.get("language_req") not in T.codes(T.LANGUAGE_REQS): p.append("bad language_req")
    else: p.append("bad kind")
    if it.get("country_code") and it["country_code"] not in C.NAMES: p.append("bad country")
    for k in ("official_source_url", "application_url"):
        if it.get(k) and not it[k].startswith("https://"): p.append(f"{k} not https")
    if it.get("verification_status") != "verified": p.append("verification_status must be verified (repo test requires it for new listings)")
    if it.get("eligible_countries"): p.append("eligible_countries must stay blank unless the official page names the nationality AND an evidence row is added to the eligibility-evidence test")
    if it.get("status") != "published": p.append("status must be published")
    dl = it.get("deadline_date")
    if dl:
        if datetime.date.fromisoformat(dl) <= TODAY: p.append("deadline not in future")
    elif not it.get("rolling") and not it.get("deadline_note"): p.append("no deadline, not rolling, no deadline_note")
    if not 20 <= len(it.get("meta_title", "")) <= 60: p.append(f"meta_title len {len(it.get('meta_title',''))}")
    if not 60 <= len(it.get("meta_description", "")) <= 155: p.append(f"meta_description len {len(it.get('meta_description',''))}")
    if len(it.get("overview", "")) < 350: p.append("overview too thin")
    if len(re.findall(r"(?m)^Q:", it.get("faq", ""))) < 4: p.append("need >=4 FAQ questions")
    if re.search(r"(?i)\b(guaranteed|easy to (get|win)|100% (guarantee|success))", json.dumps(it)): p.append("promotional/unsupported wording")
    if (it.get("last_verified_at") or "")[:10] != "2026-12-13" and not str(it.get("last_verified_at", "")).startswith("2026-12"): p.append("last_verified_at")
    return p
if __name__ == "__main__":
    path = pathlib.Path(sys.argv[1]).resolve(); dry = "--dry" in sys.argv
    items = json.load(open(path)); bad = 0
    for i, it in enumerate(items):
        for pr in validate(it): bad += 1; print(f"[{i}] {it.get('slug','?')[:50]}: {pr}")
    known = [(s, x) for s, x in dupcheck.load_known() if s != path.name]
    for i, it in enumerate(items):
        for src, title, why in dupcheck.check(it, known): bad += 1; print(f"[{i}] DUP vs {src}: {title[:60]} ({'; '.join(why)})")
        for j in range(i):
            for src, title, why in dupcheck.check(it, [("same-batch", items[j])]): bad += 1; print(f"[{i}] DUP in batch vs [{j}] ({'; '.join(why)})")
    from collections import Counter
    print(len(items), "items;", dict(Counter(("internship" if x.get("job_category") == "internship" else x["kind"]) for x in items)), "; problems:", bad)
    if bad or dry: sys.exit(1 if bad else 0)
    seedp = ROOT / "seed/opportunities.json"; seed = json.load(open(seedp))
    have = {x["slug"] for x in seed}
    new = [x for x in items if x["slug"] not in have]
    seedp.write_text(json.dumps(seed + new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    bp = ROOT / "app/bootstrap.py"; src = bp.read_text()
    m = re.search(r'LISTING_PACK = "(\d+)"', src)
    src = src.replace(m.group(0), f'LISTING_PACK = "{int(m.group(1)) + 1}"', 1) if new else src
    bp.write_text(src); print(f"merged {len(new)} new items; seed now {len(seed)+len(new)}")
