"""Scholar AI reads Scholar Career's own listings; it never answers "which scholarships?" from the model's memory.

Everything here is deterministic and rule based (no AI): what the student is asking for, which published listings fit,
which listing "the first one" / "it" means. The model only receives the few matching records as plain text and is told
to use nothing else. Nothing here writes to the database. Student text is only matched against fixed word lists and
the country list; it is never put into SQL."""
import re

from .. import countries as C
from .. import opportunities as O
from .. import taxonomy as T
from ..db import query
from ..utils import parse_iso

MAX_RESULTS = 6          # never more records than this go to the model
DEFAULT_RESULTS = 4
HISTORY_USER_TURNS = 4   # earlier student messages that still count when reading what the student wants

NO_MATCH = ("I couldn't find a suitable verified listing in Scholar Career's current opportunities. I can still explain other "
            "possible funding routes, but I will distinguish them from verified listings.")

# ---------------------------------------------------------------- what the student wants

ALIASES = {"uk": "GB", "u.k.": "GB", "britain": "GB", "england": "GB", "scotland": "GB", "usa": "US", "u.s.a": "US", "america": "US",
           "uae": "AE", "emirates": "AE", "holland": "NL", "turkiye": "TR", "turkey": "TR", "south korea": "KR", "korea": "KR",
           "russia": "RU", "czech republic": "CZ", "ivory coast": "CI"}
DEMONYMS = {"german": "DE", "french": "FR", "british": "GB", "american": "US", "canadian": "CA", "australian": "AU", "dutch": "NL",
            "swedish": "SE", "italian": "IT", "finnish": "FI", "belgian": "BE", "irish": "IE", "danish": "DK", "norwegian": "NO",
            "swiss": "CH", "austrian": "AT", "spanish": "ES", "japanese": "JP", "chinese": "CN", "turkish": "TR", "korean": "KR",
            "polish": "PL", "hungarian": "HU", "singaporean": "SG", "malaysian": "MY"}
NATIONALITIES = {"pakistani": "PK", "indian": "IN", "bangladeshi": "BD", "nigerian": "NG", "egyptian": "EG", "kenyan": "KE",
                 "ghanaian": "GH", "nepali": "NP", "afghan": "AF", "iranian": "IR", "iraqi": "IQ"}
_INDEX = None


def _index():
    """[(name, code)] longest name first, so "south korea" wins over "korea"."""
    global _INDEX
    if _INDEX is None:
        names = {n.lower(): c for c, n in C.COUNTRIES if "(" not in n and len(n) > 3}
        names.update(ALIASES)
        names.update(DEMONYMS)
        _INDEX = sorted(names.items(), key=lambda kv: -len(kv[0]))
    return _INDEX


def destination_and_nationality(text):
    """(destination_code or None, nationality_code or None) read from one student message."""
    t = " " + re.sub(r"\s+", " ", (text or "").lower()) + " "
    nat = None
    for dem, code in NATIONALITIES.items():
        if re.search(r"(?<![a-z])" + dem + r"(?![a-z])", t) and re.search(r"(?:i am|i'm|im|being|am a|am an|a|an)\s+" + dem, t):
            nat = code
    dest = None
    taken = []
    for name, code in _index():
        for m in re.finditer(r"(?<![a-z])" + re.escape(name) + r"(?![a-z])", t):
            if any(s <= m.start() < e for s, e in taken):
                continue   # inside a longer name already matched
            taken.append((m.start(), m.end()))
            if re.search(r"(?:i am from|i'm from|im from|i come from|citizen of|national of|passport of|passport is|resident of|living in)\s*$", t[max(0, m.start() - 20):m.start()]):
                nat = nat or code
            elif dest is None or m.start() > dest[0]:
                dest = (m.start(), code)
    return (dest[1] if dest else None), nat


DEGREES = [("phd", r"\b(?:phd|ph\.d|doctorate|doctoral)\b"),
           ("postdoc", r"\b(?:postdoc\w*|post-doc\w*)\b"),
           ("masters", r"\b(?:master'?s?|msc|m\.sc|ms|mphil|m\.phil|postgraduate)\b"),
           ("undergrad", r"\b(?:bachelor'?s?|undergrad\w*|bsc|b\.sc|bs)\b")]
