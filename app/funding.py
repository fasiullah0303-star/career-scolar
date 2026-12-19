"""Structured funding facts and the one definition of what "fully funded" means.

Each scholarship has four facts: does it cover tuition, a living allowance, travel, insurance. Each is yes / partial / no /
not_stated (living can also be lump_sum). The label is computed from them:

    tuition + living allowance (stated)         -> Fully funded
    tuition only (the listing says nothing else) -> Tuition waiver
    tuition + a one-off sum                      -> Partial funding (EUR x)
    tuition covered, living allowance not stated -> Funding details not stated
    anything else with some funding              -> Partial funding

Facts are read from the listing's own funding text by cautious rules: when the text does not say, the fact is not_stated, never a
guess. A person can override any listing in seed/funding_overrides.json (source "reviewed"); an override always wins."""
import json
import re
from pathlib import Path

from .db import execute, query
from .utils import utcnow

SEED_DIR = Path(__file__).resolve().parent.parent / "seed"
FIELDS = ("covers_tuition", "covers_living", "living_amount", "living_period", "covers_travel", "covers_insurance")

FULLY, TUITION, PARTIAL, UNSTATED = "Fully funded", "Tuition waiver", "Partial funding", "Funding details not stated"
LABEL_CODE = {FULLY: "fully_funded", TUITION: "tuition_waiver", PARTIAL: "partially_funded"}

DEFINITIONS = [
    (FULLY, "The listing says it covers tuition (or the programme participation costs) and also pays a living allowance or stipend."),
    (TUITION, "The listing says it covers tuition only. No living allowance is paid."),
    (PARTIAL + " (amount)", "The listing pays a fixed one-off sum, or covers only part of the costs. The amount is shown when it is stated."),
    (UNSTATED, "Tuition is covered, but the listing does not say whether a living allowance is paid. Check the official page."),
]

_MONEY = r"(?:€|eur|usd|\$|£|gbp|sek|nok|dkk|chf|cad|aud)\s?\d[\d.,\s]*\d|\d[\d.,\s]*\d\s?(?:euros?|eur|sek|nok|dkk|gbp|usd|chf)"
_TUITION = re.compile(r"tuition|participation costs?|programme fees?|course fees?|fee waiver|exempt from (?:the )?(?:programme |tuition )?fees", re.I)
_TUITION_YES = re.compile(r"(?:full|entire|covers?|covered|waiv\w*|exempt\w*|paid|coverage|free of|no tuition)", re.I)
_TUITION_PART = re.compile(r"\d+\s?(?:%|percent|per cent)\s+(?:of\s+)?(?:the\s+)?tuition|tuition\s+(?:fee\s+)?(?:reduction|discount)|part of (?:the )?tuition|partial tuition|reduction", re.I)
_TUITION_ONLY = re.compile(r"tuition(?: fees?)? only|only (?:the )?tuition|covers? the tuition fees? only", re.I)
_LIVING = re.compile(r"monthly allowance|monthly stipend|living allowance|living cost|living expenses|stipend|maintenance|subsistence|a month|per month|/month|monthly", re.I)
_NOT_STATED = re.compile(r"(?:do(?:es)? not state|not stated|not specified|were not stated|unclear|confirm it with)", re.I)
_PERIOD = re.compile(r"(per|a|each|/)\s?(month|year|semester|week)|monthly|annual|yearly", re.I)


def _norm_amount(text):
    m = re.search(_MONEY, text, re.I)
    return re.sub(r"\s+", " ", m.group(0)).strip(" .,") if m else ""


def derive(coverage, funding_types=""):
    """The four funding facts read from the funding text. Anything the text does not say is not_stated."""
    t = (coverage or "").strip()
    f = {k: "not_stated" for k in FIELDS}
    f["living_amount"] = f["living_period"] = ""
    if not t:
        return f
    low = t.lower()
    sentences = re.split(r"(?<=[.;])\s+|\n+", t)
    # tuition
    if _TUITION_PART.search(t):
        f["covers_tuition"] = "partial"
    elif _TUITION.search(t) and (_TUITION_YES.search(t) or "fully_funded" in funding_types):
        f["covers_tuition"] = "yes"
    # living allowance
    for s in sentences:
        if not _LIVING.search(s):
            continue
        if _NOT_STATED.search(s) and not re.search(_MONEY, s, re.I):
            f["covers_living"] = "not_stated"
            continue
        amt = _norm_amount(s)
        if amt:
            f["living_amount"] = amt
            per = _PERIOD.search(s)
            if per:
                f["covers_living"], f["living_period"] = "yes", per.group(0).strip("/ ").lower()
            elif re.search(r"one[- ]time|lump|contribution|one-off|single", s, re.I):
                f["covers_living"] = "lump_sum"
            else:
                f["covers_living"] = "yes"
            break
        if re.search(r"monthly allowance|stipend|living allowance", s, re.I) and not _NOT_STATED.search(s):
            f["covers_living"] = "yes"
            break
    if _TUITION_ONLY.search(t) and f["covers_living"] in ("not_stated",):
        f["covers_living"] = "no"
    if re.search(r"travel", low) and not re.search(r"travel[^.]*not (?:covered|included)", low):
        f["covers_travel"] = "yes"
    if "insurance" in low:
        f["covers_insurance"] = "yes"
    return f


