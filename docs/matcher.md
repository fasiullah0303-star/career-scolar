# Smart Scholarship Matcher and Scholar AI

Added to the existing site. Nothing in the existing pages, routes, tables or tests was removed.

## What it is
| Route | Purpose | Indexed |
|---|---|---|
| `/scholarship-matcher` | Landing page | yes (in the sitemap) |
| `/scholarship-matcher/profile` | 7-step profile wizard | no |
| `/scholarship-matcher/results` | Matches with filters, sort, compare | no |
| `/scholarship-matcher/scholarship/<id>` | Eligibility breakdown for one scholarship | no |
| `/scholarship-matcher/dashboard` | Summary, deadlines, tracker, real charts | no |
| `/scholarship-matcher/compare` | 2 to 3 scholarships side by side | no |
| `/scholarship-matcher/assistant` | Scholar AI chat | no |
| `POST /scholarship-matcher/api/match` | Rule-based matching (CSRF, rate limited) | blocked in robots.txt |
| `POST /scholarship-matcher/api/ai/chat` | Scholar AI (CSRF, validated, limited) | blocked in robots.txt |
| `/admin/matcher` | AI settings, usage, data-quality gaps, health | admin login |

## Where student data lives
Profile, saved scholarships, application tracker and chats are in the visitor's browser (`localStorage`: `cs_profile`, `cs_saved`, `cs_apps`, `cs_ai_chats`).
The server stores no profile and no chat text. The only new tables are `ai_usage_log` (sizes, status, error codes) and `matcher_events` (a count per match run), both pruned after 90 days (`scholar_ai.usage.prune`).
"Delete my data" on the dashboard clears all of it from the device.

## Matching (app/matcher)
Eligibility and preference are separate outputs. A preference score never changes eligibility.

Core checks (decide the status): deadline, degree level, nationality. Other checks (qualification for the degree level, minimum marks, language, subject, age) are reported; only a failed one changes the status.

* Any failed check: **Not eligible**.
* Otherwise, two or more core checks unknown: **Not enough information**; one unknown, or a listing that is not fully verified: **Needs verification**.
* Otherwise **Eligible on the criteria we could check** (never "confirmed").
* Category: Strong Match = eligible and score >= `STRONG_MIN_SCORE` (70); Possible Match = eligible below that; Needs Verification; Not Eligible. Weights and thresholds are in `app/matcher/config.py`.

What the data can and cannot support (224 seeded scholarships): `eligible_countries` is filled for 14, `min_marks` for 2, `language_req` is `unknown` for 180, and there is no age column. So most results honestly read "Needs verification" on those points.

**Nationality rule:** it passes only when the record has an explicit eligible list that includes the student, or `ALL`. "Open to international applicants" with no list is *not* proof (many such awards exclude EU/EEA or other regions), so it stays "Needs verification" with a note to check the official page. `is_worldwide` only means "no single host country" and is not used for nationality. Until `eligible_countries` is filled in the admin, few listings can reach "Eligible". Filling these fields in the admin makes matching more precise; the admin page lists the gaps.
Grades: a CGPA is only compared with a CGPA on the same scale, a percentage with a percentage. Anything else is "not compared". Free-text minimums with several different numbers are never parsed.

## Scholar AI (app/scholar_ai)
* Provider interface in `provider.py`; Groq implementation in `groq_client.py` (standard library, no SDK). Another provider = another class.
* `GROQ_API_KEY` is read from the server environment only. It is never rendered, logged or returned.
* Model: there is **no built-in default** (Groq retires models, so a name in the code can silently break every chat). Scholar AI stays off until a model is chosen in Admin > Matcher (it is checked against Groq's live `/models` list when you save, and "Check available models" shows the list) or set in `GROQ_MODEL`. A model Groq later retires gives a calm "temporarily unavailable" message to students and shows as `model_unavailable` in the admin error list.
* Limits (admin-editable): daily total, per-visitor per hour. Timeout 20 s, 2 retries with backoff on 429/5xx/timeouts.
* Scholarship facts in the prompt come from the database by id, never from the browser. The profile is sent only if the visitor ticks "Use my profile", and only whitelisted fields.
* The AI explains and advises. Eligibility is only ever computed by the rules.
* Replies are not streamed (a loading indicator and a Stop button are used instead).

## Deploying on Railway (not done yet)
1. Confirm in the Railway dashboard that a volume is mounted and `DATABASE_PATH` points into it (for example `/data/career_scholar.db`). Admin > System shows what the app sees.
2. Take a backup first: `flask --app wsgi backup`.
3. Set `GROQ_API_KEY` in Railway variables only, then choose a model in Admin > Matcher (or set `GROQ_MODEL`). Without a model Scholar AI stays off.
4. Deploy. Migration `014_matcher.sql` runs at start and only creates two tables.
5. Smoke test: `/`, `/scholarships`, `/jobs`, `/guides`, `/cv-builder`, `/sitemap.xml`, `/robots.txt`, the matcher pages, a profile run, one Scholar AI message, `/admin/matcher`. Read the logs.

Rollback: redeploy the previous commit. Migration 014 only adds tables, so old code ignores them; they can stay or be dropped by hand. If anything touches data, restore the pre-deploy backup.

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
