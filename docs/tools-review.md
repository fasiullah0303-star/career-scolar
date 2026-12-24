# Tools review: CV Builder, Scholarship Matcher, Scholar Manager (24 December 2026)

Each tool was run in a real browser (Chromium, desktop and phone width) against a local copy of the site seeded from the current listings. Nothing on the live database was touched. Network requests and console errors were recorded during every flow.

## What was tested and what happened

| Tool | Flow tested | Result |
|---|---|---|
| CV Builder (`/cv-builder`) | typed name, title, e-mail, profile; changed theme (executive, tech, creative, classic); reloaded | Live A4 preview updates, the page-fit indicator works, the text is still there after a reload (browser storage), no horizontal scroll on a phone, no console errors. No request carries the typed text anywhere. |
| Scholarship Matcher (`/scholarship-matcher`) | opened Start Matching, saved a profile with missing answers, then a full profile (Pakistan, master's, bachelor's completed) | Missing answers give a clear inline message. A complete profile returns 169 matching open scholarships with a match percentage and the official link; the header badge shows the new matches. The profile is sent to the server only to compute the result and is not stored (an anonymous count of match runs is kept). |
| Scholar Manager (`/scholar-manager`) | opened all eight sections, added an opportunity by hand, went back to the dashboard, reloaded | All sections open, the opportunity appears on the dashboard and survives a reload, no console errors. On the live site `/account/login` is 404, so the Manager runs in its default local mode: the workspace lives in the visitor's browser and the server only computes results in memory. |

Scholar AI (the chat assistant) needs a provider key; it was not exercised live here. Its tests (history, failover, security, retrieval) all pass.

## Problems found and fixed in this branch

1. **The CV Builder asked Google for fonts before any consent.** `/cv-builder` was the only public page that requested `fonts.googleapis.com`, while the cookie banner says nothing from Google loads until the visitor chooses. The five font families it uses (DM Sans, Inter 300, JetBrains Mono, Lora, Playfair Display, all open-licence) are now served from this site (`app/static/fonts/cv/`, `app/static/css/cv-fonts.css`, licence note included). Before the change the other five public pages tested (home, Matcher, Manager, a country page, guides) already requested no external host; after it the CV Builder page requests none either (browser check), and a test now fails if any public template names a third-party font host. The Cookie Policy and Privacy Policy said "the CV builder loads Google Fonts"; both now say no page does, and their "Last updated" date is 24 December 2026.
2. **The Privacy Policy did not mention Scholar Manager.** It now states what stays in the browser, what is sent to the server for each action (processed in memory, not saved), what the Manager assistant receives (a summary of the visitor's own records, never document contents) and that the free backup model never receives it. The wording was checked against `app/manager/local.py`, `assistant.py` and `insights.py`.
3. **The CV Builder page was a form with little text.** It now has a short explanation of how it works, how to choose a theme, what to put in a CV for a scholarship or research application (with links to four existing guides), a data note and three questions. The new section is hidden when the CV is printed to PDF (checked in print mode).

## Left as it is, for your decision

- `/scholar-manager` is a JavaScript app; its server-rendered HTML is about 24 words. It is excluded in `robots.txt` and is not in the sitemap, so it is not something a crawler judges as a content page. It is linked in the site menu, so a reviewer who clicks it sees a working tool, not a blank page (checked).
- The tools have no accounts, so there is no sign-in to review. If you want cloud sync later, `MANAGER_MODE=accounts` exists but is off.

## Tests

`tests/test_tools_pages.py` (new) covers: no public template asks a third party for fonts; every font file exists; the CV page explanation and print rule; the policies' Manager and font wording; the Matcher's privacy claim. `tests/test_consent.py` was updated for the new font behaviour.
