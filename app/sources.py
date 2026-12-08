"""Where a listing's facts come from, shown on the page as sources.

* Primary sources are the official pages stored on the listing: `official_source_url` (the programme or
  announcement page) and `application_url` (the portal where people apply). They are the ones the site's editors
  compared the listing with.
* Secondary sources are third-party references an editor chose to add (`secondary_sources`). They are shown in a
  separate list and are never called official.
* The kind of website (government, university or other organisation) is read from the web address alone, and only
  where the address makes it clear. An unclear address is simply called an organisation website.
"""

import re
from urllib.parse import urlsplit

_GOV = {"gov", "govt", "gouv", "gob", "gv", "go"}
_ACADEMIC = {"edu", "ac"}
_ACADEMIC_WORDS = ("universit", "univ-", "uni-", "college", "institute", "polytechn")
MAX_SECONDARY = 6


def host(url):
    """The host of an address without 'www.', lower case; empty when it is not a web address."""
    try:
        h = (urlsplit(url or "").hostname or "").lower()
    except ValueError:
        return ""
    return h[4:] if h.startswith("www.") else h


def kind(url):
    """('government' | 'university' | 'organisation', label) from the web address of an official page."""
    h = host(url)
    labels = h.split(".")
    if len(labels) >= 2:
        # The second-level label is the one that says it (gov.uk, go.jp, edu.pk, ac.uk); a lone "go." or "ac." subdomain does not.
        if labels[-2] in _GOV or labels[-1] in ("gov", "mil"):
            return "government", "Government website"
        if labels[-2] in _ACADEMIC or labels[-1] == "edu" or any(w in labels[-2] for w in _ACADEMIC_WORDS):
            return "university", "University or academic website"
    return "organisation", "Organisation website"


def is_deep_link(url):
    """True when the address points at a page, not only at a site's front page."""
    try:
        return len((urlsplit(url or "").path or "").strip("/")) > 0
    except ValueError:
        return False


_LINE = re.compile(r"^\s*(?:(?P<label>[^|]{1,120})\|)?\s*(?P<url>https://\S+)\s*$")


def parse_secondary(text):
    """[{label, url, host}] from lines of 'Label | https://address'. Anything that is not an https address is ignored."""
    out = []
    for line in (text or "").splitlines():
        m = _LINE.match(line)
        if not m:
            continue
        url = m.group("url")
        if " " in url or "<" in url or '"' in url:
            continue
        label = (m.group("label") or "").strip() or host(url)
        out.append({"label": label, "url": url, "host": host(url)})
        if len(out) >= MAX_SECONDARY:
            break
    return out


def validate_secondary(text):
    """An error text when a line is not 'Label | https://address' (or just an address), else None."""
    lines = [ln for ln in (text or "").splitlines() if ln.strip()]
    if len(lines) > MAX_SECONDARY:
        return f"At most {MAX_SECONDARY} lines."
    for ln in lines:
        if not _LINE.match(ln):
            return f"Use one source per line as: Label | https://address. Not understood: {ln[:60]}"
    return None
