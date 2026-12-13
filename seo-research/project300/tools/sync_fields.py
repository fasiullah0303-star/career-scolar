#!/usr/bin/env python3
"""Copy named fields from a batch json into already-merged seed items (matched by slug). Only touches the named fields.
Usage: sync_fields.py batches/batch14.json language_details eligibility [--only slugfragment]"""
import json, sys, pathlib
root = pathlib.Path(__file__).resolve().parents[3]
seed_path = root / "seed" / "opportunities.json"
args = sys.argv[1:]
only = None
if "--only" in args:
    i = args.index("--only"); only = args[i + 1]; args = args[:i] + args[i + 2:]
batch = json.load(open(args[0])); fields = args[1:]
seed = json.load(open(seed_path, encoding="utf-8"))
by = {x["slug"]: x for x in seed}
n = 0
for b in batch:
    if only and only not in b["slug"]:
        continue
    t = by.get(b["slug"])
    if not t:
        print("missing in seed:", b["slug"]); continue
    ch = [f for f in fields if t.get(f) != b.get(f)]
    for f in ch:
        t[f] = b.get(f)
    if ch:
        n += 1; print("updated", b["slug"][-60:], ch)
seed_path.write_text(json.dumps(seed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("items updated:", n)
