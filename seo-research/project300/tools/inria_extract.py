#!/usr/bin/env python3
"""Compact facts from jobs.inria.fr vacancy pages (read-only). Usage: inria_extract.py [--max N] 2026-10810 [...]
Prints the readable text (via fetch.py) plus the General Information fields (start date, duration, deadline) that fetch.py's
single-token filter drops."""
import sys, os, re, html, hashlib, subprocess
args = sys.argv[1:]
mx = "6000"
if args and args[0] == "--max":
    mx = args[1]; args = args[2:]
CACHE = os.environ.get("FETCH_CACHE", "/tmp/claude-0/s/240190329999/scratchpad/cache")
for ref in args:
    u = f"https://jobs.inria.fr/public/classic/en/offres/{ref}"
    out = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fetch.py"), u, "--max", mx], capture_output=True, text=True).stdout
    print("=" * 90); print(ref)
    lines = out.splitlines()
    keep = []
    for l in lines:
        if l.startswith("Apply for this position") or l.startswith("General Information"): break
        keep.append(l)
    keep = [l[:330] for l in keep if not re.match(r"(Subsidized|Partial reimbursement|Leave:|Possibility of tele|Professional equipment|Social, cultural|Access to vocational|Social security|Download job offer|Inria is the French|Inria, the French)", l)]
    print("\n".join(keep)[:int(mx)])
    try:
        d = open(os.path.join(CACHE, hashlib.md5(u.encode()).hexdigest()), encoding="utf-8").read()
    except OSError:
        print("(no cache)"); continue
    i = d.find("General Information"); seg = d[i:i + 3000] if i >= 0 else ""
    for lab in ("Theme/Domain", "Town/city", "Starting date", "Duration of contract", "Deadline to apply"):
        m = re.search(r"<strong>\s*" + re.escape(lab) + r"\s*:</strong>(.*?)</li>", seg, re.S)
        if m:
            v = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))).strip()
            print(f"{lab}: {v}")
    j = d.find("Remuneration");
    if j >= 0:
        v = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", d[j:j + 600]))).strip(); print("REMUNERATION:", v[:150])
