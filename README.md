# Scholar Career

**Scholarships. Jobs. Your Next Opportunity.**

Scholar Career lists scholarships, university jobs and research internships. Every listing links to its official source. It is built for students and early-career researchers around the world, and the site is in English.

This is **Phase 1**: the public website, the admin panel, the database and the SEO foundation. Visitors do not need an account. Only the admin panel has a login.

---

## 1. What is inside

| Part | What it does |
|---|---|
| Home page | Hero search, scholarship shortcuts, latest jobs, closing-soon list, browse by country, guides, FAQ, email-alert sign-up |
| Scholarships `/scholarships` | Search and filters: country, education level, funding type, language test, field, open/closed, publish date, deadline. Sort by newest, deadline or best match |
| Jobs `/jobs` | Search and filters: category, job type, experience, qualification, remote, fresh graduates, salary shown |
| Detail pages | Key facts, eligibility, benefits, how to apply, documents, official links, verification box, "report a problem" form, related listings |
| Archive | Closed listings stay visible (marked closed and hidden from search engines) |
| Saved | Visitors can save listings in their own browser, no account needed |
| CV Builder `/cv-builder` | Runs fully in the browser; "Save as PDF" uses the print dialog. Nothing is uploaded |
| Guides `/guides` | 27 original guides written for this site, each 800+ words, with a table of contents |
| Legal pages | About, FAQ, Privacy, Terms, Disclaimer, Cookies, Copyright, Contact |
| SEO | Unique titles and descriptions, canonical URLs, Open Graph, JSON-LD, `sitemap.xml`, `robots.txt`, `ads.txt` (only when an AdSense ID is set) |
| Admin `/admin` | Dashboard, add/edit/publish listings, duplicate warnings, guides, reports, messages, subscribers (CSV export), settings, error log, audit log |

**Stack:** Python 3.11+, Flask 3, SQLite, gunicorn. No JavaScript framework and no build step.

---

## 2. Run it on your computer

```bash
cd career-scholar
python -m venv .venv
# Windows: .venv\Scripts\activate      Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt

flask --app wsgi seed           # creates the database and loads the starting listings and guides
flask --app wsgi create-admin   # asks for your email and a password (12+ characters)
flask --app wsgi run            # open http://127.0.0.1:5000
```

The admin panel is at `http://127.0.0.1:5000/admin`.

To run the tests:

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

---

## 3. Environment variables

Copy `.env.example` to `.env` and fill it in, **or** set the same names in your host's dashboard. The app reads `.env` by itself. If a value is set in both places, the dashboard value is used. Never commit `.env` to GitHub; it is already in `.gitignore`.

