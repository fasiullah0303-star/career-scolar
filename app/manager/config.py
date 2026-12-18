"""Constants and labels for Scholar Manager. No user data here."""

CATEGORIES = (("scholarship", "Scholarship"), ("research_internship", "Research internship"), ("university_job", "University job"), ("other", "Other"))
CATEGORY_KEYS = tuple(k for k, _ in CATEGORIES)

# One application status, chosen by the student. The keys are the values already stored (the database allows exactly these), so no record is rewritten:
# the labels are what changed. Older records are read through LEGACY_STATUS (planning is Not Started, under_review is Applied).
STATUSES = (("not_started", "Not Started"), ("in_progress", "Preparing"), ("ready_to_apply", "Ready to Apply"), ("submitted", "Applied"),
            ("interview", "Interview"), ("accepted", "Accepted"), ("rejected", "Rejected"), ("withdrawn", "Withdrawn"))
STATUS_KEYS = tuple(k for k, _ in STATUSES)
LEGACY_STATUS = {"planning": "not_started", "under_review": "submitted"}
STATUS_LABEL = {**dict(STATUSES), **{old: dict(STATUSES)[new] for old, new in LEGACY_STATUS.items()}}
STATUS_HELP = {
    "not_started": "You have saved it but have not begun preparing.",
    "in_progress": "You are gathering requirements, documents and tasks.",
    "ready_to_apply": "You decided it is ready. Apply on the official website.",
    "submitted": "You applied on the official website.",
    "interview": "You were invited to an interview or next round.",
    "accepted": "You received an offer or acceptance.",
    "rejected": "The application was not successful.",
    "withdrawn": "You decided not to continue.",
}
# Statuses that include their older equivalents (for filters and counts).
STATUS_GROUP = {"not_started": ("not_started", "planning"), "submitted": ("submitted", "under_review")}
ACTIVE_STATUSES = ("planning", "not_started", "in_progress", "ready_to_apply")
# Statuses after the application went out (or ended): readiness and checklist no longer apply.
SENT_STATUSES = ("submitted", "under_review", "interview", "accepted", "rejected")
CLOSED_STATUSES = ("accepted", "rejected", "withdrawn")


def canon(status):
    """The current name of a stored status (older records keep their stored value; they are only read through this)."""
    return LEGACY_STATUS.get(status, status)


DOC_CATEGORIES = (("cv", "CV / Resume"), ("sop", "Statement of Purpose"), ("transcript", "Academic Transcripts"), ("degree", "Degree Certificates"),
                  ("recommendation", "Recommendation Letters"), ("passport", "Passport"), ("language_certificate", "English Language Certificates"),
                  ("other", "Other Supporting Documents"))
DOC_CATEGORY_KEYS = tuple(k for k, _ in DOC_CATEGORIES)
DOC_LABEL = dict(DOC_CATEGORIES)

REQUIREMENT_KINDS = (("education_level", "Education level"), ("min_grade", "Minimum grade"), ("nationality", "Nationality"), ("country", "Country of residence"),
                     ("age", "Age"), ("subject", "Degree or subject"), ("language", "Language"), ("experience", "Experience"), ("other", "Other condition"))
REQUIREMENT_KEYS = tuple(k for k, _ in REQUIREMENT_KINDS)
KIND_LABEL = dict(REQUIREMENT_KINDS)

REMINDER_KINDS = (("deadline", "Deadline approaching"), ("missing_document", "Missing document"), ("incomplete_form", "Incomplete application form"),
                  ("document_review", "Pending document review"), ("follow_up", "Follow-up required"), ("custom", "Custom"))
REMINDER_KEYS = tuple(k for k, _ in REMINDER_KINDS)
PRIORITIES = ("low", "normal", "high")

# Readiness states (see readiness.py).
READY_STATES = ("not_started", "requirements_incomplete", "documents_incomplete", "needs_review", "ready_to_apply", "submitted")
READY_LABEL = {"not_started": "Not Started", "requirements_incomplete": "Requirements Incomplete", "documents_incomplete": "Documents Incomplete",
               "needs_review": "Needs Review", "ready_to_apply": "Ready to Apply", "submitted": "Submitted"}

DISCLAIMER = ("This assessment compares the requirements you entered with your profile. It cannot guarantee eligibility or acceptance: "
              "the provider decides, so confirm every requirement on the official website.")

MAX_TITLE = 160
MAX_NOTES = 4000
