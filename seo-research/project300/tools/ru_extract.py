#!/usr/bin/env python3
"""Compact facts from ru.nl vacancy pages (read-only). Usage: ru_extract.py slug..."""
import sys, os, subprocess, re
for s in sys.argv[1:]:
    u = "https://www.ru.nl/en/working-at/job-opportunities/" + s
    out = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fetch.py"), u, "--max", "30000"], capture_output=True, text=True).stdout
    lines = []; seen = set()
    for l in out.splitlines():
        if l in seen or not l.strip(): continue
        seen.add(l); lines.append(l)
    t = "\n".join(lines)
    print("=" * 90); print(s)
    a = t.find("FTE"); b = t.find("Additional employment conditions")
    print(t[max(0, a - 60):b if b > a else a + 5000][:4300])
    c = t.find("Is this the job for you?"); d = t.find("Want to know more", c)
    print("APPLY:", t[c:d if d > c else c + 1500][:1500].replace("\n", " | "))