FIELDS = {"computer science": ("computer", "software", "informatics", "data science", "artificial intelligence"),
          "engineering": ("engineer", "mechanical", "electrical", "civil"),
          "medicine and health": ("medic", "health", "nursing", "pharma"),
          "business": ("business", "management", "mba", "economics", "finance"),
          "law": ("law", "legal"), "natural sciences": ("physics", "chemistry", "biology", "mathematic"),
          "social sciences": ("social science", "political", "sociolog", "psycholog", "education"),
          "arts and humanities": ("humanit", "history", "literature", "architecture", "design"),
          "agriculture and environment": ("agricultur", "environment", "climate", "energy")}
NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
SEARCH_WORDS = re.compile(r"scholarships?|fellowships?|bursar(?:y|ies)|funded|funding|\bgrants?\b|stipend|tuition[- ]free|اسکالرشپ|منحة|منح|छात्रवृत्ति|奖学金|bourses?|\bbecas?\b|stipendium|beasiswa|\bbolsas?\b|burs\b", re.I)
ASK_WORDS = re.compile(r"\b(?:find|show|list|suggest|recommend|give|which|search|available|dhoond\w*|dhund\w*|batao|bata do|dikhao|konsi|konsa)\b", re.I)
# A question about one scholarship's details ("when is the deadline for this scholarship?") is not a request for a list.
DETAIL_QUESTION = re.compile(r"\b(?:deadline|last date|documents?|requirements?|eligib\w+|how (?:do|to|can|should)|kaise|ielts|toefl|visa|sop|apply)\b|آخری تاریخ|الموعد|आखिरी|截止|date limite|postuler", re.I)
PLURAL = re.compile(r"scholarships|fellowships|bursaries|opportunities|options|grants|بورسيات|منح|اسکالرشپس|छात्रवृत्तियां|奖学金", re.I)
HISTORICAL = re.compile(r"\b(?:past|previous|last year|expired|closed|old|historical|archive)\b", re.I)


def wanted_count(text):
    t = (text or "").lower()
    m = re.search(r"\b(\d{1,2}|" + "|".join(NUMBER_WORDS) + r")\s+(?:\w+\s+){0,3}?(?:scholarships?|fellowships?|options?|opportunit\w+)\b", t)
    if m:
        n = int(m.group(1)) if m.group(1).isdigit() else NUMBER_WORDS[m.group(1)]
        return max(1, min(n, MAX_RESULTS))
    return None


class Want:
    """What the student asked for, merged over the recent student messages; the newest message wins."""

    def __init__(self):
        self.country = self.degree = self.field = self.nationality = None
        self.fully_funded = False
        self.count = None
        self.historical = False

    def as_dict(self):
        return {k: v for k, v in self.__dict__.items() if v}


def read_wants(user_texts):
    w = Want()
    texts = list(user_texts)
    for i, text in enumerate(texts):   # oldest first, so a later message overrides an earlier one
        t = " " + (text or "").lower() + " "
        dest, nat = destination_and_nationality(text)
        w.country = dest or w.country
        w.nationality = nat or w.nationality
        for code, rx in DEGREES:
            if re.search(rx, t):
                w.degree = code
                break
        for field, words in FIELDS.items():
            if any(x in t for x in words):
                w.field = field
        if re.search(r"fully[- ]funded|full[- ]funding|full scholarship|full[- ]ride|100% ?funded", t):
            w.fully_funded = True
        n = wanted_count(text)
        if n:
            w.count = n
        if i == len(texts) - 1:
            w.historical = bool(HISTORICAL.search(t))
    return w


