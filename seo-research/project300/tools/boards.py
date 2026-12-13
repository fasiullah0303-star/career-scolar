#!/usr/bin/env python3
"""List open vacancies (title, closing date, FTE/salary hints) from Dutch university job boards, read-only, using the same cache as fetch.py.
Usage: boards.py vu|twente|radboud  [min_date YYYY-MM-DD] [max_date]"""
import re, sys, os, hashlib, subprocess, html
CACHE = os.environ.get("FETCH_CACHE", "/tmp/claude-0/s/240190329999/scratchpad/cache")
def get(url):
    cp = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest())
    if os.path.exists(cp):
        d = open(cp, encoding="utf-8").read(); body, _, tail = d.rpartition("\n__CODE__")
        if tail.startswith("2"): return body
    r = subprocess.run(["curl", "-sL", "--max-time", "25", "-A", "Mozilla/5.0 (research; scholarcareer.com audit)", "-w", "\n__CODE__%{http_code}__URL__%{url_effective}", url], capture_output=True)
    out = r.stdout.decode("utf-8", "ignore"); body, _, tail = out.rpartition("\n__CODE__")
    if tail.startswith("2"): open(cp, "w", encoding="utf-8").write(out)
    return body
def clean(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
board = sys.argv[1]; lo = sys.argv[2] if len(sys.argv) > 2 else "2027-01-01"; hi = sys.argv[3] if len(sys.argv) > 3 else "2027-03-31"
if board == "vu":
    base = "https://workingat.vu.nl"; pages = [base + "/vacancies?n=100"]
    pat = r'href="(?:https://workingat\.vu\.nl)?(/vacancies/[a-z0-9\-]+-\d+)"'; dpat = r'data-utc="(\d{4}-\d\d-\d\d)T[^"]*">\d\d-\d\d-\d{4}'
elif board == "twente":
    base = "https://utwentecareers.nl"; pages = [base + "/en/vacancies/", base + "/en/vacancies/?type=WP"]
    pat = r'href="(?:https://utwentecareers\.nl)?(/en/vacancies/\d+/[^"]+)"'; dpat = None
elif board == "radboud":
    base = "https://www.ru.nl"; pages = [base + "/en/working-at/job-opportunities"]
    pat = r'href="(?:https://www\.ru\.nl)?(/en/working-at/job-opportunities/[a-z0-9\-]+)"'; dpat = None
urls = []
for p in pages:
    for m in re.finditer(pat, get(p)):
        if base + m.group(1) not in urls: urls.append(base + m.group(1))
print(len(urls), "vacancies found on list pages", file=sys.stderr)
for u in urls:
    b = get(u); t = clean(b)
    d = None
    if dpat:
        m = re.search(dpat, b); d = m.group(1) if m else None
    if not d and board == "twente":
        m = re.search(r"€\s*[\d,]+\s*-\s*€\s*[\d,]+\s*(?:Deadline\s*)?(\d{1,2} [A-Z][a-z]{2} 20\d\d)", t)
        if m:
            import datetime
            d = datetime.datetime.strptime(m.group(1), "%d %b %Y").strftime("%Y-%m-%d")
    if not d:
        m = re.search(r"(?:Closes on|Apply (?:no later than|before|by)|application deadline|Deadline for applications?|until)[:\s]*(\d{1,2}(?:st|nd|rd|th)?\s+[A-Z][a-z]+\s+20\d\d|\d{1,2}[-/]\d{1,2}[-/]20\d\d)", t, re.I)
        d = m.group(1) if m else "?"
    title = clean(re.search(r"<title>(.*?)</title>", b, re.S).group(1))[:80] if re.search(r"<title>", b) else u
    if re.match(r"\d{1,2}(?:st|nd|rd|th)?\s+[A-Z][a-z]+\s+20\d\d$", d or ""):
        import datetime
        try: d = datetime.datetime.strptime(re.sub(r"(st|nd|rd|th)", "", d, count=1), "%d %B %Y").strftime("%Y-%m-%d")
        except Exception: pass
    if d == "?" or (lo <= d <= hi) or not re.match(r"\d{4}-", d):
        print(d, "|", title, "|", u.replace(base, ""))
