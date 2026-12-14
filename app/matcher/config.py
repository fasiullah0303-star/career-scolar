"""Everything an owner may want to tune lives here: score weights, category thresholds, wording.
Nothing in this file is data about a scholarship."""

# Preference score: points per factor. A factor the student left blank is dropped and the rest are rescaled to 100.
WEIGHTS = {"country": 25, "subject": 25, "funding": 20, "degree": 15, "language": 10, "research": 5}

# Strong Match needs an "eligible" status AND at least this preference score.
STRONG_MIN_SCORE = 70

# Statuses (eligibility) and categories (what the results page groups by).
ELIGIBLE, NOT_ELIGIBLE, NEEDS_VERIFICATION, INSUFFICIENT = "eligible", "not_eligible", "needs_verification", "insufficient_information"
STATUS_LABELS = {
    ELIGIBLE: "Meets the published criteria we could check",
    NOT_ELIGIBLE: "Not eligible",
    NEEDS_VERIFICATION: "Needs verification",
    INSUFFICIENT: "Not enough information",
}
STRONG, POSSIBLE = "strong", "possible"
CATEGORY_LABELS = {STRONG: "Strong Match", POSSIBLE: "Possible Match", NEEDS_VERIFICATION: "Needs Verification", NOT_ELIGIBLE: "Not Eligible"}

# Check results.
PASS, FAIL, UNKNOWN = "pass", "fail", "unknown"

# Checks that decide the status. The others are reported but only a FAIL on them changes the status.
CORE_CHECKS = ("deadline", "degree", "nationality")

DISCLAIMER = ("Likely match based on available information. Please confirm all requirements on the official scholarship website.")
