#!/usr/bin/env python3
"""Print the duty / profile / application sections of a werkenbij.rug.nl vacancy (read-only). Usage: rug_sections.py URL [maxchars]"""
import re, sys, subprocess
u = sys.argv[1]; cap = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
out = subprocess.run([sys.executable, __file__.replace("rug_sections.py", "fetch.py"), u, "--max", "20000"], capture_output=True, text=True).stdout
def sect(a, b):
    m = re.search(re.escape(a) + r"\n(.*?)\n" + re.escape(b), out, re.S)
    return m.group(1) if m else ""
print("--", u.split("/vacature/")[-1][:70])
print("DO:", sect("What are you going to do?", "Who are you?")[:cap].replace("\n", " | "))
print("WHO:", sect("Who are you?", "What can you expect from us?")[:cap].replace("\n", " | "))
m = re.search(r"(How to apply|Do you want to apply|Application)[^\n]*\n(.{0,700})", out[out.find("Where will you be working"):], re.S)
print("APPLY:", (m.group(0)[:700] if m else "").replace("\n", " | "))
