#!/usr/bin/env python3
"""Load a fresh test DB from the seed and check every slug of a batch: HTTP 200, self-canonical, no noindex, JSON-LD present, in sitemap.
Usage: render_check.py ../batches/batch01.json"""
import json, os, re, sys, tempfile, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
tmp = tempfile.mkdtemp()
os.environ.update(SECRET_KEY="x", DATABASE_PATH=tmp + "/t.db", SITE_URL="https://scholarcareer.com")
from app import create_app
app = create_app({"TESTING": True}); app.test_cli_runner().invoke(args=["seed"])
c = app.test_client(); items = json.load(open(sys.argv[1])); bad = 0
sm = "".join(c.get(p).get_data(as_text=True) for p in ["/sitemap.xml"] + [f"/sitemap-{i}.xml" for i in range(1, 6)])
for it in items:
    path = f"/{'scholarships' if it['kind']=='scholarship' else 'jobs'}/{it['slug']}"
    r = c.get(path); h = r.get_data(as_text=True); probs = []
    if r.status_code != 200: probs.append(f"HTTP {r.status_code}")
    else:
        if f'<link rel="canonical" href="https://scholarcareer.com{path}"' not in h: probs.append("canonical")
        if re.search(r'<meta name="robots" content="[^"]*noindex', h): probs.append("NOINDEX")
        if "application/ld+json" not in h: probs.append("no json-ld")
        if len(re.findall(r"<h1", h)) != 1: probs.append("h1 count")
        if f"https://scholarcareer.com{path}" not in sm: probs.append("not in sitemap")
    if probs: bad += 1; print("FAIL", path, probs)
print(f"render check: {len(items)} pages, {bad} with problems")
sys.exit(1 if bad else 0)
