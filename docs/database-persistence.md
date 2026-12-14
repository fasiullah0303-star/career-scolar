# Database location and persistence (Phase 2, Priority 2)

Written 14 Dec 2026 after a read-only investigation of the code and of the live site. Nothing in production was
changed, restarted or deployed.

## 1. What the code does (verified in the source)

| Question | Answer | Where |
|---|---|---|
| Database engine | SQLite, one file, WAL mode (`-wal` and `-shm` files sit next to it). | `app/db.py` |
| Where is the path set | `DATABASE_PATH` environment variable. If it is not set the file is `<app folder>/instance/career_scholar.db`. | `app/__init__.py` (`DATABASE=...`) |
| Is the default path persistent on Railway | **No.** It is inside the application folder, which Railway rebuilds on every deploy. `instance/` is git-ignored, so no database ships with the code. | `.gitignore`, `README.md` section 4 |
| What happens on an empty database | `001_initial` and the other migrations run, then `seed/*.json` is loaded (`New database: loaded N listings and M guides`), then the first admin is created from `ADMIN_EMAIL` / `ADMIN_PASSWORD`. | `app/bootstrap.py` `run()` |
| What happens on an existing database | Only missing migrations run. `top_up_listings` adds seed listings that are not there yet (once per `LISTING_PACK`), `apply_seo_wording` fills blank fields only, `apply_data_fixes` changes a field only while it still holds the exact old value. Nothing is dropped or rewritten. | `app/bootstrap.py` |
| Destructive code paths | None run by themselves with the default settings. Row deletes exist only for: admin "delete" buttons, the expiry pass (`expire_scope`; default `none`, so nothing), subscriber unsubscribe, old digest posts. Migrations only add columns/tables and update settings text. `ADMIN_RESET=yes` deletes **other admin accounts** (not listings) on the deploy where it is set. | `app/admin.py`, `app/autoimport.py`, `app/migrations/*.sql` |
| Backups | `flask --app wsgi backup` writes a consistent copy (SQLite online-backup API) into `BACKUP_DIR` (default `<app folder>/backups`, also lost on deploy). Nothing runs it automatically. There is no restore command. | `app/cli.py`, `app/db.py` |
| Railway configuration in the repo | None. The repo has a `Procfile` only (no `railway.json`, `nixpacks.toml`, `Dockerfile`). A Railway **volume** and the variables live in the Railway dashboard, so the repo cannot prove that one exists. The README tells the owner to add a volume at `/data` and set `DATABASE_PATH=/data/career_scholar.db`, `BACKUP_DIR=/data/backups`. | `README.md` Option B |

## 2. What the live site shows (verified by fetching it)

* All 450 live listing pages (223 scholarships, 227 jobs and internships) carry `datePublished = 2026-12-14` in their
  JSON-LD. That date is `opportunities.created_at`, which the code sets only when a row is **inserted** (`O.save`)
  and never overwrites. So every listing row on the live site was inserted on 14 Dec 2026, **including the 168 that
  were already part of the site before the 300-listing project.**
* The seed holds 455 listings, but a database filled today holds 450: `seed_content` never adds a listing whose
  deadline has already passed. Five seed listings had deadlines between 7 and 14 Dec 2026 12:00 (Europe/London):
  `gates-cambridge-scholarship-2027-28` (8 Dec), `oxford-postdoc-large-scale-dynamics-interacting-particle-systems` (7 Dec),
  `oxford-postdoc-additive-number-theory` (11 Dec), `oxford-postdocs-universal-statistics-number-theory` (11 Dec),
  `oxford-postdoc-algebraic-topology` (14 Dec 12:00). **All five return 404 on the live site.** Had the database been
  seeded before 7 Dec (the site was live with Tag Manager on 6 Dec according to the git history) all five would exist
  there, as closed pages, because closed listings are kept by default.

**What this proves:** the live database was built from an empty file on 14 Dec 2026, after 12:00 London time, i.e. at
the deploy that followed the merge of PR #38. **What it does not prove:** why. Three explanations fit the evidence and
the code cannot tell them apart:

1. No volume is attached, or `DATABASE_PATH` points outside it: the database is rebuilt at **every** deploy. (Admin
   edits, listings added in the admin, subscribers, reports, settings and admin accounts since the previous deploy
   would be lost each time. The listings come back from the seed.)
2. A volume was attached (or the path corrected) only now: the database was rebuilt once, and will persist from here.
3. The site was first deployed on 14 Dec. (Unlikely: the repository history, the Search Console sitemap you mention and
   the GTM work date from before.)

Settings that look empty on the live site (no public contact email, no Search Console token in the page, no social
links) fit explanation 1 or 2 but also fit "never filled in". Do not read more into them than that.

## 3. The check the owner can do now, with no deployment and no risk

1. Log in to the admin. Open **System**. The list **Database migrations** shows when `001_initial` was applied: that is the
   day the database file was created. After this branch is deployed the same page has a **Database and storage** panel
   with the path, the creation date, the days listings were created on, row counts and warnings. The same facts print
   from `flask --app wsgi db-info` (read-only).
   * `001_initial` on **14 Dec 2026** → the file is new as of the latest deploy (explanations 1, 2 or 3 above).
   * `001_initial` earlier than 7 Dec → the database persisted; then the five listings above must have been **deleted by an
     admin**, which would be worth knowing.
