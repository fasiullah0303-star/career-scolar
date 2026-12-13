#!/usr/bin/env python3
"""Pre-research duplicate screen: known.py word [word ...]  -> lists seed/batch listings whose slug, title, organisation or URL contain ANY word (case-insensitive)."""
import sys, re
from dupcheck import load_known
ws = [w.lower() for w in sys.argv[1:]]
for src, x in load_known():
    blob = " ".join(str(x.get(k) or "") for k in ("slug", "title", "organization", "official_source_url", "application_url")).lower()
    if any(w in blob for w in ws):
        print(f"{src[:11]:11} {x['kind'][0]}{'/int' if x.get('job_category')=='internship' else ''} {x.get('country_code') or '--'} {x['title'][:70]} | {x.get('deadline_date') or 'rolling'}")
