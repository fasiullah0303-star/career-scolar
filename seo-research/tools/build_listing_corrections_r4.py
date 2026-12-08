"""Round-4 listing corrections. Edits seed/opportunities.json and writes seed/listing_corrections_r4.json
(rows {slug, field, old, new}; applied by bootstrap.apply_listing_corrections only while the stored value still equals `old`).

1. application_url: http -> https for sites that answer on https and show the same page (checked 8 Dec 2026):
   apply.nohanet.org, cgis.kfupm.edu.sa/apply/..., www.u-tokyo.ac.jp/... ; http://jobs.eso.org redirects to https://recruitment.eso.org/.
   http://www.gss.tsinghua.edu.cn/ does not answer on https, so it stays and is flagged for manual review.
2. Job and internship summaries that still lead with title + organisation because their "The role:" text was long:
   the summary now starts with the first whole sentence or clause(s) of that text (up to 190 characters).

Run from the repository root:  python3 seo-research/tools/build_listing_corrections_r4.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from app import countries as C  # noqa: E402

SEED = ROOT / "seed" / "opportunities.json"
OUT = ROOT / "seed" / "listing_corrections_r4.json"

HTTPS = {
    "http://apply.nohanet.org": "https://apply.nohanet.org/",
    "http://cgis.kfupm.edu.sa/apply/start-applications/regular-ms---ph.d-programs": "https://cgis.kfupm.edu.sa/apply/start-applications/regular-ms---ph.d-programs",
    "http://www.u-tokyo.ac.jp/en/prospective-students/amgen_program.html": "https://www.u-tokyo.ac.jp/en/prospective-students/amgen_program.html",
    "http://jobs.eso.org": "https://recruitment.eso.org/",
}
KIND = {"faculty": "Faculty", "postdoc": "Research", "research_software": "Research software",
        "technical": "Technical", "administration": "Administrative", "other": "University"}


def sentence(text):
    text = text.strip()
    return text if not text or text[-1] in ".!?" else text + "."


def lead(role, limit=190):
    """First whole sentence(s) of `role` that fit in `limit` characters, never cut mid-word."""
    parts = re.split(r"(?<=[.;])\s+", role.strip())
    out = ""
    for part in parts:
        cand = (out + " " + part).strip() if out else part
        if len(cand.rstrip(".;")) > limit:
            break
        out = cand
    return out.rstrip(";").strip()


# Category assignments that the title and role contradict (checked against each listing's own text, 8 Dec 2026).
CATEGORY_FIXES = {
    "erc-funded-postdoctoral-positions-in-geomechanics": ("technical", "postdoc"),          # the title says Postdoctoral Positions
    "senior-scientist-for-data-analytics": ("postdoc", "research_software"),                # leads a data analytics unit, not a postdoc
}


def main():
    data = json.loads(SEED.read_text(encoding="utf-8"))
    rows = []
    for x in data:
        for prefix, (old_cat, new_cat) in CATEGORY_FIXES.items():
            if x["slug"].startswith(prefix) and x.get("job_category") == old_cat:
                rows.append({"slug": x["slug"], "field": "job_category", "old": old_cat, "new": new_cat})
                x["job_category"] = new_cat
                if x["summary"].startswith("Postdoctoral post in"):  # lead written in round 3 from the old category
                    new = "Research software post in" + x["summary"][len("Postdoctoral post in"):]
                    rows.append({"slug": x["slug"], "field": "summary", "old": x["summary"], "new": new})
                    x["summary"] = new
        if x.get("application_url") in HTTPS:
            rows.append({"slug": x["slug"], "field": "application_url", "old": x["application_url"], "new": HTTPS[x["application_url"]]})
            x["application_url"] = HTTPS[x["application_url"]]
        if x["kind"] != "job":
            continue
        s = x["summary"]
        if not (re.search(r" at .+ in .+\. Apply by ", s) or s.startswith(x["title"][:30])) or "The role:" not in x["overview"]:
            continue
        m = re.search(r"(?:^|\n\n)The role: ([^\n]+)", x["overview"])
        role = lead(m.group(1)) if m else ""
        if len(role) < 25:
            continue
        place = ", ".join(p for p in (x.get("city") or "", C.name(x["country_code"]) if x.get("country_code") else "") if p)
        if x.get("job_category") == "internship":
            head = f"Research internship in {place}." if place else ""
        else:
            kind = KIND.get(x.get("job_category"), "")
            head = f"{kind} post in {place}." if kind and place else ""
        dur = re.search(r"(?:^|\n\n)Duration: ([^\n]+)", x["overview"])
        new = (head + " " if head else "") + sentence(role)
        if dur and len(new) + len(dur.group(1)) <= 250:
            new += " " + sentence("Duration: " + dur.group(1))
        m2 = re.search(r"Apply by (\d{1,2} \w+ \d{4})\.\s*$", s)
        if m2:
            new += f" Apply by {m2.group(1)}."
        if new == s:  # already in the target form (e.g. rewritten in round 3): a row that changes nothing would match forever
            continue
        rows.append({"slug": x["slug"], "field": "summary", "old": s, "new": new})
        x["summary"] = new
    SEED.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(rows), "corrections:", sum(r["field"] == "summary" for r in rows), "summaries,", sum(r["field"] == "application_url" for r in rows), "links")


if __name__ == "__main__":
    main()
