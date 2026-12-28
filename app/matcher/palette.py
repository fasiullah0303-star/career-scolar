"""Backend for the Discover command palette: real scholarship search and country / funding shortcuts. Nothing is invented: every
result is a published scholarship from the database, and a shortcut is offered only when at least one scholarship matches it."""
import re
from datetime import timedelta

from .. import countries as C
from .. import growth as GR
from .. import opportunities as O
from ..db import query
from ..utils import iso_utc, utcnow

LIMIT = 6
# Short names students type. Full country names come from countries.NAMES.
ALIASES = {"uk": "GB", "u.k.": "GB", "britain": "GB", "england": "GB", "scotland": "GB", "usa": "US", "u.s.a.": "US", "us": "US", "america": "US",
           "uae": "AE", "holland": "NL", "korea": "KR", "russia": "RU", "turkey": "TR", "czechia": "CZ"}
FUNDING = (("fully funded", "fully_funded", "Fully funded"), ("full funding", "fully_funded", "Fully funded"), ("full scholarship", "fully_funded", "Fully funded"),
           ("partial", "partially_funded", "Partial funding"), ("tuition waiver", "tuition_waiver", "Tuition waiver"))


def _norm(q):
    return re.sub(r"\s+", " ", (q or "").strip().lower())[:100]


def intents(q):
    """(country_code | "", funding_code | "", funding_label, rest_of_query). Whole-word matches only, so 'us' never matches inside a word."""
    text = " " + _norm(q) + " "
    code = ""
    names = sorted(((n.lower(), c) for c, n in C.NAMES.items()), key=lambda x: -len(x[0]))
    for name, c in [*names, *ALIASES.items()]:
        pad = " " + name + " "
        if pad in text:
            code = c if c in C.NAMES else ""
            text = text.replace(pad, " ", 1)
            if code:
                break
    fund, label = "", ""
    for phrase, fcode, flabel in FUNDING:
        if " " + phrase + " " in text:
            fund, label = fcode, flabel
            text = text.replace(" " + phrase + " ", " ", 1)
            break
    return code, fund, label, text.strip()


def _count(code, fund):
    sql, args = "SELECT COUNT(*) n FROM opportunities WHERE kind = 'scholarship' AND status = 'published'", []
    if code:
        sql += " AND country_code = ?"
        args.append(code)
    if fund:
        sql += " AND (',' || funding_types || ',') LIKE ?"
        args.append(f"%,{fund},%")
    return query(sql, tuple(args), one=True)["n"]


GENERIC = {"scholarship", "scholarships", "scholar", "study", "studies", "in", "for", "to", "abroad", "funding", "funded", "free", "the", "a", "and"}


def _listed(code, fund, ids=None):
    sql, args = "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' AND (deadline_utc IS NULL OR deadline_utc >= ?)", [iso_utc()]
    if code:
        sql += " AND country_code = ?"
        args.append(code)
    if fund:
        sql += " AND (',' || funding_types || ',') LIKE ?"
        args.append(f"%,{fund},%")
    sql += " ORDER BY CASE WHEN deadline_utc IS NULL THEN 1 ELSE 0 END, deadline_utc, id LIMIT 200"
    rows = [O.enrich(r, light=True) for r in query(sql, tuple(args))]
    return [o for o in rows if ids is None or o["id"] in ids]


# Subject words a student types, matched against the title and subject only. A passing mention in a long description
# ("some computer science") does not make a genome programme a computing one.
_COMPUTING = (r"comput(er|ing)\b|computational science|software|informatics|cyber|data (science|engineering|intensive)|"
              r"artificial intelligence|machine learning")
SUBJECTS = {name: _COMPUTING for name in ("computer science", "computing", "cs", "it", "software", "software engineering", "information technology")}
SUBJECTS.update({"ai": r"artificial intelligence|machine learning", "data science": r"data (science|engineering|intensive)"})

# The starting points offered on the compare page: the whole query must match.
QUICK = {"master's": ("(',' || education_levels || ',') LIKE ? OR (',' || education_levels || ',') LIKE ?", ("%,masters,%", "%,ms,%")),
         "open to pakistani students": ("eligible_countries LIKE ? OR eligible_countries LIKE ?", ("%,PK,%", "%,ALL,%")),
         "closing soon": ("deadline_utc IS NOT NULL AND deadline_utc < ?", None)}


def _open_scholarships(where="1", args=()):
    rows = query("SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' AND (deadline_utc IS NULL OR deadline_utc >= ?) "
                 f"AND ({where}) ORDER BY CASE WHEN deadline_utc IS NULL THEN 1 ELSE 0 END, deadline_utc, id", (iso_utc(), *args))
    return [O.enrich(r, light=True) for r in rows]


EVERYTHING = "all open"          # the compare page's "All scholarships" list: every open one, soonest deadline first


def _special(q):
    """Listings for a quick start or a subject word, or None when the query is neither."""
    if q == EVERYTHING:
        return _open_scholarships()
    if q in QUICK:
        where, args = QUICK[q]
        return _open_scholarships(where, args if args is not None else (iso_utc(utcnow() + timedelta(days=30)),))
    pattern = SUBJECTS.get(q)
    if not pattern:
        return None
    rx = re.compile(r"\b(?:" + pattern + ")", re.I)
    rows = _open_scholarships()
    named = [o for o in rows if rx.search(o["title"])]
    return named + [o for o in rows if o not in named and rx.search(o.get("field_of_study") or "")]


def search(q):
    """{"scholarships": [{id, title, organization, country, url}], "filters": [{label, url}]}.
    A country or funding word narrows the list to that country or funding type; any other words must match the record text."""
    q = _norm(q)
    out = {"scholarships": [], "filters": []}
    if len(q) < 2:
        return out
    special = _special(q)
    code, fund, flabel, rest = ("", "", "", q) if special is not None else intents(q)
    words = [w for w in rest.split() if w not in GENERIC]
    if special is not None:
        items = special
    elif code or fund:
        if words:
            found, _g = GR.search(" ".join(words), limit=200)
            items = _listed(code, fund, {o["id"] for o in found})
        else:
            items = _listed(code, fund)
    else:
        found, _g = GR.search(q, limit=60)
        items = [o for o in found if o["kind"] == "scholarship" and o["state"] != "closed"]
    for o in items if q == EVERYTHING else items[:LIMIT]:
        out["scholarships"].append({"id": o["id"], "title": o["title"], "organization": o["organization"], "country": o["country_name"] or "",
                                    "url": o["path"]})
    if (code or fund) and _count(code, fund):
        label = " \u00b7 ".join(x for x in (C.name(code), flabel) if x)
        params = "&".join(p for p in (f"country={code}" if code else "", f"funding={fund}" if fund else "") if p)
        out["filters"].append({"label": "Show scholarships: " + label, "url": "/scholarship-matcher/discover?" + params})
    return out