def is_search(latest, earlier_user_texts=()):
    """True when the latest message asks for scholarships. A short answer to our own question ("Master's.") continues the
    search the student started in the last few messages. A plain "what is ..." question is not a search."""
    t = latest or ""
    low = t.lower()
    if SEARCH_WORDS.search(t):
        has_filter = bool(destination_and_nationality(t)[0] or any(re.search(rx, low) for _c, rx in DEGREES) or re.search(r"fully[- ]funded", low))
        question = bool(re.match(r"\s*(?:what|why|how|who)\b", low)) and not re.search(r"\b(?:available|are there|can i find)\b", low)
        if DETAIL_QUESTION.search(t) and not PLURAL.search(t) and not has_filter:
            return False
        return (bool(ASK_WORDS.search(t)) or has_filter) and not (question and not has_filter)
    if len(t.split()) <= 8:
        recent = list(earlier_user_texts)[-HISTORY_USER_TURNS:]
        if any(SEARCH_WORDS.search(x) and ASK_WORDS.search(x) for x in recent):
            w = read_wants([t])
            return bool(w.country or w.degree or w.fully_funded or w.field)
    return False


# ---------------------------------------------------------------- search

LEVEL_CODES = {"masters": {"masters", "ms", "mphil"}, "phd": {"phd"}, "undergrad": {"undergrad", "bs"}, "postdoc": {"postdoc"}}


def search(w, profile=None, limit=None):
    """(records, notes). Only published scholarships; closed ones are left out unless the student asked about past ones.
    Each record is an enriched dict, with a rule-based "eligibility" entry when a nationality is known."""
    from ..matcher import engine as E
    from ..matcher import review as R
    limit = max(1, min(limit or w.count or DEFAULT_RESULTS, MAX_RESULTS))
    sql, args = "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published'", []
    if w.country:
        sql += " AND (country_code = ? OR other_countries LIKE ?)"
        args += [w.country, f"%,{w.country},%"]
    rows = list(query(sql, tuple(args)))
    reviews = R.load([r["id"] for r in rows]) if rows else {}
    levels = LEVEL_CODES.get(w.degree)
    notes = {"considered": len(rows), "excluded_closed": 0, "excluded_level": 0, "excluded_funding": 0, "excluded_ineligible": 0}
    prof = dict(profile or {})
    if w.nationality and not prof.get("nationality"):
        prof["nationality"] = w.nationality
    if w.degree and not prof.get("desired_degree"):
        prof["desired_degree"] = {"masters": "masters", "phd": "phd", "undergrad": "undergrad", "postdoc": "postdoc"}[w.degree]
    out = []
    for row in rows:
        o = O.enrich(row, light=True)
        if o["state"] == "closed" and not w.historical:
            notes["excluded_closed"] += 1
            continue
        if levels and not (set(T.split_multi(o["education_levels"])) & levels):
            notes["excluded_level"] += 1
            continue
        if w.fully_funded and "fully_funded" not in T.split_multi(o["funding_types"]):
            notes["excluded_funding"] += 1
            continue
        o["review"] = reviews.get(o["id"]) or R.default()
        if prof.get("nationality"):
            res = E.evaluate(o, prof)
            o["rule_check"] = {"status": res["status"], "label": res["category_label"], "reason": res["status_reason"]}
            if res["status"] == "not_eligible" and not w.historical:
                notes["excluded_ineligible"] += 1
                continue
        o["rank"] = _rank(o, w)
        out.append(o)
    out.sort(key=lambda o: o["rank"])
    return out[:limit], notes


def _rank(o, w):
    """Lower is better: destination first, open before closing before unannounced, checked records, then field fit."""
    score = 0 if (not w.country or o["country_code"] == w.country) else 3     # a multi-country listing ranks after a local one
    score += {"open": 0, "closing": 0, "upcoming": 1, "unknown": 3, "closed": 5}.get(o["state"], 3) if not w.historical else (0 if o["state"] == "closed" else 4)
    score += {"verified": 0, "partially_verified": 1}.get(o["verification_status"], 2)
    if w.field:
        text = " ".join([o["field_of_study"] or "", o["title"] or "", o["summary"] or ""]).lower()
        score += 0 if any(x in text for x in FIELDS[w.field]) else 1
    score += {"eligible": -2, "likely_match": -1}.get((o.get("rule_check") or {}).get("status"), 0)
    return (score, o["deadline_utc"] or "9999", o["title"])


# ---------------------------------------------------------------- "the first one", "it", "that university"

