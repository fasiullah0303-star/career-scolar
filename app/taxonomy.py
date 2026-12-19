"""Controlled vocabularies used by filters, forms and validation.

Codes are stored in the database; labels are shown to people. Multi-value
fields are stored as comma-wrapped strings (",phd,masters,") so a single
LIKE '%,code,%' matches one code exactly.
"""
import re

EDU_LEVELS = [
    ("grade9", "Grade 9"),
    ("matric", "Grade 10 / Matric"),
    ("inter1", "First year / Intermediate"),
    ("inter2", "Second year / Intermediate"),
    ("undergrad", "Undergraduate / Bachelor's"),
    ("bs", "BS"),
    ("masters", "Master's"),
    ("ms", "MS"),
    ("mphil", "MPhil"),
    ("phd", "PhD"),
    ("postdoc", "Postdoctoral"),
    ("other", "Other"),
]

FUNDING_TYPES = [
    ("fully_funded", "Fully funded"),
    ("partially_funded", "Partially funded"),
    ("tuition_waiver", "Tuition fee waiver"),
    ("merit", "Merit-based"),
    ("need", "Need-based"),
    ("research", "Research funding"),
    ("government", "Government scholarship"),
    ("university", "University scholarship"),
    ("other", "Other"),
]

LANGUAGE_REQS = [
    ("ielts_required", "IELTS required"),
    ("ielts_not_required", "IELTS not required"),
    ("toefl_required", "TOEFL required"),
    ("other_english", "Other English-language tests"),
    ("other_language", "Other language requirements"),
    ("none", "No language test required"),
    ("unknown", "Language requirement unknown"),
]

JOB_CATEGORIES = [
    ("faculty", "Faculty and teaching"),
    ("phd", "Doctoral (PhD) positions"),
    ("postdoc", "Postdoctoral and research"),
    ("research_software", "Research software and data"),
    ("technical", "Technical and laboratory"),
    ("administration", "Administration and management"),
    ("internship", "Internship or student programme"),
    ("other", "Other"),
]

EMPLOYMENT_TYPES = [
    ("full_time", "Full-time"),
    ("part_time", "Part-time"),
    ("contract", "Contract / fixed-term"),
    ("internship", "Internship"),
]

EXPERIENCE_LEVELS = [
    ("student", "Current student"),
    ("fresh", "Fresh graduate"),
    ("early", "Early career (0 to 3 years)"),
    ("mid", "Mid career (3 to 7 years)"),
    ("senior", "Senior (7+ years)"),
    ("unknown", "Not stated"),
]

QUALIFICATIONS = [
    ("student", "Enrolled student"),
    ("intermediate", "Intermediate / Grade 12"),
    ("bachelors", "Bachelor's degree"),
    ("masters", "Master's degree"),
    ("phd", "PhD"),
    ("other", "Other / not stated"),
]

INTL_ELIGIBLE = [("yes", "Yes"), ("no", "No"), ("unknown", "Not stated")]

VERIFICATION = [
    ("verified", "Checked on the official website"),
    ("partially_verified", "Some details not published yet"),
    ("awaiting", "Not checked yet"),
]

# Short labels for cards and badges
VERIFICATION_SHORT = {"verified": "Checked", "partially_verified": "Some details pending", "awaiting": "Not checked yet"}

# Simple education-level groups for the basic filter; each expands to the detailed codes.
LEVEL_GROUPS = [
    ("g_school", "School and Intermediate", ["grade9", "matric", "inter1", "inter2"]),
    ("g_bachelors", "Bachelor's / BS", ["undergrad", "bs"]),
    ("g_masters", "Master's / MS / MPhil", ["masters", "ms", "mphil"]),
    ("g_phd", "PhD", ["phd"]),
    ("g_postdoc", "Postdoc", ["postdoc"]),
    ("g_other", "Other / not stated", ["other"]),
]

STATUSES = [
    ("pending", "Pending approval"),
    ("published", "Published"),
    ("rejected", "Rejected"),
    ("needs_verification", "Needs verification"),
    ("duplicate", "Duplicate detected"),
]

GUIDE_CATEGORIES = [("scholarship", "Scholarship guide"), ("career", "Career guide")]

PUBLISHED_WITHIN = [("7", "Last 7 days"), ("15", "Last 15 days"), ("30", "Last 30 days"), ("90", "Last 90 days")]

