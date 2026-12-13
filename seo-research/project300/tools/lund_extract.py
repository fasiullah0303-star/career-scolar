#!/usr/bin/env python3
"""Compact facts from lu.varbi.com vacancy pages (read-only). Usage: lund_extract.py jobID..."""
import sys, os, subprocess
for jid in sys.argv[1:]:
    u = f"https://lu.varbi.com/en/what:job/jobID:{jid}/"
    out = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fetch.py"), u, "--max", "60000"], capture_output=True, text=True).stdout
    L = [l for l in out.splitlines() if l.strip()]
    t = "\n".join(L)
    a = max(0, min([i for i in (t.find("Job Assignments"), t.find("Description of the workplace"), t.find("Subject and project")) if i >= 0] or [0])); b = t.find("Type of employment")
    print("=" * 90); print(jid, L[1] if len(L) > 1 else "")
    print(t[a:b][:12000])
    c = t.find("Monthly salary")
    print("SALARY/META:", t[b:b + 400].replace("\n", " | "))