ORDINALS = [(0, r"\b(?:first|1st|number 1|no\.? ?1|#1|pehla|pehli|pehle)\b|اول|पहला|第一"),
            (1, r"\b(?:second|2nd|number 2|no\.? ?2|#2|dusra|dusri|doosra)\b|دوسرا|दूसरा|第二"),
            (2, r"\b(?:third|3rd|number 3|no\.? ?3|#3|teesra|teesri)\b|تیسرا|तीसरा|第三"),
            (3, r"\b(?:fourth|4th|number 4|#4)\b"), (4, r"\b(?:fifth|5th|number 5|#5)\b"),
            (-1, r"\b(?:last one|last scholarship|final one|akhri)\b|آخری")]
PRONOUN = re.compile(r"\b(?:it|its|it's|this|that|this one|that one|the scholarship|the university|the opportunity|"
                     r"iska|iski|uska|uski|yeh|ye|woh|wo|is scholarship|us scholarship)\b", re.I)
ALL_REF = re.compile(r"\b(?:compare|both|all of them|all three|them|these|those|which is better|konsa behtar)\b", re.I)


def has_ordinal(text):
    return any(re.search(rx, (text or "").lower()) for _i, rx in ORDINALS)


def resolve(text, shown, focus):
    """What the student's latest message refers to among the listings shown earlier in this chat.
    shown: ids in the order they were listed; focus: the id discussed last, or None.
    Returns (ids, ambiguous). ids is [] when the message refers to none of them."""
    t = (text or "").lower()
    if not shown:
        return ([focus] if focus and PRONOUN.search(t) else []), False
    picked = []
    for idx, rx in ORDINALS:
        if re.search(rx, t):
            try:
                picked.append(shown[idx])
            except IndexError:
                return [], True    # "the fifth one" when only three were listed: ask, never guess
    if picked:
        return list(dict.fromkeys(picked)), False
    if ALL_REF.search(t) and len(shown) > 1:
        return list(shown[:3]), False
    if PRONOUN.search(t):
        if focus in shown:
            return [focus], False
        if len(shown) == 1:
            return [shown[0]], False
        return [], True            # several listings and no way to know which: one short question
    return [], False


def by_ids(ids, profile=None):
    """Published scholarships with these ids, in the order given (ids come from the browser: only existing ones count)."""
    from ..matcher import engine as E
    from ..matcher import review as R
    clean = [i for i in ids if isinstance(i, int) and not isinstance(i, bool)][:MAX_RESULTS]
    if not clean:
        return []
    rows = {r["id"]: r for r in query("SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' AND id IN (%s)" % ",".join("?" * len(clean)), tuple(clean))}
    reviews = R.load(list(rows))
    out = []
    for i in clean:
        if i in rows:
            o = O.enrich(rows[i], light=True)
            o["review"] = reviews.get(i) or R.default()
            if profile and profile.get("nationality"):
                res = E.evaluate(o, profile)
                o["rule_check"] = {"status": res["status"], "label": res["category_label"], "reason": res["status_reason"]}
            out.append(o)
    return out


# ---------------------------------------------------------------- text for the model

def _clip(text, n):
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + " ..."


def cutoff_text(o):
    """When the deadline really ends, in words: a date-only deadline runs to the end of that day anywhere on Earth."""
    end = parse_iso(o["deadline_utc"]) if o.get("deadline_utc") else None
    if not end:
        return "time not stated"
    return f"closes {end.day} {end.strftime('%b %Y %H:%M')} UTC" + ("" if o.get("deadline_time") else ", the end of that day anywhere on Earth")


def deadline_line(o):
    """The deadline with where it comes from and when it really ends. Never says "open" without a stored, current date."""
    if not o["deadline_date"]:
        return "Rolling applications (no fixed date in our listing); confirm on the official site" if o.get("rolling") else "Deadline not available in our record"
    src = ("copied from our listing, which was checked on the official site on " + o["verified_human"]) if o["verification_status"] == "verified" and o["verified_human"] \
        else "copied from our listing, NOT yet confirmed on the official site"
    status = {"open": "open", "closing": "closing soon", "upcoming": "not open yet", "closed": "CLOSED (historical)", "unknown": "unknown"}[o["state"]]
    return f"{o['deadline_human']} ({cutoff_text(o)}); {src}; status: {status}"


