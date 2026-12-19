"""Small helpers: time, text formatting, validation, slugs and dedupe keys."""

import ipaddress
import re
import unicodedata
from functools import lru_cache
from datetime import date, datetime, time, timedelta, timezone
from urllib.parse import quote, urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from markupsafe import Markup, escape

# ---------------------------------------------------------------- time

def utcnow():
    return datetime.now(timezone.utc)


def iso_utc(dt=None):
    return (dt or utcnow()).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# parse_iso and parse_date are pure functions of a short string and return immutable values, and list pages parse the same
# few hundred stored dates on every request, so the results are remembered (strptime was a third of the /deadlines time).
@lru_cache(maxsize=8192)
def parse_iso(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


@lru_cache(maxsize=8192)
def parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def deadline_to_utc(d, t="", tz=""):
    """Convert a deadline given in the source's own time zone to UTC.

    With no time, the deadline is treated as the end of that calendar day
    anywhere on Earth (UTC-12), so a listing never closes early.
    """
    day = parse_date(d) if isinstance(d, str) else d
    if not day:
        return None
    if t:
        try:
            hh, mm = (int(x) for x in t.split(":")[:2])
            zone = ZoneInfo(tz) if tz else timezone.utc
        except (ValueError, ZoneInfoNotFoundError):
            return None
        local = datetime.combine(day, time(hh, mm), tzinfo=zone)
        return iso_utc(local)
    end_anywhere = datetime.combine(day + timedelta(days=1), time(12, 0), tzinfo=timezone.utc)
    return iso_utc(end_anywhere)


def human_date(value):
    d = parse_date(value) if isinstance(value, str) else value
    if not d:
        return ""
    return f"{d.day} {d.strftime('%b %Y')}"


def days_until(deadline_utc):
    dt = parse_iso(deadline_utc)
    if not dt:
        return None
    return (dt - utcnow()).total_seconds() / 86400


def listing_path(kind, job_category, slug):
    """The one address of a listing: /scholarships/x, /internships/x (research internships) or /jobs/x."""
    section = "scholarships" if kind == "scholarship" else ("internships" if job_category == "internship" else "jobs")
    return f"/{section}/{slug}"


def whole_days_left(deadline_utc):
    """The one "days left" number used on every page: whole days until the deadline, None when there is no deadline or it has passed."""
    left = days_until(deadline_utc)
    return int(left) if left is not None and left >= 0 else None


# ---------------------------------------------------------------- text

def slugify(text, max_len=80):
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:max_len].rstrip("-") or "item"


STOPWORDS = {"the", "of", "for", "and", "in", "at", "a", "an", "programme", "program", "scholarship",
             "scholarships", "fellowship", "fellowships"}


def dedupe_key(title, organization, country_code):
    """Normalised identity: years (including '2027-28'), punctuation and filler words removed."""
    def norm(s):
        s = unicodedata.normalize("NFKD", s or "").lower()
        s = re.sub(r"[^0-9a-z\u0300-\u036f]+", " ", s)          # punctuation and dashes become spaces
        s = s.encode("ascii", "ignore").decode("ascii")         # drop accents left by NFKD
        tokens = s.split()
        out, prev_year = [], False
        for t in tokens:
            if re.fullmatch(r"(19|20)\d{2}", t):
                prev_year = True
                continue
            if prev_year and re.fullmatch(r"\d{2}", t):
                prev_year = False
                continue
            prev_year = False
            if t not in STOPWORDS:
                out.append(t)
        return "".join(out)
    return f"{norm(title)}|{norm(organization)}|{(country_code or '').upper()}"


_LINK = re.compile(r"\[([^\]]+)\]\((https://[^\s)]+)\)")
_LOCAL_LINK = re.compile(r"\[([^\]]+)\]\((/(?!/)[A-Za-z0-9/_\-#]*)\)")  # links to pages on this site
_BOLD = re.compile(r"\*\*([^*]+)\*\*")


def _inline(text):
    out = str(escape(text))
    out = _LINK.sub(r'<a href="\2" rel="nofollow noopener" target="_blank">\1</a>', out)
    out = _LOCAL_LINK.sub(r'<a href="\2">\1</a>', out)
    return _BOLD.sub(r"<strong>\1</strong>", out)


