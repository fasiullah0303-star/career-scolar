#!/usr/bin/env python3
"""jobfacts.py URL [URL...] -> prints the lines of a vacancy page that carry the facts needed for a listing."""
import sys, subprocess, re
for u in sys.argv[1:]:
    print("########", u[:120])
    r = subprocess.run([sys.executable, __file__.replace("jobfacts.py", "fetch.py"), u, "--grep",
        "closing date,Closing date,close date,salary,Salary,visa,right to work,citizen,permanent resident,PhD,doctorate,Master,degree,qualif,Located,Full-time,fixed term,Continuing,remuneration,Deadline,deadline,Contract,hours,years of experience,experience in",
        "--max", "2600", "--ctx", "0"], capture_output=True, text=True)
    out = [l[:300] for l in r.stdout.splitlines() if l != "--"]
    print("\n".join(out[:28]))