def listing_block(o, n=None):
    status = {"verified": "checked on the official site" + (" on " + o["verified_human"] if o["verified_human"] else ""),
              "partially_verified": "partly checked, some details not published yet"}.get(o["verification_status"], "NOT yet checked on the official site")
    nat = "any nationality (stated by the source)" if o["eligible_all"] else ", ".join(o["eligible_names"])
    where = o["country_name"] + (" (also: " + ", ".join(o["other_country_names"]) + ")" if o["other_country_names"] else "")
    rows = [("Title", o["title"]), ("Organization", o["organization"]), ("Destination country", where),
            ("Degree levels", ", ".join(o["levels"])), ("Funding", ", ".join(o["funding"])), ("What is covered", _clip(o["funding_coverage"], 200)),
            ("Field", o["field_of_study"]), ("Language requirement", o["language_label"] + (": " + _clip(o["language_details"], 160) if o["language_details"] else "")),
            ("Minimum marks stated", o["min_marks"]), ("Eligible nationalities stated", nat), ("International applicants", T.label(T.INTL_ELIGIBLE, o["international_eligible"])),
            ("Eligibility as listed", _clip(o["eligibility"], 300)), ("Deadline", deadline_line(o)), ("Our record", status),
            ("Official link", "(the system adds it under your answer)")]
    e = o.get("rule_check")
    if e:
        rows.append(("Rule-based check for this student", f"{e['label']}: {e['reason']}"))
    return (f"[{n}] " if n else "") + "\n".join(f"{k}: {v if v not in (None, '') else 'Not specified'}" for k, v in rows)


def search_block(records, w):
    asked = ", ".join(f"{k}={v}" for k, v in w.as_dict().items() if k not in ("count", "historical")) or "no filters"
    lines = [f"LISTING SEARCH RESULT (Scholar Career's own listings were searched just now; criteria read from the chat: {asked})."]
    if not records:
        lines.append("RESULT: no matching listing. Say, in the student's language, that you could not find a suitable verified listing in Scholar Career's "
                     f"current opportunities. Suggested wording: \"{NO_MATCH}\" Do not name any specific scholarship as if it were a listing, do not write a link, and do not invent one.")
        if w.country:
            lines.append(f"You may add general routes to study in {C.name(w.country)}, clearly labelled 'General guidance, not a Scholar Career listing', with no amounts, dates or links.")
        return "\n".join(lines)
    short = w.count and len(records) < w.count
    lines.append(f"RESULT: {len(records)} listing(s)" + (f" (the student asked for {w.count})" if w.count else "") + ". Present ONLY these, numbered as below. "
                 + (f"The student asked for {w.count} but only {len(records)} suitable listing(s) exist: say so plainly and never add another scholarship. " if short else "")
                 + "For each one give its name, the level and funding it states, its eligibility and language points as listed, and its deadline with the wording given. "
                   "Write no web address yourself: the system adds the official links under your answer.")
    return "\n\n".join(lines + [listing_block(o, i) for i, o in enumerate(records, 1)])


def focus_block(records):
    head = ("The student's message refers to the listing(s) below (resolved by the system from the earlier answer). "
            "Answer about exactly these; facts come from these records only.")
    return head + "\n\n" + "\n\n".join(listing_block(o, i if len(records) > 1 else None) for i, o in enumerate(records, 1))


def links_footer(records, site, official_label="Official link"):
    """Fixed lines added under the answer: the listing's own page and its official link, taken from the database."""
    out = []
    for i, o in enumerate(records, 1):
        official = o["application_url"] or o["official_source_url"] or ""
        parts = [f"{i}. **{o['title']}**" + (f" ({o['organization']})" if o["organization"] else "")]
        if site:
            parts.append(f"[Scholar Career listing]({site.rstrip('/') + o['path']})")
        if official:
            parts.append(f"[{official_label}]({official})")
        out.append(" · ".join(parts))
    return out


def norm_url(u):
    u = (u or "").strip().rstrip(".,;:!?)»”\"'")
    return re.sub(r"^https?://(?:www\.)?", "", u, flags=re.I).rstrip("/").lower()