def render_text(text):
    """Render the light formatting used in listings and guides.

    Supported: blank-line paragraphs, '## ' and '### ' headings, '- ' lists,
    '1. ' lists, '> ' quotes, **bold** and [links](https://...). Everything
    is escaped first, so stored text can never inject HTML.
    """
    if not text:
        return Markup("")
    html, para, items, kind = [], [], [], None

    def flush():
        nonlocal para, items, kind
        if para:
            html.append("<p>" + "<br>".join(_inline(p) for p in para) + "</p>")
            para = []
        if items:
            html.append(f"<{kind}>" + "".join(f"<li>{_inline(i)}</li>" for i in items) + f"</{kind}>")
            items, kind = [], None

    for raw in text.replace("\r", "").split("\n"):
        line = raw.strip()
        if not line:
            flush()
            continue
        m = re.match(r"^(#{2,3})\s+(.*)", line)
        if m:
            flush()
            level = len(m.group(1))
            html.append(f"<h{level}>{_inline(m.group(2))}</h{level}>")
            continue
        m = re.match(r"^[-*]\s+(.*)", line)
        if m:
            if para or kind == "ol":
                flush()
            kind = "ul"
            items.append(m.group(1))
            continue
        m = re.match(r"^\d+[.)]\s+(.*)", line)
        if m:
            if para or kind == "ul":
                flush()
            kind = "ol"
            items.append(m.group(1))
            continue
        if line.startswith("> "):
            flush()
            html.append(f"<blockquote>{_inline(line[2:])}</blockquote>")
            continue
        if items:
            flush()
        para.append(line)
    flush()
    return Markup("\n".join(html))


_NOT_A_SENTENCE_END = {"e.g", "i.e", "etc", "vs", "no", "dr", "st", "mr", "mrs", "prof", "approx", "incl", "est", "ref", "ca", "cf"}


def plain_text(text, limit=160):
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text or "")
    t = re.sub(r"[#*>`_]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= limit:
        return t
    # Prefer to stop at the end of a sentence when one finishes in the last part of the allowance;
    # otherwise stop at a word and mark the cut.
    ends = [m.end() for m in re.finditer(r"[.!?](?=\s|$)", t[:limit + 1])
            if t[:m.end() - 1].rsplit(" ", 1)[-1].lower() not in _NOT_A_SENTENCE_END]
    if ends and ends[-1] >= limit * 0.55:
        return t[:ends[-1]]
    return t[:limit].rsplit(" ", 1)[0] + "…"


# ---------------------------------------------------------------- validation

EMAIL_RE = re.compile(r"^[^\s@<>()]+@[^\s@<>()]+\.[A-Za-z]{2,}$")


def valid_email(value):
    return bool(value) and len(value) <= 254 and bool(EMAIL_RE.match(value))


def valid_https_url(value):
    return bool(value) and len(value) <= 600 and re.match(r"^https://[^\s<>\"']+$", value) is not None


def clean(value, max_len=500):
    return (value or "").strip()[:max_len]


# ---------------------------------------------------------------- public address

def _is_local_host(host):
    """True for addresses that only work on the owner's own machine or network."""
    host = (host or "").lower().strip("[]")
    if not host or host in ("localhost", "0.0.0.0", "::", "::1") or host.endswith((".localhost", ".local", ".internal")):
        return True
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    return ip.is_loopback or ip.is_private or ip.is_unspecified or ip.is_link_local


def normalize_site_url(raw, env_name="development"):
    """The public address of the site, as used in canonical links, the sitemap and robots.txt.

    Development keeps the old default (http://localhost:5000). In production the address must be a
    real public one: a missing, localhost or private address raises, so a wrong sitemap is never
    published, and http:// is upgraded to https://. A trailing slash is removed and a value typed
    without a scheme ("www.example.com") gets https://."""
    url = (raw or "").strip().rstrip("/")
    if env_name != "production":
        return url or "http://localhost:5000"
    if url and "://" not in url:
        url = "https://" + url
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or _is_local_host(parts.hostname):
        raise RuntimeError(
            "SITE_URL must be set to the public https address of the site in production "
            f"(for example https://www.your-domain.com), not {raw!r}. It is used for canonical links, "
            "the sitemap and robots.txt.")
    if parts.query or parts.fragment:
        raise RuntimeError("SITE_URL must be an address only, without a ? or # part.")
    return "https://" + url.split("://", 1)[1]


def encode_path(path):
    """Percent-encode a URL path (for example /opportunities-in/t\u00fcrkiye) so it is plain ASCII, as
    the sitemap protocol and canonical links expect. Characters that are already safe are left alone."""
    return quote(path, safe="/-._~")
