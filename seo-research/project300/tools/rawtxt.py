#!/usr/bin/env python3
"""Print readable text of an already-fetched (or freshly fetched) page, starting at a marker, without fetch.py's single-token line stripping.
usage: rawtxt.py URL [marker] [chars]"""
import hashlib, os, re, html, subprocess, sys
S = os.environ.get("SCRATCH", "/tmp/claude-0/s/240190329999/scratchpad") + "/cache"
u = sys.argv[1]; marker = sys.argv[2] if len(sys.argv) > 2 else ""; n = int(sys.argv[3]) if len(sys.argv) > 3 else 3500
p = f"{S}/{hashlib.md5(u.encode()).hexdigest()}"
cands = [p, p + ".html", p + ".txt"]
if not any(os.path.exists(c) for c in cands):
    subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "fetch.py"), "--max", "1", u], capture_output=True)
d = next((open(c, errors="ignore").read() for c in cands if os.path.exists(c)), None)
if d is None: sys.exit("not cached/fetchable")
t = re.sub(r"<(script|style|nav|header|footer)[^>]*>.*?</\1>", "", d, flags=re.S)
t = re.sub(r"<br\s*/?>|</p>|</li>|</h\d>|</div>|</tr>|</td>", "\n", t)
t = html.unescape(re.sub(r"<[^>]+>", " ", t)); t = re.sub(r"[ \t]+", " ", t); t = re.sub(r"\n\s*\n+", "\n", t)
i = t.find(marker) if marker else 0
print(t[max(i, 0):max(i, 0) + n])
