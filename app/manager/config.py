"""Constants and labels for Scholar Manager. No user data here."""

CATEGORIES = (("scholarship", "Scholarship"), ("research_internship", "Research internship"), ("university_job", "University job"), ("other", "Other"))
CATEGORY_KEYS = tuple(k for k, _ in CATEGORIES)

STATUSES = (("planning", "Planning"), ("not_started", "Not Started"), ("in_progress", "In Progress"), ("ready_to_apply", "Ready to Apply"),
            ("submitted", "Submitted"), ("under_review", "Under Review"), ("interview", "Interview"), ("accepted", "Accepted"),
            ("rejected", "Rejected"), ("withdrawn", "Withdrawn"))
STATUS_KEYS = tuple(k for k, _ in STATUSES)
STATUS_LABEL = dict(STATUSES)
# Statuses after the application went out (or ended): readiness and checklist no longer apply.
SENT_STATUSES = ("submitted", "under_review", "interview", "accepted", "rejected")
CLOSED_STATUSES = ("accepted", "rejected", "withdrawn")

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
