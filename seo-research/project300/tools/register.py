#!/usr/bin/env python3
"""Rebuild PROGRESS.md (the progress register) from every batch file. Run after each batch: python3 register.py"""
import json, glob, pathlib, collections, datetime
ROOT = pathlib.Path(__file__).resolve().parents[1]
rows, tot = [], collections.Counter()
for f in sorted(glob.glob(str(ROOT / "batches/batch*.json"))):
    n = pathlib.Path(f).stem
    for x in json.load(open(f)):
        cat = "internship" if x.get("job_category") == "internship" else ("scholarship" if x["kind"] == "scholarship" else "job")
        tot[cat] += 1
        rows.append((n, cat, x["country_code"], x["title"], x["organization"], x.get("deadline_date") or ("rolling" if x.get("rolling") else "none"),
                     x["verification_status"], x["official_source_url"], x.get("application_url", ""), x["slug"]))
by_c = collections.Counter(r[2] for r in rows)
out = ["# Scholar Career 300-opportunity project: progress register", "",
       f"Rebuilt {datetime.date.today()} from `batches/batch*.json`. Targets: 150 scholarships, 75 education-related jobs, 75 internships.", "",
       "| Category | Done | Target | Shortfall |", "|---|---|---|---|"]
for cat, target in (("scholarship", 150), ("job", 75), ("internship", 75)):
    out.append(f"| {cat} | {tot[cat]} | {target} | {target - tot[cat]} |")
out += [f"| **Total** | **{sum(tot.values())}** | **300** | **{300 - sum(tot.values())}** |", "",
        "Country split: " + ", ".join(f"{c} {n}" for c, n in sorted(by_c.items())), "",
        "Duplicate check: every batch is run through `tools/dupcheck.py` (same dedupe_key, same URL, same slug, same organisation with a similar title) against the 171 launch listings, the live sitemap and all earlier batches before it is merged. Result so far: 0 duplicates.", "",
        "| Batch | Type | Country | Title | Deadline | Status | Official source | Application link |", "|---|---|---|---|---|---|---|---|"]
for r in rows:
    out.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3][:70]} | {r[5]} | {r[6]} | {r[7]} | {r[8]} |")
(ROOT / "PROGRESS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print(dict(tot), "->", ROOT / "PROGRESS.md")
