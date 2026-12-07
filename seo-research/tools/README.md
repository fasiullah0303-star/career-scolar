# Re-running the measurements

These scripts produced the baseline numbers in the report. Re-run them after implementation for before/after comparison.

- `crawl.py URLS.txt OUT.json` crawls every URL (status, canonical, robots, title, description, H1/H2, JSON-LD types, word count). Feed it the URLs from `/sitemap.xml`.
- `autocomplete.py` re-collects Google Autocomplete suggestions (US/PK/IN/GB) for the seed list.
- `classify_keywords.py`, `build_listings_audit.py` are the analysis scripts (they expect the scratch-folder inputs; adjust paths).

No script here modifies the website.
