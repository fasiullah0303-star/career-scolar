# Smart Scholarship Matcher and Scholar AI

Added to the existing site. Nothing in the existing pages, routes, tables or tests was removed.

## What it is
| Route | Purpose | Indexed |
|---|---|---|
| `/scholarship-matcher` | Landing page (leads to Discover) | yes (in the sitemap) |
| `/scholarship-matcher/discover` | Discover: the only matcher (matches, filters, search) | no |
| `/scholarship-matcher/discover/profile` | Profile form (saving opens Discover) | no |
| `/scholarship-matcher/discover/<id>` | Scholarship detail with "Your eligibility check" | no |
| `/scholarship-matcher/discover/saved` | Saved scholarships and the application tracker | no |
| `/scholarship-matcher/discover/compare` | 2 to 3 scholarships side by side | no |
| `/scholarship-matcher/discover/alerts` | Deadline reminders | no |
| `/scholarship-matcher/assistant` | Scholar AI chat | no |
| `/scholarship-matcher/{profile,results,dashboard,compare,scholarship/<id>}` | Old URLs: 301 to the matching Discover page | no |
| `POST /scholarship-matcher/api/discover` | Rule-based matching (CSRF, rate limited) | blocked in robots.txt |
| `POST /scholarship-matcher/api/ai/chat` | Scholar AI (CSRF, validated, limited) | blocked in robots.txt |
| `/admin/matcher` | AI settings, usage, data-quality gaps, health | admin login |

## Where student data lives
Profile, saved scholarships, application tracker and chats are in the visitor's browser (`localStorage`: `cs_profile`, `cs_saved`, `cs_apps`, `cs_ai_chats`, `cs_ai_active`).
The server stores no profile and no chat text. The new tables are `ai_usage_log` (sizes, status, error codes), `matcher_events` (a count per match run) and `eligibility_review` (admin data-completion record, no student data).
Retention (admin-editable in `/admin/matcher`): usage and event rows are pruned after `data_retention_days` (default 90, range 30-730) by `scholar_ai.usage.prune_if_due()` (at most once a day, from a match request) and by `flask --app wsgi prune-matcher [--days N] [--dry-run]`. Browser chats are never removed while open or used in the last 30 days; older chats are removed from the browser only after `chat_retention_days` (default 180, 0 = keep until the visitor deletes). "Delete my data on this device" on the Discover profile page clears everything from the device. The privacy page states these numbers from the settings.

## Matching (app/matcher)
Eligibility and preference are separate outputs. A preference score never changes eligibility.

**Eligibility statuses** (rules only, never AI): `eligible`, `likely_match`, `needs_verification`, `insufficient_information`, `not_eligible`.
* Core checks: deadline, degree level, nationality. Detail checks: qualification, marks, language, subject, age.
* Any failed check: Not eligible. Two or more core checks unknown: Insufficient information. One core unknown, or the record is not verified: Needs verification.
* **Eligible** only when the admin eligibility review is marked `complete` and every detail check passed on verified data. Otherwise a record with no failed check is **Likely match**.
* A missing student value or missing record value is "unknown", never a pass and never a zero.
* Nationality passes only for an explicit eligible list that includes the student, or `ALL`. "Open to international applicants" with no list stays unknown. A host-country national passes only when the record says international applicants are not eligible. `is_worldwide` is not used.
* Marks: a CGPA is compared only with a CGPA on the same scale, a percentage only with a percentage; there is no conversion. A blank minimum passes only on a completed review. Language: only "no test needed" passes; holding a test is reported as unknown because the minimum score is not compared.
* Education: school level (Matric / Grade 9-10), Intermediate, Undergraduate, Master's, PhD, Other. School-level students are never asked for university GPA; results awaited is a valid state and is reported as unknown for qualification checks, not as a fail.
* Age passes/fails only from the admin review (`age_policy`, bounds); an unknown policy is unknown.

**Preference score** (`scoring.py`, weights in `config.WEIGHTS`): Country 20, Education 15, Academic 20, Field 20, Funding 15, Language 10. A factor counts only if the student expressed a preference and the record states the fact; the score is points earned divided by points available, scaled to 0-100. No applicable factor gives "Not scored". Labels: Excellent (85+), Good (70+), Partial (50+), Low; fewer than two applicable factors cap the label at Partial. The detail page shows the breakdown table and an explanation.

**Paging.** `POST /scholarship-matcher/api/discover` takes `{profile, filters, sort, page, per_page}` (per_page <= 50) and returns `results, total, page, per_page, pages, has_more, summary, countries`. Filtering and sorting happen on the whole set before slicing, so Load more never repeats or skips a record and filters apply to all results. With `ids` it returns exactly those records (saved/tracked lists). Sorts: best, score, deadline, verified, funded (ties broken by id). Rate limit 120 requests / 10 min / visitor.

