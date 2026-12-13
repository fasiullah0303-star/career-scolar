#!/usr/bin/env python3
"""Check that official_source_url / application_url of every item in a batch file return HTTP 200 (after redirects). Usage: linkcheck.py batch.json"""
import json, sys, subprocess, concurrent.futures as cf
def head(u):
    r = subprocess.run(["curl", "-sL", "-o", "/dev/null", "--max-time", "25", "-A", "Mozilla/5.0 (link check)", "-w", "%{http_code} %{url_effective}", u], capture_output=True)
    return u, r.stdout.decode().strip()
items = json.load(open(sys.argv[1]))
urls = sorted({u for it in items for u in (it.get("official_source_url"), it.get("application_url")) if u})
bad = 0
with cf.ThreadPoolExecutor(8) as ex:
    for u, res in ex.map(head, urls):
        code = res.split()[0]
        flag = "OK " if code.startswith("2") else "BAD"
        if flag == "BAD": bad += 1
        print(flag, code, u[:110])
print(f"{len(urls)} urls, {bad} not 2xx")
