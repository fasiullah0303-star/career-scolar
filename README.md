# Career Scholar

**Scholarships. Jobs. Your Next Opportunity.**

Career Scholar lists scholarships, university jobs and research internships. Every listing links to its official source. It is built for students and early-career researchers, mainly in Pakistan and India.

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
| Guides `/guides` | 5 original articles written for this site |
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
| `SITE_URL` | Yes | Your public address, e.g. `https://www.careerscholar.pk` (no slash at the end). Used in the sitemap, canonical links and share previews |
| `DATABASE_PATH` | Recommended | Full path to the database file. It **must** be on storage that survives restarts |
| `BACKUP_DIR` | Optional | Folder for `flask backup` copies |
| `TRUST_PROXY` | Optional | `1` behind PythonAnywhere, Render, Railway or Nginx (default). `0` if the app faces the internet directly |

Google AdSense, Google Analytics, Search Console, the site owner name, contact email and postal address are **not** environment variables. You set them in **Admin → Settings**.

---

## 4. Deploy it

SQLite keeps everything in one file, so the host must give you a **persistent disk**. Hosts that wipe files on each deploy will lose your listings.

### Option A: PythonAnywhere (simplest)

1. Create an account at pythonanywhere.com. The free plan gives you `yourname.pythonanywhere.com`; a custom domain needs a paid plan.
2. Open a **Bash console** and upload the project. You can upload the zip in the Files tab and run `unzip career-scholar.zip`, or use `git clone`.
3. Create a virtualenv and install:
   ```bash
   mkvirtualenv cs --python=python3.11
   cd ~/career-scholar
   pip install -r requirements.txt
   cp .env.example .env
   nano .env          # set SECRET_KEY, SITE_URL, DATABASE_PATH=/home/YOURNAME/career-scholar/instance/career_scholar.db
   flask --app wsgi seed
   flask --app wsgi create-admin
   ```
4. In the **Web** tab, add a new web app → *Manual configuration* → the same Python version.
   - Set **Virtualenv** to `/home/YOURNAME/.virtualenvs/cs`.
   - Open the **WSGI configuration file** and replace its content with:
     ```python
     import sys
     sys.path.insert(0, "/home/YOURNAME/career-scholar")
     from wsgi import app as application
     ```
   - In **Static files**, add URL `/static/` → directory `/home/YOURNAME/career-scholar/app/static`.
   - Turn on **Force HTTPS**.
5. Press **Reload**. Visit your site, then `/admin`.

### Option B: Render or Railway

1. Push the project to a **private** GitHub repo. `.env` and the database are excluded by `.gitignore`.
2. Create a web service from the repo.
   - Build command: `pip install -r requirements.txt`
   - Start command: the `Procfile` already has it (`gunicorn wsgi:app ...`).
3. **Add a persistent disk/volume** and mount it, e.g. at `/data`. Set `DATABASE_PATH=/data/career_scholar.db` and `BACKUP_DIR=/data/backups`.
4. Add the other environment variables (`APP_ENV`, `SECRET_KEY`, `SITE_URL`).
5. After the first deploy, open the service's **Shell** and run `flask --app wsgi seed` and `flask --app wsgi create-admin`.

### Option C: Your own VPS

Run gunicorn behind Nginx with a free Let's Encrypt certificate. Point Nginx's `/static/` location at `app/static/`. The steps are the same as Option B; the disk is already persistent.

### After any deploy

- Set `SITE_URL` to the real address, then open `/sitemap.xml` and check the links.
- Fill in **Admin → Settings**: owner name, contact email and postal address. The legal pages use these.
- Read the legal pages (Privacy, Terms, Disclaimer, Cookies) and change anything that does not match how you run the site. They are a starting point, not legal advice.

---

## 5. Scheduled jobs (cron)

PythonAnywhere: **Tasks** tab. Render/Railway: a cron job service. VPS: `crontab -e`. Run them from the project folder with the virtualenv active.

| When | Command | Why |
|---|---|---|
| Daily | `flask --app wsgi backup` | Copies the database into `BACKUP_DIR`. Also download a copy to your own computer now and then |
| Daily | `flask --app wsgi check-deadlines` | Prints listings that closed or close within 7 days, so you know what to replace |
| Weekly | `flask --app wsgi prune` | Clears old rate-limit records and old error logs |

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
