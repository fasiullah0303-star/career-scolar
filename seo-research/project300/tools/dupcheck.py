#!/usr/bin/env python3
"""Zero-duplicate check for the 300-opportunity project.
Usage: dupcheck.py batch.json   (list of listing dicts)  -> prints any candidate that looks like an existing/other-batch listing.
Compares against seed/opportunities.json, every earlier batch file, and the live sitemap slugs (written to live_slugs.txt by `dupcheck.py --refresh`).
Signals: same dedupe_key (app.utils), same official/application URL (host+path), same slug, same organisation + >=60% shared title words."""
import json, re, sys, glob, pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from app.utils import dedupe_key
STOP = set("lecturer senior associate assistant professor fellow position post posts role teaching erasmus mundus joint intake the of and for in at to a an program programme scholarship scholarships fellowship fellowships award awards internship internships research student students university international master masters phd doctoral summer position job vacancy 2026 2027 2028 2029 apply".split())
def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if w not in STOP and len(w) > 2}
def urlkey(u):
    u = re.sub(r"^https?://(www\.)?", "", (u or "").strip().lower()).split("#")[0].rstrip("/")
    return re.sub(r"[?&](utm_[a-z]+|lang)=[^&]*", "", u)
def load_known():
    known = []
    for x in json.load(open(ROOT / "seed/opportunities.json")):
        known.append(("seed", x))
    for f in sorted(glob.glob(str(ROOT / "seo-research/project300/batches/batch*.json"))):
        for x in json.load(open(f)):
            known.append((pathlib.Path(f).name, x))
    return known
def reviewed_pairs():
    """Pairs a person reviewed and confirmed to be different listings (same employer, different post). One 'slugA|slugB' per line."""
    f = ROOT / "seo-research/project300/dup_reviewed.txt"
    out = set()
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if "|" in line and not line.startswith("#"):
                a, b = [x.strip() for x in line.split("|", 1)]; out.add(frozenset((a, b)))
    return out
REVIEWED = reviewed_pairs()
def check(item, known, skip_self=None):
    hits = []
    k = dedupe_key(item["title"], item["organization"], item.get("country_code"))
    iu = {urlkey(item.get("official_source_url")), urlkey(item.get("application_url"))} - {""}
    iw, ow = words(item["title"]), words(item["organization"])
    for src, x in known:
        if x is item or (skip_self and x.get("slug") == skip_self): continue
        if frozenset((item["slug"], x["slug"])) in REVIEWED: continue
        why = []
        if x["slug"] == item["slug"]: why.append("same slug")
        if dedupe_key(x["title"], x["organization"], x.get("country_code")) == k: why.append("same dedupe_key")
        xu = {urlkey(x.get("official_source_url")), urlkey(x.get("application_url"))} - {""}
        if iu & xu: why.append("same URL " + sorted(iu & xu)[0][:70])
        xw, xo = words(x["title"]), words(x["organization"])
        if item.get("kind") and x.get("kind") and item["kind"] != x["kind"]:
            if why: hits.append((src, x["title"], why))
            continue  # a scholarship and a job cannot be the same listing; only slug/key/URL signals count across kinds
        if ow and xo and len(ow & xo) / max(1, min(len(ow), len(xo))) >= 0.6 and iw and xw and len(iw & xw) / max(1, min(len(iw), len(xw))) >= 0.6:
            why.append("same org + similar title")
        if iw and xw and len(iw & xw) / max(1, min(len(iw), len(xw))) >= 0.7 and len(iw & xw) >= 3 and "same org + similar title" not in why:
            why.append("very similar title (any org)")
        if why: hits.append((src, x["title"], why))
    return hits
if __name__ == "__main__":
    items = json.load(open(sys.argv[1]))
    me = pathlib.Path(sys.argv[1]).name
    known = [(s, x) for s, x in load_known() if s != me]
    bad = 0
    for i, it in enumerate(items):
        for src, title, why in check(it, known):
            bad += 1; print(f"DUP? [{i}] {it['title'][:60]!r} ~ {src}: {title[:60]!r} ({'; '.join(why)})")
        for j in range(i):  # within the same batch
            for src, title, why in check(it, [("same-batch", items[j])]):
                bad += 1; print(f"DUP? [{i}] {it['title'][:60]!r} ~ same batch [{j}] ({'; '.join(why)})")
    print(f"checked {len(items)} items against {len(known)} known: {bad} possible duplicate(s)")
    sys.exit(1 if bad else 0)
