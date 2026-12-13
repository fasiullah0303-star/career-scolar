#!/usr/bin/env python3
"""Compact facts from University of Groningen vacancy pages (werkenbij.rug.nl). Read-only. Usage: rug_extract.py URL..."""
import re, sys, subprocess
for u in sys.argv[1:]:
    out = subprocess.run([sys.executable, __file__.replace("rug_extract.py", "fetch.py"), u, "--max", "9000"], capture_output=True, text=True).stdout
    lines = [l.strip() for l in out.splitlines()]
    print("#" * 6, u.split("/vacature/")[-1][:90])
    keep = []
    for i, l in enumerate(lines):
        if re.search(r"Apply no later than|FTE|^€|salary of|Faculty of|Fixed|temporary|contract|visa|work permit|Dutch|Master|PhD degree|Ph\.?D|doctoral|degree in|Who are you|requirements", l, re.I) and len(l) < 420:
            keep.append(l)
    seen = set()
    for l in keep:
        if l not in seen:
            seen.add(l); print("  ", l[:300])