| Name | Needed? | What to put |
|---|---|---|
| `APP_ENV` | Yes, on the live site | `production` |
| `SECRET_KEY` | Yes, on the live site | A long random string. Make one with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. In production the app refuses to start without it |
| `SITE_URL` | Yes | Your public address, e.g. `https://www.careerscholar.pk` (no slash at the end). Used in the sitemap, `robots.txt`, canonical links and share previews. Use the same host (with or without `www`) that your site redirects to. With `APP_ENV=production` the app **refuses to start** if this is missing or points to `localhost`, so a sitemap with the wrong address is never published; `http://` is upgraded to `https://` |
| `DATABASE_PATH` | Recommended | Full path to the database file. It **must** be on storage that survives restarts |
| `BACKUP_DIR` | Optional | Folder for `flask backup` copies |
| `TRUST_PROXY` | Optional | `1` behind PythonAnywhere, Render, Railway or Nginx (default). `0` if the app faces the internet directly |
| `AI_TRAINING_CRAWLERS` | Optional | `allow` (default) or `block`. Decides whether AI **model-training** crawlers (GPTBot, Google-Extended, ClaudeBot) may read the public pages. AI **search** crawlers (OAI-SearchBot, PerplexityBot, Claude-SearchBot, Bingbot, Googlebot) are always allowed, so listings can still be found and cited by answer engines. See `docs/ai-search-visibility.md` |
| `INDEXNOW_ENABLED` | Optional | `1` switches IndexNow on (default off). Needs `SITE_URL` to be a public https address. Tells Bing and other IndexNow engines when a public page changes; it does not submit to Google. See `docs/ai-search-visibility.md` section 6 |
| `INDEXNOW_KEY` | Optional | Your own IndexNow key (8-128 letters, digits or dashes). If unset, a stable key is derived from `SECRET_KEY`. The key file is served at `/<key>.txt` only while IndexNow is on |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Optional | For hosts without a console (Railway, Render). If no admin exists yet, this admin is created on start. The password needs 12+ characters. Remove `ADMIN_PASSWORD` after your first login. If an admin already exists, these are ignored unless you also set `ADMIN_RESET=yes` for one deploy: then that email becomes the **only** admin with that password and all other admin accounts are removed. Remove `ADMIN_RESET` and `ADMIN_PASSWORD` afterwards |
| `GROQ_API_KEY` | For Scholar AI | Your Groq API key. Set it **only** in the host's variables (never in code, never in the browser, never in GitHub). Without it Scholar AI stays off and says so. The Matcher itself does not need it |
| `GROQ_MODEL` | For Scholar AI | The Groq model id to use, when you prefer a variable to the admin page. There is **no built-in default**, because Groq retires models: choose one in Admin > Matcher > "Check available models" (it is checked against Groq's live list) or set this. Without a model Scholar AI stays off |
| `OPENROUTER_API_KEY` | Optional (backup) | Key of a **free** OpenRouter account, used only when Groq is rate-limited, out of quota or failing. Set it **only** in the host's variables. Without it Scholar AI simply has no backup. Never buy credits for it: only models whose id ends in `:free` (or `openrouter/free`) are ever called |
| `OPENROUTER_MODELS` | Optional (backup) | Ordered, comma-separated list of free OpenRouter model ids (at most 4), when you prefer a variable to the admin page. There is **no built-in default**: free lists change, so check them in Admin > Matcher > "Check backup models". Without a free model the backup stays off |
| `AI_MAX_CONCURRENT` | Optional | How many Scholar AI answers one server process may generate at the same time (default `2`; the Procfile runs 2 processes with 4 threads each, so at most 4 of 8 threads can be busy with AI). Extra chats get a calm "busy, try again" |
| `SEED_ON_START` | Optional | `1` (default): a brand-new database is filled with the launch listings and guides on first start. `0`: start empty |

Google AdSense, Google Analytics, Search Console, the site owner name, contact email and postal address are **not** environment variables. You set them in **Admin → Settings**.

---

## 4. Deploy it

SQLite keeps everything in one file, so the host must give you a **persistent disk**. Hosts that wipe files on each deploy will lose your listings.

### Option A: PythonAnywhere (simplest)

Replace `USERNAME` below with your PythonAnywhere username.

1. Create a free **Beginner** account at pythonanywhere.com. Your site address will be `https://USERNAME.pythonanywhere.com`.
2. **Files** tab → *Upload a file* → choose `career-scholar.zip`. It goes into `/home/USERNAME/`.
3. **Consoles** tab → *Bash*. Run:
   ```bash
   unzip career-scholar.zip
   cd ~/career-scholar
   mkvirtualenv --python=/usr/bin/python3.13 cs
   pip install -r requirements.txt
   python -c "import secrets; print(secrets.token_urlsafe(48))"   # copy this long string
   cp .env.example .env
   nano .env
   ```
   In `.env`, set these lines, then save with **Ctrl+O**, **Enter**, **Ctrl+X**:
   ```
   APP_ENV=production
   SECRET_KEY=paste-the-long-string-here
   SITE_URL=https://USERNAME.pythonanywhere.com
   DATABASE_PATH=/home/USERNAME/career-scholar/instance/career_scholar.db
   BACKUP_DIR=/home/USERNAME/career-scholar/backups
   TRUST_PROXY=1
   ```
   Then load the listings and make your admin login:
   ```bash
   flask --app wsgi seed
   flask --app wsgi create-admin
   ```
4. **Web** tab → *Add a new web app* → *Next* → *Manual configuration* → *Python 3.13* → *Next*.
   - **Virtualenv:** type `cs` and press Enter.
   - **WSGI configuration file:** click the link, delete everything in it, paste this and press *Save*:
     ```python
     import sys
     path = "/home/USERNAME/career-scholar"
     if path not in sys.path:
         sys.path.insert(0, path)
     from wsgi import app as application
     ```
   - **Static files:** URL `/static/`, Directory `/home/USERNAME/career-scholar/app/static/`.
   - **Force HTTPS:** turn it on.
5. Press the green **Reload** button. Open your site, then `/admin` to log in.

If you see an error page, open the **Error log** link on the Web tab; the last lines say what went wrong.

**Free plan limits (as of late 2026):**
- A free web app stops after 1 month unless you log in and press the button on the Web tab that extends it. PythonAnywhere emails you before it stops.
- Free accounts made after mid-January 2026 have no scheduled tasks. Back up by hand (see section 5).
- Free accounts have 100 CPU-seconds a day for consoles. The website itself does not use this.
- Your own domain and scheduled tasks need the paid **Developer** plan.

### Option B: Railway

1. Put the project on GitHub. `requirements.txt`, `Procfile`, `wsgi.py` and the `app` folder must be at the **top level** of the repo, not inside another folder. If they are inside a folder, set **Settings → Root Directory** in Railway to that folder (for example `/career-scholar`).
2. In Railway: **New Project → Deploy from GitHub repo** → choose the repo. Railway finds Python from `requirements.txt` and the start command from `Procfile`.
3. **Add a volume** (this keeps your database safe between deploys): right-click the project canvas, or press Ctrl+K, choose *Volume*, pick this service, and set the mount path to `/data`.
4. **Variables** tab → *Raw Editor* → paste and fill in:
   ```
   APP_ENV=production
   SECRET_KEY=a-long-random-string
   SITE_URL=https://your-app.up.railway.app
   DATABASE_PATH=/data/career_scholar.db
   BACKUP_DIR=/data/backups
   TRUST_PROXY=1
   ADMIN_EMAIL=you@example.com
   ADMIN_PASSWORD=a-password-of-12-or-more-characters
   ```
5. **Settings → Networking → Generate Domain**. Put that address in `SITE_URL`, then redeploy.
6. On first start, the app loads the listings and guides, and creates your admin login from `ADMIN_EMAIL`/`ADMIN_PASSWORD`. The Deploy Logs show "New database: loaded 23 listings" and "First admin account created". After you have logged in, **delete `ADMIN_PASSWORD`** from the Variables. Your login keeps working, and changing these variables later never replaces an existing admin.

Render works the same way: a web service, a persistent disk mounted at `/data`, and the same variables.

### Option C: Your own VPS

Run gunicorn behind Nginx with a free Let's Encrypt certificate. Point Nginx's `/static/` location at `app/static/`. The steps are the same as Option B; the disk is already persistent.

### After any deploy

- Set `SITE_URL` to the real address, then open `/sitemap.xml` and check the links.
- Fill in **Admin → Settings**: owner name, contact email and postal address. The legal pages use these.
- Read the legal pages (Privacy, Terms, Disclaimer, Cookies) and change anything that does not match how you run the site. They are a starting point, not legal advice.

---

## 5. Scheduled jobs (cron)

PythonAnywhere paid plans: **Tasks** tab, e.g. `cd ~/career-scholar && ~/.virtualenvs/cs/bin/flask --app wsgi backup`. Render/Railway: a cron job service. VPS: `crontab -e`. Run them from the project folder with the virtualenv active.

**PythonAnywhere free plan (no scheduled tasks):** about once a week, open a Bash console and run `workon cs`, `cd ~/career-scholar`, `flask --app wsgi backup`. Then download the newest file from `backups/` in the Files tab, so you have a copy on your own computer.

| When | Command | Why |
|---|---|---|
| Daily | `flask --app wsgi backup` | Copies the database into `BACKUP_DIR`. Also download a copy to your own computer now and then |
| Daily | `flask --app wsgi check-deadlines` | Prints listings that closed or close within 7 days, so you know what to replace |
| Weekly | `flask --app wsgi prune` | Clears old rate-limit records and old error logs, and Matcher and Scholar AI usage counts past their retention period |
| Optional | `flask --app wsgi prune-matcher --dry-run` | Shows how many Matcher and Scholar AI usage-count rows are past the retention period (set in Admin > Matcher, 90 days by default). Cleanup also runs by itself at most once a day, so this job is optional |

Closed listings move to the archive automatically when their deadline passes. You do not need a job for that.

---

## 6. Admin guide

- **Log in:** `/admin/login`. After 5 wrong passwords in 15 minutes from one address, login is paused for that address.
- **Add a listing:** Opportunities → *New scholarship* or *New job*.
  - An official source link (https) is required.
  - A deadline with a time also needs a time zone. Visitors see the deadline in their own local time.
  - If you leave the deadline time empty, the listing stays open until the end of that date everywhere in the world.
  - If you do not know the publish date, leave it empty. The site then shows "Publication date unavailable"; it never invents one.
- **Verification:**
  - You cannot publish a listing whose verification status is *Awaiting verification*.
  - Use *Verified* only after you have checked the official page yourself, and enter the date you checked.
  - Use *Partially verified* when some facts (for example the exact deadline) are not yet on the official page, and say what is missing in the verification notes.
  - Only choose **"IELTS not required"** when the official page says so.
- **Duplicates:** if a new listing looks like an existing one (similar title, same organisation and country, or the same application link), you get a warning. You can still save it, but it is marked *Duplicate* until you review it.
- **Reports:** visitors can report a wrong or expired listing. You will find these under *Reports*.
- **Subscribers:** sign-ups from the "email alerts" form. Export them as CSV. *No emails are sent yet* (see section 9).
- **Add another admin or change your password:** *Account*. Or run `flask --app wsgi create-admin` again on the server.

---

## 7. Google AdSense, Analytics and Search Console

All three are set in **Admin → Settings**. Each one does nothing until you enter a real ID.

- **Search Console:** add your site at search.google.com/search-console and choose the "HTML tag" method. Paste only the `content` value into *Search Console token*. Once verified, submit `https://YOUR-SITE/sitemap.xml`.
- **What the sitemap contains:** `/sitemap.xml` is built from the database on every request. It lists the home page, the list pages, every open scholarship, job and research internship, every published guide, the policy pages, `/contact`, and the landing and country pages that have 3 or more open listings. It never lists admin, login, saved, search, unsubscribe or API URLs, closed listings, drafts, unchecked imports (unless you switch that on in Admin → Automation), filtered or paged lists, or redirects. These are the same rules the pages use for their own `noindex` tag.
- **`lastmod` dates** come from real change dates: a listing's or guide's last edit, the newest edit among the listings a list page shows, and the "Last updated" date printed on the privacy, terms and cookie pages. Pages with no real date have no `lastmod`.
- **Check it after each deploy** (replace the address with yours; the last command should print `0`):
  ```
  curl -sI https://YOUR-SITE/sitemap.xml | head -n 1        # HTTP/2 200
  curl -s  https://YOUR-SITE/robots.txt | grep -i sitemap   # Sitemap: https://YOUR-SITE/sitemap.xml
  curl -s  https://YOUR-SITE/sitemap.xml | grep -ci localhost   # 0
  ```
- **Google Analytics (GA4):** create a property and paste the Measurement ID (`G-XXXXXXX`).
- **AdSense:** apply at adsense.google.com with your live domain. After you get a publisher ID (`ca-pub-…`), paste it in Settings.
  - The site then serves `/ads.txt` and adds the AdSense script.
  - Approval is Google's decision and is **not guaranteed**. Sites usually need original content, clear legal and contact pages, and steady traffic first. The guides and listing summaries here are original, but keep adding more.
- Analytics and ads load **only after a visitor accepts cookies** in the consent banner.

---

## 8. Starting listings (researched in November 2026)

All 23 listings were checked against their official pages. None were invented. Because the deadlines are real, **several close in early December 2026**, so plan to add new listings every week. Closed ones stay in the archive.

**Scholarships (13)**

| Listing | Status | Deadline |
|---|---|---|
| Gates Cambridge Scholarship 2027–28 | Verified | 8 Dec 2026 |
| Clarendon Scholarships 2027–28, Oxford | Partially verified (each course has its own December date) | By course |
| KAUST Fellowship (MS, MS/PhD, PhD), Fall 2027 | Verified | 3 Jan 2027 |
| EPFL Master's Excellence Fellowships 2027 | Verified | 15 Dec 2026 |
| Hong Kong PhD Fellowship Scheme 2027/28 | Verified | 1 Dec 2026 |
| Erasmus Mundus Journalism, Media and Globalisation | Partially verified | 10 Jan 2027 |
| Euroculture Erasmus Mundus 2027–2029 | Verified | 15 Jan 2027 |
| GLOCAL Erasmus Mundus 2027– | Verified | 14 Jan 2027 |
| HEC Undergraduate Scholarships (Balochistan and ex-FATA) | Verified | 14 Dec 2026 |
| MIT need-based aid, first-year Regular Action | Partially verified | 4 Jan 2027 |
| Humboldt Research Fellowship for Postdocs | Verified | Rolling (no fixed deadline) |
| Stipendium Hungaricum 2027/28 | Partially verified (deadline not announced yet) | Not announced |
| Lester B. Pearson International Scholarship 2027 | Partially verified, **already closed**; kept for the archive | 6 Nov 2026 |

**Jobs and internships (10):** faculty posts at IIT Bombay (India); five postdoctoral posts in the UK (four in mathematics at Oxford, one in chemical biology at Dundee); a research software engineer post at Oxford; a technician post at Dundee; ETH Zurich Student Summer Research Fellowship 2027; CERN Summer Student Programme 2027 (partially verified). All but CERN are verified.

The spec asked for 30–40 listings at launch. There are 23, because I only added items I could check on an official page. Add more through the admin panel.

---

## 9. Feature status

**Complete and tested**
- Public site: home, scholarships, jobs, detail pages, archive, saved, guides, CV builder, all legal pages, contact form
- Search, filters, sorting, pagination, active-filter chips, searchable country picker
- Deadlines in the visitor's own time zone, closing-soon badges, automatic archive
- Admin panel with login, publishing rules, duplicate detection, reports, messages, subscriber export, settings, audit log, error log
- Security: CSRF protection on every form, rate limits on forms and login, hashed passwords, strict Content-Security-Policy, secure headers, admin pages hidden from search engines
- SEO: titles, descriptions, canonical links, Open Graph, JSON-LD (JobPosting only when the dates are verified), sitemap, robots.txt
- Accessibility: keyboard navigation, skip link, visible focus, labels, dark mode, reduced-motion support; mobile-first layout checked at 390px and 1366px

**Works, but needs your accounts or details**
- Google AdSense, Google Analytics, Search Console: they work once you enter your IDs in Settings
- Owner name, contact email and postal address on the legal pages: set them in Settings
- Custom domain and HTTPS: through your host

**Not built yet**
- Sending alert emails. Sign-ups are stored, but no email is sent. This needs an email service (for example Brevo, Mailgun or Amazon SES) and an unsubscribe flow
- Phase 2: an AI agent that finds new opportunities and drafts listings for the admin to review
- Phase 3: user accounts, CV upload and matching
- Phase 4: analytics and revenue dashboard
- PostgreSQL support. SQLite is fine for one server and thousands of listings

---

## 10. Test results

```
python -m pytest -q
49 passed
```

The tests cover:
- every public page loading, with a unique title each
- security headers
- each filter, detail pages and the JobPosting rules
- sitemap, robots.txt and ads.txt
- CSRF rejection, contact-form validation and rate limits
- alert consent, reports and the saved-items API
- admin login and lockout, and the publishing rules
- duplicate detection, settings validation and logout
- deadline time-zone conversion and HTML escaping

Browser checks with Chrome at phone and desktop sizes found no JavaScript errors and no sideways scrolling.

---

## 11. Project layout

```
career-scholar/
├── wsgi.py                 entry point (loads .env, creates the app)
├── Procfile                gunicorn command for Render/Railway
├── requirements.txt        Flask, Werkzeug, gunicorn
├── .env.example            copy to .env
├── app/
│   ├── __init__.py         app factory, config, error pages
│   ├── public.py           public pages, sitemap, robots, ads.txt
│   ├── admin.py            admin panel
│   ├── opportunities.py    search, filters, saving, duplicate check
│   ├── security.py         CSRF, rate limits, login, CSP headers
│   ├── db.py, migrations/  SQLite connection and schema
│   ├── taxonomy.py         levels, funding types, job categories, time zones
│   ├── countries.py        country list and flags
│   ├── utils.py            dates, deadlines, text formatting
│   ├── cli.py              seed, create-admin, backup, prune, check-deadlines
│   ├── templates/          HTML pages
│   └── static/             CSS, JS, icons, images
├── seed/                   starting listings and guides (JSON)
└── tests/                  pytest tests
```

---

## 12. What to do next (recommended)

1. **Deploy, set Settings, and submit the sitemap** to Search Console.
2. **Add 3–5 new verified listings a week.** Fresh, accurate content matters most for search traffic and AdSense review.
3. **Write more original guides** for your audience (for example HEC scholarships, how to apply for a Fulbright, preparing for IELTS). Use only your own words and images you have rights to.
4. **Connect an email service** so that alert sign-ups receive a weekly digest. Add double opt-in and an unsubscribe link.
5. **Phase 2:** an AI-assisted finder that checks official sources and puts drafts in the *Pending* queue, where you approve every listing.
6. **Phase 3:** optional user accounts, saved searches and CV matching.
7. Move to PostgreSQL only if you outgrow one server.

---

## Design system and front end

The site uses one stylesheet, `app/static/css/site.css`, built on design tokens at the top of the file:
navy `#0B1220` / `#152238` for structure, blue `#2563EB` (accent `#60A5FA`) for actions, green `#16A34A` only for
"checked on the official website", amber `#D97706` for closing deadlines, `#F8FAFC` backgrounds and Inter for all
text. Older rules still use `--emerald-*` variable names; those now hold the brand blue. Night mode keeps a black
background (the owner's choice) with blue accents; it follows the device setting until someone uses the sun/moon
button, and the choice is remembered on the device. The admin panel uses the same tokens and has its own switch.

There is no build step. Front-end behaviour lives in `app/static/js/site.js` (menus, filters drawer, saved
opportunities, CV builder) and `app/static/js/admin.js`. Animations are short and respect "reduce motion".

* Home page: hero with search, popular categories, featured scholarships, closing soon, jobs and internships,
  countries, guides and how the site works. "Featured" listings are picked in the admin form ("Feature on the home
  page"); without any, the home page shows the most recently checked scholarships under that honest heading.
* Search understands countries ("uk", "turkey"), degree words ("PhD", "master's") and funding words ("fully funded")
  as well as titles, universities and fields. Sorting: Most relevant, Latest, Deadline: soonest.
* Related listings only appear when they share a country, level, funding type or job category.
* `/countries` lists every country with open listings; `/scholarships-in-europe` and `/scholarships-without-ielts`
  are landing pages that stay out of search engines until they have at least three open listings.
* Country flags in `app/static/flags` come from the MIT-licensed flag-icons project (licence included).
* HTML, CSS, JS and SVG are sent compressed (Flask-Compress).

---

## Growth features

* **Landing pages for common searches:** `/scholarships-for-international-students` (the old Pakistani and Indian student pages redirect here),
  `/fully-funded-scholarships`, `/masters-scholarships`, `/phd-scholarships`, `/undergraduate-scholarships`, and
  `/opportunities-in/<country>`. Each has original text, FAQs and structured data. Pages with fewer than 3 open
  listings are kept out of search engines until they grow.
* **Deadlines calendar** at `/deadlines`, **site search** at `/search`, and **"Add to Google Calendar" / .ics** on every listing.
* **Share buttons** (WhatsApp, Facebook, X, Telegram, LinkedIn, copy link) and a **share image** per listing and guide (`/og/...png`, drawn with Pillow).
* **Listing extras in the admin form:** "Tips for applicants" and FAQs (`Q:` / `A:` lines). Both are shown on the page and the FAQs are sent to Google as FAQ data.
* **English only:** guides are published in English. The earlier Urdu guide was moved to drafts and its link redirects to the English plan for Pakistani students.
* **Admin dashboard checklist** for growth and AdSense readiness, computed from your real data.

### Email alerts

Add these variables in Railway (any SMTP provider works, for example Brevo's free plan):

```
SMTP_HOST=smtp-relay.brevo.com
SMTP_PORT=587
SMTP_USER=your-smtp-login
SMTP_PASSWORD=your-smtp-key
ALERTS_FROM=Scholar Career <alerts@yourdomain.com>
```

Then add a Railway cron service (same repo, same variables, same volume) with the start command
`flask --app wsgi send-alerts` and a weekly schedule such as `0 9 * * 1`. Try `flask --app wsgi send-alerts --dry-run`
first. Every email has a one-click unsubscribe link.

### Community links

In the admin panel, Settings: add your editor name and bio, and your WhatsApp channel, Telegram and Facebook links.
They appear on listings and guides.

## Dashboard layout

The public site uses a left sidebar (Home, Scholarships, Jobs, Internships, Resources, Countries, About, Contact) and a top
search bar with live suggestions from `/api/suggest` (real listings and guides only). On screens under 1024 px the sidebar
becomes a menu drawer. Dark mode is the default look and is remembered per device; the switch is in the sidebar.

* Home: hero card, then the opportunities section with All / Scholarships / Jobs / Internships tabs, a filter pop-over
  (country, education level, funding, deadline, organisation), sorting (Featured first, Newest, Deadline: soonest,
  Recently updated), grid or list view, 12 cards per page and "Showing 1-12 of N". With JavaScript the tabs, filters and
  pages load in place with skeleton cards and an error message if loading fails; without it they are normal links.
* `/jobs` shows university jobs; research internships are on `/research-internships` and the Internships tab.
* Not built, because the site has no such system: Login / Sign Up, notifications and a paid "Premium" plan. The sidebar
  card promotes the CV builder (or the WhatsApp channel when its link is set in Admin > Settings) instead.
* The hero illustration `app/static/img/hero-scholar.svg` is drawn for this site; cards show the country flag where a
  university logo would go, because organisation logos are not stored.


## CV builder themes

`/cv-builder` has 11 themes: Corporate Pro, Minimal Elite, Creative Studio, Executive Gold, Tech Modern, Blue Horizon,
Elegant Classic, Modern Sidebar, ATS Professional, European Pro, and the original Academic Classic. The **Select Theme**
button above the builder opens a gallery of live previews (built from the visitor's own CV, or sample text while it is
empty). The choice, the draft and the resized profile photo are kept only in the visitor's browser (`localStorage`).

* `app/cv_themes.py`: the list of themes (id, name, one-line description) shown in the gallery.
* `app/static/js/cv.js`: the builder. One renderer produces the same HTML for every theme; each theme's section order,
  side column and photo support are in its `THEMES` entry.
* `app/static/css/cv-themes.css`: the page UI, the A4 sheet, print rules and one block per theme, each scoped under
  `.cvt-<id>` so themes cannot affect each other or the site.
* "Save as PDF" is the browser's print dialog, so PDF text is selectable. `@page` is A4 with no margin; each page of a
  long CV gets its own top and bottom spacing (`box-decoration-break: clone`) and full-colour backgrounds print.
* To add a theme: add it to `THEMES` in `cv_themes.py`, add a layout in `cv.js`, and a `.cvt-<id>` block in the CSS.
  `tests/test_app.py` checks that the three stay in step.

## Automatic import and expiry

Admin > **Automatic import** lets the site add listings by itself and delete the ones that have expired.

* **Sources:** RSS or Atom feeds (one per line, `type | https://feed | country=GB | org=Name`, where type is `scholarship`,
  `job` or `internship`) and, optionally, a Google Programmable Search Engine limited to sites you trust. Google's normal
  result pages are never scraped. For Google search set `GOOGLE_CSE_KEY` and `GOOGLE_CSE_CX` on the host and add lines such as
  `scholarship | fully funded master's scholarship 2027` (100 free searches a day).
* **Daily:** about once a day, when a visitor loads a normal page, a background thread fetches the sources, adds new listings
  and deletes expired ones. Several workers cannot start it twice (an atomic claim in `settings.import_last_run`). Set
  `IMPORT_ON_REQUEST=0` to turn this off and run `flask --app wsgi auto-run` from a scheduled job instead
  (`import-feeds` and `prune-expired` run the two halves separately). "Run the import now" does the same from the admin.
* **What is stored:** the title, the link, a short excerpt, the date the feed gives, and a deadline only when it is written
  right after words like "closing date" or "apply by". Country comes from `country=` or the title; level and "fully funded"
  only when the text says so. Nothing else is guessed, the application link is left empty, and every imported listing is
  labelled "Not checked yet". "Wait for my approval" sends new imports to the review queue instead of publishing.
* **Expiry:** by default every listing, including the ones added by hand, is deleted as soon as its deadline has passed (the
  daily pass does it). Both choices can be changed in Admin > Automatic import: how many days to wait after the deadline, and
  whether only imported listings are deleted. Imported listings with no deadline are removed after 45 days. Addresses are remembered
  in `import_seen`, so a deleted listing does not come back while it is still in the feed. On the first start after this
  change, every listing that had already closed is deleted once (`purge_expired_listings`), and `seed/opportunities.json` never
  adds a listing whose deadline has passed, so a closed listing cannot come back from the seed.
* **Search engines:** an imported listing that is still "Not checked yet" opens normally for visitors but carries
  `noindex` and is left out of `sitemap.xml`; it joins both as soon as its status is changed to checked (or partly checked).
  Admin > Automatic import has a switch to list them straight away instead. This keeps large amounts of unchecked,
  automatically made pages out of search results, which search engines treat with suspicion.
* **Safety:** only public https addresses are fetched (private networks are refused), feeds with a DOCTYPE are refused,
  responses are limited to 2 MB and 12 seconds, and at most 20 listings per source and 60 per run are added.
* Needs a persistent disk (Volume) to keep listings between deploys; without one the database is rebuilt on every deploy and
  the import refills it the next day.

## Automatic write-ups and the weekly summary post

With `ANTHROPIC_API_KEY` set on the host, the daily pass also writes the details of imported listings (`app/aiwrite.py`).

* **What happens:** for up to `ai_write_per_run` imported listings a day (default 8, set in Admin > Automatic import) the official
  page is fetched once and Claude rewrites its text, in plain words, into the overview, eligibility, funding, documents, how to
  apply and important dates. The model is `claude-opus-5-5`; set `AI_WRITER_MODEL` (for example `claude-haiku-5-5`) to use another,
  which changes the cost a lot. Requests use structured output, low effort and the server-side refusal fallback, and retry without
  the fallback if the API rejects it.
* **Checks before saving:** the page must really describe the opportunity; every number of two or more digits in a field must appear
  on the page, otherwise that field is dropped; links are removed; a deadline is accepted only with a quote that is on the page and
  that the importer's own date reader agrees with. A listing that fails is retried on later days, at most 3 times.
* **Honesty on the page:** the listing keeps "Not checked yet" and its note says the text was written by AI from the official page.
  Listings added by hand are never rewritten. Pages that need JavaScript, are PDFs or block bots are skipped.
* **Weekly summary post:** once a week, if at least 3 listings were added, a guide post is published listing them with deadlines and
  links to their pages. It uses only data already on the site, and is removed after 30 days because the listings it links to expire.
* **No separate blog post per listing:** the listing page itself is the full write-up, which avoids hundreds of near-duplicate posts.

## Rewriting a guide that is already on a live site

`seed/guides.json` only adds guides that a database does not have yet. To change the text of a guide in a database that
already exists, put the old text's fingerprint in the guide's `previous_sha256` field (the SHA-256 of the old body, with
line endings normalised and outer blank space removed) and raise `GUIDE_PACK` in `app/bootstrap.py`. On the next start,
`refresh_guides()` replaces the body of that guide **only if the stored text still matches that fingerprint**, so a guide
you edited in the admin panel is never overwritten. It runs once per `GUIDE_PACK` value and is safe to repeat. Guides use
the site's light formatting only (paragraphs, `##` headings, lists, one-line `>` quotes, bold, links): no tables and no
backticks. `tests/test_guides.py` checks the length, the formatting and the refresh.
