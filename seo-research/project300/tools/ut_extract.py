#!/usr/bin/env python3
"""Compact facts from utwentecareers.nl vacancy pages (read-only). Usage: ut_extract.py URLpath..."""
import sys, os, subprocess
for p in sys.argv[1:]:
    u = "https://utwentecareers.nl" + p if p.startswith("/") else p
    out = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fetch.py"), u, "--max", "40000"], capture_output=True, text=True).stdout
    seen = set(); L = []
    for l in out.splitlines():
        if l in seen or len(l.strip()) < 3 or l.startswith("Hi! Are you") or l.startswith("new colleague"): continue
        seen.add(l); L.append(l)
    t = "\n".join(L)
    print("=" * 90); print(p)
    a = t.find("Key takeaways"); b = t.find("Information and application")
    if b < 0: b = t.find("Apply now", t.find("Our offer"))
    print(t[a:b + 900 if b > a else a + 6000][:6200])
