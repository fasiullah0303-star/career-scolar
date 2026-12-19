"""Everything an owner may want to tune lives here: score weights, labels, wording.
Nothing in this file is data about a scholarship."""

# Preference score. Each factor is worth its weight only when it APPLIES to this student and this scholarship:
# the student gave a preference AND the scholarship record states the matching fact. Factors that do not apply are
# left out and the remaining weights are rescaled to 100, so unknown facts never earn free points.
WEIGHTS = {"country": 20, "education": 15, "academic": 20, "field": 20, "funding": 15, "language": 10, "university": 5}
FACTOR_LABELS = {"country": "Country", "education": "Education level", "academic": "Academic result", "field": "Field of study",
                 "funding": "Funding", "language": "Language", "university": "Preferred university"}

# Preference labels. They describe how well a scholarship fits what the student asked for. They are NOT a probability
# of winning and say nothing about eligibility. With a single applicable factor the label is capped at "Partial".
PREFERENCE_BANDS = ((85, "Excellent Preference Match"), (70, "Good Preference Match"), (50, "Partial Preference Match"), (0, "Low Preference Match"))
NOT_SCORED_LABEL = "Not scored (no applicable preferences)"
MIN_FACTORS_FOR_HIGH_LABEL = 2

# Eligibility statuses (also the result categories on the results page).
ELIGIBLE, LIKELY, NEEDS_VERIFICATION, INSUFFICIENT, NOT_ELIGIBLE = "eligible", "likely_match", "needs_verification", "insufficient_information", "not_eligible"
STATUS_ORDER = (ELIGIBLE, LIKELY, NEEDS_VERIFICATION, INSUFFICIENT, NOT_ELIGIBLE)
CATEGORY_LABELS = {ELIGIBLE: "Eligible", LIKELY: "Likely Match", NEEDS_VERIFICATION: "Needs Verification",
                   INSUFFICIENT: "Insufficient Information", NOT_ELIGIBLE: "Not Eligible"}
STATUS_LABELS = {
    ELIGIBLE: "Every requirement we hold for this scholarship is met and was checked on the official source",
    LIKELY: "The main requirements are met. Some details still need to be checked on the official page",
    NEEDS_VERIFICATION: "A key requirement is not stated in our records. Check the official page",
    INSUFFICIENT: "Our records do not say enough to judge this scholarship",
    NOT_ELIGIBLE: "A stated requirement is not met",
}

# Check results.
PASS, FAIL, UNKNOWN = "pass", "fail", "unknown"

# Checks that decide the status. The others are reported and can fail a student, but a pass is not required to reach Likely Match.
CORE_CHECKS = ("deadline", "degree", "nationality")
# Checks that must all PASS (with a confirmed, complete record) before a result may be called Eligible.
DETAIL_CHECKS = ("qualification", "marks", "language", "subject", "age")

DISCLAIMER = ("Likely match based on available information. Please confirm all requirements on the official scholarship website.")
SCORE_NOTE = ("The preference score shows how closely a scholarship fits what you asked for. It is not eligibility and it is not a chance of winning.")