def allowed_urls(records, site):
    urls = set()
    for o in records:
        for u in (o.get("application_url"), o.get("official_source_url")):
            if u:
                urls.add(norm_url(u))
        if site:
            urls.add(norm_url(site.rstrip("/") + o["path"]))
    return urls


_MD_LINK = re.compile(r"\[([^\]]*)\]\((https?://[^\s)]+)\)")
_BARE = re.compile(r"https?://[^\s<>()\[\]]+", re.I)


def scrub_urls(text, allowed, site_host=""):
    """Remove every web address that is not an official link of a listing in this answer (or this website). The model must
    never put a link from its own memory in front of a student: an unrelated or invented link looks like a verified one."""
    def ok(u):
        n = norm_url(u)
        return n in allowed or bool(site_host and n.startswith(site_host.lower()))

    text = _MD_LINK.sub(lambda m: m.group(0) if ok(m.group(2)) else m.group(1), text)
    return _BARE.sub(lambda m: m.group(0) if ok(m.group(0)) else "", text)


# ---------------------------------------------------------------- named listings must exist

_STOP = {"the", "and", "for", "from", "with", "scholarship", "scholarships", "programme", "program", "award", "awards", "fellowship",
         "fund", "grant", "master", "masters", "msc", "phd", "international", "students", "student", "joint", "degree", "full", "tuition"}
_NAMED = re.compile(r"scholarship|fellowship|programme|program|award|grant|bursary|stipend|chevening|fulbright|daad|erasmus|epos|studienkolleg", re.I)
_HONEST = re.compile(r"not (?:currently )?(?:in|on|listed|part of)|isn't (?:in|listed)|is not listed|no (?:listing|record)|official (?:website|page|site)|check the", re.I)
_PREP_COURSE = re.compile(r"studienkolleg|foundation year|preparatory (?:course|year)|pathway programme", re.I)
_LISTED_CLAIM = re.compile(r"(?:currently )?listed (?:in|on) our (?:directory|database|site|website)", re.I)
_ITEM = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s+(?P<body>.+)$")
_BOLD = re.compile(r"\*\*([^*]{3,120})\*\*")


def _sig(text):
    return {w for w in re.findall(r"[a-z0-9]{3,}", (text or "").lower()) if w not in _STOP}


def _titles():
    from .. import opportunities  # noqa: F401  (kept lazy: this module is imported before the app is ready)
    from ..db import query
    return [(_sig(r["title"] + " " + (r["organization"] or "")), r["title"]) for r in
            query("SELECT title, organization FROM opportunities WHERE status = 'published' AND kind = 'scholarship'")]


def exists_in_directory(name, titles=None):
    """True when a named award matches a real published scholarship: most of its distinctive words appear in one listing's title or organisation."""
    want = _sig(name)
    if not want:
        return True                      # nothing distinctive to check
    for have, _title in (titles if titles is not None else _titles()):
        if len(want & have) / len(want) >= 0.6:
            return True
    return False


def verify_named(text, extra_known=()):
    """Remove list items that name an award or programme we do not list, and strip claims that something is "listed in our directory".
    Returns (clean_text, removed_names). Lines that already say the item is not listed, or that point to an official site, are kept.
    extra_known: names (for example the records given to the model) that are known to exist."""
    titles = _titles()
    titles += [(_sig(n), n) for n in extra_known]
    out, removed = [], []
    for line in text.split("\n"):
        m = _ITEM.match(line)
        if m and not _HONEST.search(line):
            body = m.group("body")
            bold = _BOLD.search(body)
            name = (bold.group(1) if bold else re.split(r"[:\u2013\u2014]| - ", body, maxsplit=1)[0]).strip()
            if _PREP_COURSE.search(name):
                removed.append(name)
                continue
            if _NAMED.search(name) and not exists_in_directory(name, titles):
                removed.append(name)
                continue
        out.append(_LISTED_CLAIM.sub("available", line) if _LISTED_CLAIM.search(line) and not _HONEST.search(line) else line)
    clean = "\n".join(out)
    if removed:
        clean = clean.rstrip() + ("\n\nI left out " + str(len(removed)) + " suggestion" + ("s" if len(removed) > 1 else "") +
                                  " that I could not match to a listing in our directory. Please check the funder's official website for those.")
    return clean, removed