SCHOLARSHIP_SORTS = [("match", "Most relevant"), ("recent", "Newest"), ("deadline", "Deadline: soonest"), ("updated", "Recently updated")]
HOME_SORTS = [("featured", "Featured first"), ("recent", "Newest"), ("deadline", "Deadline: soonest"), ("updated", "Recently updated")]
JOB_SORTS = SCHOLARSHIP_SORTS

TIMEZONES = [
    ("Asia/Karachi", "Pakistan time (PKT)"),  # long labels for the admin form; TZ_SHORT is used on pages
    ("Asia/Kolkata", "India time (IST)"),
    ("Europe/London", "UK time"),
    ("Europe/Zurich", "Central European time (CET/CEST)"),
    ("Europe/Lisbon", "Western European time (WET/WEST)"),
    ("Asia/Hong_Kong", "Hong Kong time (HKT)"),
    ("Asia/Riyadh", "Saudi Arabia time (AST)"),
    ("Asia/Dubai", "UAE time (GST)"),
    ("Asia/Shanghai", "China time (CST)"),
    ("Europe/Istanbul", "Türkiye time (TRT)"),
    ("America/New_York", "US Eastern time"),
    ("America/Los_Angeles", "US Pacific time"),
    ("America/Toronto", "Canada Eastern time"),
    ("Australia/Sydney", "Australia Eastern time"),
    # Zones that existing listings already use. Without them the edit form could not keep the stored zone.
    ("Europe/Amsterdam", "Netherlands time (CET/CEST)"),
    ("Europe/Berlin", "Germany time (CET/CEST)"),
    ("Europe/Paris", "France time (CET/CEST)"),
    ("Europe/Helsinki", "Finland time (EET/EEST)"),
    ("Asia/Tokyo", "Japan time (JST)"),
    ("Asia/Seoul", "Korea time (KST)"),
    ("Asia/Singapore", "Singapore time (SGT)"),
    ("Etc/GMT-1", "UTC+1"),
    ("Etc/GMT-2", "UTC+2"),
    ("Etc/GMT-8", "UTC+8 (for example Taiwan)"),
    ("UTC", "UTC"),
]


TZ_SHORT = {
    "Asia/Karachi": "Pakistan time", "Asia/Kolkata": "India time", "Europe/London": "UK time", "Europe/Zurich": "Central European time", "Europe/Lisbon": "Western European time (WET)",
    "Asia/Hong_Kong": "Hong Kong time", "Asia/Riyadh": "Saudi time", "Asia/Dubai": "UAE time", "Asia/Shanghai": "China time",
    "Europe/Istanbul": "Türkiye time", "America/New_York": "US Eastern time", "America/Los_Angeles": "US Pacific time",
    "America/Toronto": "Canada Eastern time", "Australia/Sydney": "Sydney time", "UTC": "UTC",
    "Europe/Amsterdam": "Amsterdam time", "Europe/Berlin": "Berlin time", "Europe/Paris": "Paris time",
    "Europe/Helsinki": "Helsinki time", "Asia/Tokyo": "Tokyo time", "Asia/Seoul": "Seoul time", "Asia/Singapore": "Singapore time",
}


def tz_display(code):
    """Readable name of a deadline time zone for visitors; never a raw IANA code such as "Etc/GMT-8".

    Etc/GMT+N zones use the POSIX sign (Etc/GMT-8 is UTC+8), so the sign is flipped here."""
    if not code:
        return ""
    if code in TZ_SHORT:
        return TZ_SHORT[code]
    m = re.fullmatch(r"Etc/GMT([+-])(\d{1,2})", code)
    if m:
        hours = int(m.group(2))
        if hours == 0:
            return "UTC"
        return f"UTC{'-' if m.group(1) == '+' else '+'}{hours}"
    for c, name in TIMEZONES:
        if c == code:
            return name
    city = code.split("/")[-1].replace("_", " ")
    return f"{city} time"


def label(options, code, default=""):
    for c, name in options:
        if c == code:
            return name
    return default or code or ""


def codes(options):
    return {c for c, _ in options}


def split_multi(value):
    return [v for v in (value or "").strip(",").split(",") if v]


def join_multi(values, allowed):
    clean = [v for v in values if v in allowed]
    return ("," + ",".join(dict.fromkeys(clean)) + ",") if clean else ""