**Admin data-completion workflow** (`/admin/eligibility`): queue with tabs (all, not started, in progress, complete, ready) and search; one review form per scholarship (missing fields, official source URL, verification status, last verified date, age policy and bounds, notes, completion status). "Complete" is refused until the record is verified, has an official URL, eligible countries, education levels, a known language requirement, a known age policy and a deadline or rolling flag. Saves are audited. Only official sources should be entered; nothing is scraped.

Current data (seed): about 16 of 223 records have `eligible_countries`, 2 have `min_marks`, 44 have a known language requirement, none has an age policy and no review is complete, so **Eligible is currently 0 and most results read Needs verification or Likely match**. That is intentional; it rises as the admin completes reviews.

## Scholar AI (app/scholar_ai)
* Provider interface in `provider.py`; Groq implementation in `groq_client.py` (standard library, no SDK). Another provider = another class.
* `GROQ_API_KEY` is read from the server environment only. It is never rendered, logged or returned.
* Model: there is **no built-in default**. Scholar AI stays off until a model is chosen in Admin > Matcher (checked against Groq's live `/models` list on save; "Check available models" shows the list) or set in `GROQ_MODEL`. A model Groq later retires gives a calm "temporarily unavailable" message and shows as `model_unavailable` in the admin error list.
* Backup provider (optional, free only): `OPENROUTER_API_KEY` plus an ordered list of free models (Admin > Matcher, or `OPENROUTER_MODELS`). Groq is always tried first. When Groq is rate-limited, out of quota, slow or failing, `app/scholar_ai/orchestrator.py` tries up to two free OpenRouter models within one shared 40 s deadline (Gunicorn allows 60 s). Students never see which provider answered. Each provider and each backup model has its own cooldown in the shared table `ai_provider_state`; a resting provider is not called at all. If both fail, the student gets one honest message and the matching listings.
* Provider health (migration 017, table `ai_provider_health`): when Groq is slow or down (timeout, network, 5xx) and a backup can answer, Groq rests 10 s, then 20, 40, 80, 160, at most 300 s for every failure in a row. After the rest exactly one request (across all workers, one atomic update) checks Groq with a 6 s timeout while everyone else is served by the backup; one success makes Groq the first choice again. A rate limit (429) keeps using the provider's own Retry-After. Nothing is remembered per visitor or conversation, Groq stays the first choice whenever it is healthy, and without a usable backup nothing changes. While Groq has been answering fast, its timeout is shortened (6 s at least, four times its recent median, 12 s at most).
* Free only: a backup model id must end in `:free` (or be `openrouter/free`), is sent alone in the request (no fallback-model list), and must be listed with price 0 in OpenRouter's public model list when that list is readable. A 402 never leads to a retry; it switches the backup off for an hour.
* Privacy of the backup: the optional student profile is never sent to it. The chat text, the recent messages and the public listing details are. Free models are run by other companies under their own terms, so the privacy page does not promise that the backup is private.
* Free-tier limits are the provider's, not ours. OpenRouter documents 20 requests a minute for free models and 50 a day for accounts that have never bought credits (1000 a day after buying at least $10 of credits, which this project does not do). Keep "Backup daily request limit" below that. "Check backup allowance" reads the real number (free call) and keeps our cap at 80% of it.
* Reliability: 12 s per attempt, 20 s total budget, up to 2 retries on 429/5xx/timeouts/network errors (a `Retry-After` of 5 s or less is honoured); 400/401/403/404 are never retried. At most `AI_MAX_CONCURRENT` (default 2) requests run per worker process; others wait up to 3 s then get a "busy" reply without spending quota. With `--workers 2` that is at most 4 in flight, and gunicorn's 60 s timeout is never reached.
* Limits (admin-editable): daily total, per-visitor per hour.
* Scholarship facts in the prompt come from the database by id, never from the browser. Replies about a scholarship always end with the official source link and a "confirm on the official website" line, added by the server. The profile is sent only if the visitor ticks "Use my profile", only whitelisted fields; never name, email or institution.
* The AI explains and advises. Eligibility is only ever computed by the rules.
* Replies are not streamed (loading indicator and Stop button instead). Chats: new chat is isolated, search, rename, delete with confirm, retry, copy, mobile drawer.
* **Live Groq call has not been tested**: no key was available to this development session. Treat it as pending until the owner sets the key in Railway and runs the smoke test below.

## Deploying on Railway (not done; needs explicit approval)
1. Confirm a volume is mounted and `DATABASE_PATH` points into it (for example `/data/career_scholar.db`). Admin > System shows what the app sees.
2. **Back up first**: `flask --app wsgi backup` (copy the file off the volume too).
3. Set `GROQ_API_KEY` in Railway variables only; optionally `GROQ_MODEL` and `AI_MAX_CONCURRENT`. Then choose a model in Admin > Matcher.
4. Deploy. Migrations `014_matcher.sql` and `015_eligibility_review.sql` run at start and only create tables and an index (`IF NOT EXISTS`, safe to re-run). Nothing is altered or dropped.
5. Smoke test: `/`, `/scholarships`, `/jobs`, `/guides`, `/cv-builder`, `/sitemap.xml`, `/robots.txt`, the matcher pages, a profile run, Load more, one Scholar AI message, `/admin/matcher`, `/admin/eligibility`. Read the logs.

Rollback: redeploy the previous commit. Migrations 014/015 only add tables, so old code ignores them; they can stay (or be dropped by hand: `eligibility_review`, `matcher_events`, `ai_usage_log`). If anything touches data, stop the app, restore the pre-deploy backup file over `DATABASE_PATH`, and start the previous commit.

## Tests
`pytest` runs unit, API, migration, retention and admin tests. `tests/test_e2e_browser.py` (marker `e2e`) starts a seeded server with a fake Groq provider and drives Chromium via Playwright (`node tests/e2e/run.js`); it is skipped if node or Playwright is missing.

## Discover 2.0 (student experience)
Pages under `/scholarship-matcher/discover`: Discover (home), `/profile`, `/saved`, `/compare`, `/alerts`, and `/discover/<id>` (detail). All are noindex and in robots.txt. No accounts: the profile (`cs_profile`), saved ids, recently viewed ids, compare picks and on-device reminders live in the browser's localStorage only.
* `app/matcher/discover.py` is a presentation layer over the unchanged engine. The match percentage on a card is exactly `scoring.preference()` (None when no factor applies, or when there is no profile). Eligibility checks are shown separately as Confirmed and Not confirmed yet. Scholarships with a failed requirement, a passed deadline, no official-source check or a check older than 365 days are not listed.
* `POST /api/discover` modes: filters + sort + page, `id`, `ids`, `similar_to`, `compare`. `POST /api/discover/profile` validates a profile (nothing stored). `POST /api/discover/reminder` stores one email reminder.
* Email reminders: table `deadline_reminders` (migration 018). Run `flask --app wsgi send-reminders` daily (Railway cron; `--dry-run` to preview). A reminder is claimed (`sent_at`) before sending, so it is never emailed twice; without SMTP settings the command says so and the reminders stay queued. Rows are deleted a week after the deadline; every email has an unsubscribe link.
* The new entry point on the Matcher page ("Quick search") is controlled by the Admin > Matcher checkbox (`matcher_discover`, default off); the Discover pages work by URL regardless.

## Future tables (design only, not created)
Each has `id INTEGER PRIMARY KEY`, `created_at`, `updated_at` (UTC ISO text, like the rest of the schema).

| Table | Purpose | Keys and constraints | Retention |
|---|---|---|---|
| `users` | Student accounts | UNIQUE(email) | until the student deletes the account |
| `user_profiles` | Profile JSON per user | `user_id` FK UNIQUE | with the account |
| `saved_opportunities` | Saved listings | FK user_id, opportunity_id; UNIQUE(user_id, opportunity_id) | with the account |
| `applications` | Tracker rows | FK user_id, opportunity_id; status CHECK; UNIQUE(user_id, opportunity_id) | with the account |
| `ai_conversations`, `ai_messages` | Server-side chat history | message FK conversation_id; index (conversation_id, created_at) | with the account, or 12 months |
| `subscription_plans`, `subscriptions`, `feature_permissions` | Free / Pro / Premium limits | subscription FK user_id, plan_id; index (user_id, status) | while active plus legal retention |
| `payments`, `invoices`, `coupons`, `licenses` | Billing | payment unique on the provider's transaction id; no card data ever stored | as required by tax law |

Access only after verified confirmation from a payment provider (none is chosen). `ai_usage_log` can gain a nullable `user_id` for per-plan limits.

## Command palette and status island (Discover)

The separate Discover left rail is gone; navigation is a command palette
(`Ctrl/Cmd+K`, or the search pill) plus the existing mobile bottom bar.

- `POST /scholarship-matcher/api/discover/search` `{q}` → real published
  scholarships (max 6) and country/funding shortcuts that only appear when
  matching open scholarships exist (`app/matcher/palette.py`).
- `POST /scholarship-matcher/api/discover/status` `{profile, saved}` → counts for
  the status island: new matches (listed in last 14 days, real match only),
  saved scholarships with deadlines in 30 days, saved scholarships now closed.
  No profile → no match numbers; nothing is invented.
- The Discover page reads only `?country=XX&funding=…` from the address bar
  (palette shortcuts); the profile never goes into a URL.

### Palette and island are site-wide

From this version the palette pill and status island are in the main top bar of every page (not only Discover). The markup is
`templates/_palette.html`, the behaviour `static/js/palette.js`, the styles `static/css/futuristic.css`. See `docs/design-system.md`.