def label(f):
    """(label, detail) computed from the four facts. detail is "" or the amount for a lump sum."""
    t, liv = f.get("covers_tuition", "not_stated"), f.get("covers_living", "not_stated")
    amt = f.get("living_amount", "")
    if t == "yes" and liv == "yes":
        return FULLY, ""
    if t == "yes" and liv == "lump_sum":
        return PARTIAL, amt
    if t == "yes" and liv == "no":
        return TUITION, ""
    if t == "yes":
        return UNSTATED, ""
    if t == "partial" or liv in ("yes", "lump_sum"):
        return PARTIAL, amt
    return "", ""


def display(f):
    lab, amt = label(f)
    return f"{lab} ({amt})" if lab == PARTIAL and amt else lab


def overrides():
    path = SEED_DIR / "funding_overrides.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _types(row):
    return row["funding_types"] or ""


def plan(rows=None):
    """What the funding facts and labels would be for every scholarship. Returns a list of dicts and writes nothing."""
    over = overrides()
    out = []
    rows = rows if rows is not None else query("SELECT id, slug, title, funding_types, funding_coverage FROM opportunities WHERE kind = 'scholarship'")
    for r in rows:
        if r["slug"] in over:
            f = {k: "not_stated" for k in FIELDS}
            f["living_amount"] = f["living_period"] = ""
            f.update({k: v for k, v in over[r["slug"]].items() if k in FIELDS})
            source = "reviewed"
        else:
            f, source = derive(r["funding_coverage"], _types(r)), "derived"
        lab, amt = label(f)
        codes = [c for c in _types(r).strip(",").split(",") if c]
        current = FULLY if "fully_funded" in codes else TUITION if "tuition_waiver" in codes else PARTIAL if "partially_funded" in codes else ""
        # Text reading may confirm a "Fully funded" label or take it away, but it never hands it out: a promotion to Fully funded
        # needs a person's reviewed override, because a wrong "fully funded" can cost a student an application.
        effective = lab if (lab != FULLY or current == FULLY or source == "reviewed") else ""
        if effective == UNSTATED and current == TUITION and source != "reviewed":
            effective = TUITION        # an editor-labelled tuition waiver whose text is silent about living costs stays a tuition waiver
        out.append({"id": r["id"], "slug": r["slug"], "title": r["title"], "facts": f, "source": source, "label": lab, "amount": amt,
                    "current": current, "codes": codes, "effective": effective,
                    "suggested_promotion": lab == FULLY and current != FULLY and source != "reviewed",
                    "changed": bool(effective) and effective != current and not (effective == UNSTATED and not current)})
    return out


def _new_codes(codes, lab, facts=None):
    codes = [c for c in codes if c]
    if lab == FULLY:
        add, drop = "fully_funded", ("partially_funded",)
    elif lab == TUITION:
        add, drop = "tuition_waiver", ("fully_funded", "partially_funded")
    elif lab == PARTIAL:
        add, drop = "partially_funded", ("fully_funded",) + (("tuition_waiver",) if (facts or {}).get("covers_tuition") == "partial" else ())
    elif lab == UNSTATED:
        add, drop = None, ("fully_funded",)
    else:
        return codes
    codes = [c for c in codes if c not in drop]
    if add and add not in codes:
        codes.append(add)
    return codes


def apply():
    """Store the facts and make funding_types agree with the computed label. Returns the list of listings whose label changed."""
    now = utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    changes = []
    for p in plan():
        f = p["facts"]
        execute("INSERT INTO opportunity_funding (opportunity_id, covers_tuition, covers_living, living_amount, living_period, covers_travel, "
                "covers_insurance, source, updated_at) VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(opportunity_id) DO UPDATE SET "
                "covers_tuition=excluded.covers_tuition, covers_living=excluded.covers_living, living_amount=excluded.living_amount, "
                "living_period=excluded.living_period, covers_travel=excluded.covers_travel, covers_insurance=excluded.covers_insurance, "
                "source=excluded.source, updated_at=excluded.updated_at",
                (p["id"], f["covers_tuition"], f["covers_living"], f["living_amount"], f["living_period"], f["covers_travel"],
                 f["covers_insurance"], p["source"], now))
        new = _new_codes(p["codes"], p["effective"], p["facts"])
        if new != p["codes"]:
            execute("UPDATE opportunities SET funding_types = ? WHERE id = ?", ("," + ",".join(new) + ",", p["id"]))
            changes.append(p)
    return changes


def for_listing(opp_id):
    r = query("SELECT * FROM opportunity_funding WHERE opportunity_id = ?", (opp_id,), one=True)
    return dict(r) if r else None


def contradictions():
    """Listings whose stored funding label disagrees with their funding facts (run after apply(); should be empty)."""
    bad = []
    rows = {r["id"]: r for r in query("SELECT id, slug, title, funding_types FROM opportunities WHERE kind = 'scholarship'")}
    for r in query("SELECT * FROM opportunity_funding"):
        lab, _ = label(dict(r))
        row = rows.get(r["opportunity_id"])
        if not row:
            continue
        ft = _types(row)
        if "fully_funded" in ft and lab != FULLY:
            bad.append({"id": row["id"], "slug": row["slug"], "title": row["title"], "problem": f"labelled Fully funded but the facts give '{lab or 'no label'}'"})
    return bad
