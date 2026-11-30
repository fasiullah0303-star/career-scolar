"""Controlled vocabularies used by filters, forms and validation.

Codes are stored in the database; labels are shown to people. Multi-value
fields are stored as comma-wrapped strings (",phd,masters,") so a single
LIKE '%,code,%' matches one code exactly.
"""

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
    ("verified", "Verified"),
    ("partially_verified", "Partially verified"),
    ("awaiting", "Awaiting verification"),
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

SCHOLARSHIP_SORTS = [("recent", "Most recent"), ("deadline", "Deadline approaching"), ("match", "Best match")]
JOB_SORTS = SCHOLARSHIP_SORTS

TIMEZONES = [
    ("Asia/Karachi", "Pakistan time (PKT)"),
    ("Asia/Kolkata", "India time (IST)"),
    ("Europe/London", "UK time"),
    ("Europe/Zurich", "Central European time (CET/CEST)"),
    ("Asia/Hong_Kong", "Hong Kong time (HKT)"),
    ("Asia/Riyadh", "Saudi Arabia time (AST)"),
    ("Asia/Dubai", "UAE time (GST)"),
    ("Asia/Shanghai", "China time (CST)"),
    ("Europe/Istanbul", "Türkiye time (TRT)"),
    ("America/New_York", "US Eastern time"),
    ("America/Los_Angeles", "US Pacific time"),
    ("America/Toronto", "Canada Eastern time"),
    ("Australia/Sydney", "Australia Eastern time"),
    ("UTC", "UTC"),
]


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
