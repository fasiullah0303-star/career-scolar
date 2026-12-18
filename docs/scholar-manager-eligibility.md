# How Scholar Manager checks eligibility (method version 1)

1. Each requirement belongs to one opportunity and is one of: education level, minimum grade, nationality, country of residence, age,
   subject, language/test, experience, other. Requirements come from the user (or from facts a published listing states); nothing is invented.
2. Each requirement is compared with the user's profile and gets **Met**, **Not met** or **Cannot verify**, with a plain explanation,
   the evidence used and a next step. Missing profile data gives *Cannot verify*, never a guess.
3. Free-text ("other") conditions cannot be checked; the user may confirm them by hand. Self-confirmed items are labelled as such.
4. Overall result:
   * **Not eligible** - at least one stated requirement is clearly not met.
   * **Confirmed** - every requirement is met, the user marked the list complete, and none rely on self-confirmation.
   * **Estimated** - some requirements are met but the list is incomplete, unchecked or self-confirmed.
   * **Unknown** - nothing could be verified yet.
5. The number shown is "verified of total requirements entered". It is not a probability and never implies acceptance.
6. Documents are never read; the vault only tells the user whether a file is attached.
