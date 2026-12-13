#!/usr/bin/env python3
"""Fetch an official page and print readable text. Usage: fetch.py URL [--grep word1,word2] [--max N] [--ctx N] [--links word]
Used only to READ official pages while researching. Never edits anything."""
import re, sys, subprocess, html, argparse, urllib.parse, signal
signal.signal(signal.SIGPIPE, signal.SIG_DFL)

import hashlib, os
CACHE = os.environ.get("FETCH_CACHE", "/tmp/claude-0/s/240190329999/scratchpad/cache")
os.makedirs(CACHE, exist_ok=True)
def get(url):
    cp = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest())
    if os.path.exists(cp):
        d = open(cp, encoding="utf-8").read(); body, _, tail = d.rpartition("\n__CODE__"); code, _, final = tail.partition("__URL__")
        if code.startswith("2"): return body, code, final
    r = subprocess.run(["curl", "-sL", "--max-time", "25", "-A", "Mozilla/5.0 (research; scholarcareer.com audit)", "-w", "\n__CODE__%{http_code}__URL__%{url_effective}", url],
                       capture_output=True)
    out = r.stdout.decode("utf-8", "ignore")
    body, _, tail = out.rpartition("\n__CODE__")
    code, _, final = tail.partition("__URL__")
    if code.startswith("2"): open(cp, "w", encoding="utf-8").write(out)
    return body, code, final

def text(body):
    body = re.sub(r"(?is)<(script|style|noscript|svg|nav|footer|header)\b.*?</\1>", " ", body)
    body = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h\d|tr|section|article)>", "\n", body)
    body = re.sub(r"(?s)<[^>]+>", " ", body)
    body = html.unescape(body)
    lines = [re.sub(r"[ \t ]+", " ", l).strip() for l in body.splitlines()]
    return "\n".join(l for l in lines if len(l) > 1 and not re.fullmatch(r"[_\w\-\.:/]+", l) and not l.startswith("_"))

ap = argparse.ArgumentParser()
ap.add_argument("url"); ap.add_argument("--grep", default=""); ap.add_argument("--max", type=int, default=3500)
ap.add_argument("--ctx", type=int, default=1); ap.add_argument("--links", default="")
a = ap.parse_args()
body, code, final = get(a.url)
print(f"[HTTP {code}] {final}  ({len(body)} bytes)")
t = text(body)
if a.links:
    for m in re.finditer(r'(?is)<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', body):
        lab = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(m.group(2)))).strip()
        if re.search(a.links, lab + m.group(1), re.I):
            print("LINK:", urllib.parse.urljoin(final, m.group(1)), "|", lab[:90])
elif a.grep:
    ls = t.splitlines(); pat = re.compile("|".join(a.grep.split(",")), re.I); shown = set(); n = 0
    for i, l in enumerate(ls):
        if pat.search(l):
            for j in range(max(0, i - a.ctx), min(len(ls), i + a.ctx + 1)):
                if j not in shown:
                    shown.add(j); print(ls[j][:300]); n += len(ls[j])
            print("--")
            if n > a.max: break
else:
    print(t[:a.max])
