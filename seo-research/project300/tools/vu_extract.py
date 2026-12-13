#!/usr/bin/env python3
"""Compact facts from workingat.vu.nl vacancy pages (read-only). Usage: vu_extract.py URL..."""
import re, sys, html, os, hashlib, subprocess
sys.path.insert(0, os.path.dirname(__file__))
CACHE = os.environ.get("FETCH_CACHE", "/tmp/claude-0/s/240190329999/scratchpad/cache")
def get(url):
    cp = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest())
    if os.path.exists(cp):
        d = open(cp, encoding="utf-8").read(); body, _, tail = d.rpartition("\n__CODE__")
        if tail.startswith("2"): return body
    r = subprocess.run(["curl", "-sL", "--max-time", "25", "-A", "Mozilla/5.0 (research; scholarcareer.com audit)", "-w", "\n__CODE__%{http_code}__URL__%{url_effective}", url], capture_output=True)
    out = r.stdout.decode("utf-8", "ignore"); body, _, tail = out.rpartition("\n__CODE__")
    if tail.startswith("2"): open(cp, "w", encoding="utf-8").write(out)
    return body
def lines(b):
    b = re.sub(r"(?is)<(script|style|noscript|svg|nav|footer|header)\b.*?</\1>", " ", b)
    b = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h\d|tr|section|article|ul)>", "\n", b)
    b = html.unescape(re.sub(r"(?s)<[^>]+>", " ", b))
    return [re.sub(r"\s+", " ", l).strip() for l in b.splitlines() if len(l.strip()) > 1]
for u in sys.argv[1:]:
    b = get(u); L = lines(b)
    m = re.search(r'data-utc="(\d{4}-\d\d-\d\d)T', b)
    print("=" * 100); print(u.split("/vacancies/")[-1]); print("CLOSES:", m.group(1) if m else "?")
    seen = set(); i = 0; out = []
    for l in L:
        if l in seen: continue
        seen.add(l); out.append(l)
    txt = "\n".join(out)
    a = txt.find("Your function"); e = txt.find("About the", a if a > 0 else 0)
    if a < 0: a = txt.find("Your job"); 
    print(txt[a:e if e > a else a + 6000][:5200])
    k = txt.find("Are you interested in this position")
    if k > 0: print("APPLY:", txt[k:k + 1100].replace("\n", " "))
