# Information needed before adding DAAD, Chevening and Fulbright listings

I will not write these listings from memory. For each programme, please send the official page link and the exact text or
facts below. Anything you do not send will be left blank and shown as "not stated". Please send **one row per programme**:
for example, DAAD has several programmes (e.g. Development-Related Postgraduate Courses, Study Scholarships for Master's
Graduates, Research Grants for Doctoral Candidates) and each needs its own listing.

## For every programme (DAAD, Chevening, Fulbright)

| # | What I need | Why |
|---|---|---|
| 1 | Exact official programme name | Title of the listing |
| 2 | Official programme page link (the page that describes it) | "Official source" link and verification |
| 3 | Official application link or portal (if different) | "Apply" button |
| 4 | Who runs it (organisation name) | Organisation field |
| 5 | Country or countries of study | Country filters |
| 6 | Degree level(s): Master's / PhD / research / other | Level filters |
| 7 | Subjects: all subjects, or the exact list | "All subjects" badge and Matcher |
| 8 | Who can apply: nationalities (exact list, or "all countries", or "Pakistan is / is not eligible") | Nationality filter and Matcher |
| 9 | Eligibility rules in the programme's own words (minimum grade, work experience, age, language, other) | Eligibility section; I will copy, not rewrite the rules |
| 10 | What it pays for, exactly as written: tuition, monthly amount (with currency and period), travel, insurance, other | Funding facts and the computed label (Fully funded / Partial / Tuition waiver) |
| 11 | Deadline: date, time of day and time zone as written on the official page; or "opens on …"; or "rolling" | Deadline box (no guessing the time zone) |
| 12 | Current application round (for example "2027/28 intake"), and whether the page says the next round is not announced | Round label and "closed / next call" wording |
| 13 | Required documents list as written | Documents section |
| 14 | Language requirement (IELTS/TOEFL/German etc.) with the minimum scores if stated | Language filter |
| 15 | The date you checked the page | "Last checked" label |

## Extra questions per programme

**DAAD**
- Which DAAD programme(s) exactly? (Each programme has different rules and deadlines.)
- Is the programme page for Pakistani applicants specific (country-specific lists exist for some DAAD programmes)? If yes, send that page.
- For development-related courses: the list of eligible countries as published.

**Chevening**
- Confirm the current cycle and the published opening and closing dates and time zone.
- The list of eligible countries (Pakistan is expected to be on it, but I need the official statement).
- Whether the page states work-experience requirement and the "two-year return to home country" rule.

**Fulbright**
- Fulbright runs separately in each country. Which one? (For example the Pakistan programme run through USEFP.) Send that country's page.
- Which category: Master's, PhD, Visiting Researcher, other.
- The country-specific deadline (they differ by country).

## What I will do once I have this

1. Add the listings through the normal import path as **"awaiting verification"**, so nothing is shown as checked until you confirm.
2. Fill the structured funding fields only from what you send; unclear points stay "not stated".
3. Run `flask data-audit` and the tests, and show you the new listings for review before anything is published.

Nothing will be added without your confirmation.