2. Railway dashboard → your service → **Variables**: is `DATABASE_PATH` set, and is it under the volume's mount path
   (README: `/data/career_scholar.db`)? Is `BACKUP_DIR` set (README: `/data/backups`)?
3. Railway dashboard → your service → **Volumes** (or the project canvas): is a volume attached, with mount path `/data`,
   and does it show used space?
4. Railway → **Deployments** → open the logs of the last 5 or 6 deploys and search for `New database: loaded`.
   * It appears in **every** deploy → the database is rebuilt each time (explanation 1).
   * It appears in the 14 Dec deploy only → persistence began there (explanation 2).
   * It appears in an old deploy and not since → the database persists.
   (The line is a warning-level log: `New database: loaded <n> listings and <m> guides.`)

If steps 2 to 4 show no volume, or a path outside it: **stop making content edits in the admin** until it is fixed,
because they will be lost at the next deploy. The fix is a dashboard change (attach a volume at `/data`, set
`DATABASE_PATH=/data/career_scholar.db` and `BACKUP_DIR=/data/backups`) followed by one redeploy, and **it needs your
approval** because it changes production. Do it right after a backup of anything you want to keep (the admin lists
can be exported by hand: subscribers, reports, messages).

### Controlled persistence test (only with your approval, quiet hour)

1. Note `flask --app wsgi db-info` (or the Admin > System panel): creation date and row counts.
2. Run `flask --app wsgi backup` and copy the file off the server.
3. Add one harmless marker, for example a draft guide titled `persistence check`.
4. Redeploy once.
5. The marker must still be there and "Database created" must not have changed. Delete the marker.

Do **not** restart or redeploy production only to test this without that backup.

## 4. Risk register

| Risk | Effect | Status |
|---|---|---|
| No volume, or `DATABASE_PATH` outside it | Every deploy/restart onto a new container rebuilds the database. Lost: admin edits to listings, listings added in the admin or by the importer, subscribers (and their consent records), reports, messages, audit log, **all Admin > Settings** (site name, owner, contact email, social links, Search Console token, GA/AdSense IDs, expiry choices), admin accounts (re-created only while `ADMIN_EMAIL`/`ADMIN_PASSWORD` stay set). Seed listings and guides come back; their `created_at` becomes the deploy day. | **Unverified in production; evidence in section 2 is consistent with it.** |
| `BACKUP_DIR` not set or inside the app folder | The backups are lost with the same deploy that loses the database. | Unverified. The new warning appears in the Deploy Logs and the Admin page. |
| Backups only on the volume | Protects against a bad change or a damaged file, not against losing the volume. | Documented; needs an off-site copy. |
| No scheduled backup | The README suggests a cron job, but nothing in the repo runs one. A Railway volume is normally attached to one service only, so a separate cron service may not be able to see it: confirm before relying on that. | Open. |
| `ADMIN_RESET=yes` left on | Each deploy removes every admin account except `ADMIN_EMAIL`. | Check Variables. |
| `expire_scope` set to `all` or `imported` in Admin > Automatic import | Closed listings are deleted after `expire_delete_days`. Default `none` keeps them. | Check Admin > Automatic import. |
| Rebuilding a database later than the seed date | Seed listings whose deadline has passed are not added back (see the five above). | Documented. |
| `SECRET_KEY` changed | Sessions end, and the derived IndexNow key changes. No data loss. | Info. |

## 5. Backup and recovery (recommended; not set up by this change)

1. **Attach the volume and point the app at it** (README Option B): `DATABASE_PATH=/data/career_scholar.db`,
   `BACKUP_DIR=/data/backups`. Redeploy once and confirm with `db-info`.
2. **Back up before every deploy that changes data code**, and daily: `flask --app wsgi backup` (safe while the site runs).
   Keep the newest 7 to 14 files; delete older ones by hand (nothing prunes them).
3. **Keep a copy off the volume**: after a backup, copy the newest `career_scholar-*.db` to your computer or cloud
   storage with the Railway CLI or shell. If your plan offers volume backups in the Railway dashboard, switch them on as well.
4. **Restore** (the app has no restore command; do it by hand and only after the current file is set aside):
   1. Put the site in a quiet period. Stop the service, or accept a short window.
   2. In the volume, rename the current database to `career_scholar.db.before-restore` and remove the stale
      `career_scholar.db-wal` and `career_scholar.db-shm` files.
   3. Copy the backup in as `career_scholar.db`.
   4. Start the service and run `flask --app wsgi db-info`; open `/admin/system`; open three listings.
   5. Keep `before-restore` until you are sure.
5. **Never** delete the volume or the database file to "reset" the site, and never run a migration by hand against production.

## 6. What this change adds (all read-only)

* `app/persistence.py`: facts and warnings about the database file; `flask --app wsgi db-info`; the **Database and storage**
  panel in Admin > System; a production-only log line at start (`storage check: ...`) when `DATABASE_PATH` is unset, the
  file is inside the app folder, the backups are inside the app folder, or no backup exists. It never writes, moves or
  deletes anything, and it cannot stop the site from starting.
* `tests/test_persistence.py`.
