"""First-start setup: database migrations, starting content and the first admin.

This runs every time the app starts, under a file lock, so several gunicorn
workers starting together never set up the database twice. Hosts without a
console (Railway, Render) need nothing else:

* A brand-new database gets the launch listings and guides from seed/*.json.
  Set SEED_ON_START=0 to start empty instead.
* If ADMIN_EMAIL and ADMIN_PASSWORD are set and no admin exists yet, that
  admin account is created. Remove ADMIN_PASSWORD from the host afterwards.
"""
import contextlib
import hashlib
import json
import os
from pathlib import Path

from werkzeug.security import generate_password_hash

from .db import connect, execute, migrate, query
from .utils import deadline_to_utc, iso_utc, valid_email

try:  # Linux and macOS servers
    import fcntl
except ImportError:  # Windows, local development only
    fcntl = None

SEED_DIR = Path(__file__).resolve().parent.parent / "seed"


@contextlib.contextmanager
def startup_lock(db_path):
    lock_path = Path(str(db_path) + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with open(lock_path, "a") as fh:
        if fcntl:
            fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if fcntl:
                fcntl.flock(fh, fcntl.LOCK_UN)


def prepare_database(db_path, countries):
    """Apply migrations and fill the country table. Returns the migrations applied now."""
    conn = connect(db_path)
    try:
        applied = migrate(conn)
        if conn.execute("SELECT COUNT(*) FROM countries").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO countries (code, name, is_priority) VALUES (?, ?, ?)",
                [(c, n, 1 if c in countries.PRIORITY else 0) for c, n in countries.COUNTRIES],
            )
            conn.commit()
    finally:
        conn.close()
    return applied


def seed_content(guides_only=False, listings_only=False):
    """Load launch listings and guides, skipping ones already present. Needs an app context."""
    from . import countries as C
    from . import opportunities as O
    from . import taxonomy as T

    added = skipped = 0
    data = [] if guides_only else json.loads((SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))
    allowed = {
        "education_levels": T.codes(T.EDU_LEVELS),
        "funding_types": T.codes(T.FUNDING_TYPES),
        "employment_types": T.codes(T.EMPLOYMENT_TYPES),
        "other_countries": set(C.NAMES),
    }
    for item in data:
        for key, ok in allowed.items():
            if isinstance(item.get(key), list):
                item[key] = T.join_multi(item[key], ok)
        _key, dupes = O.find_duplicates(item)
        closing = deadline_to_utc(item.get("deadline_date"), item.get("deadline_time", ""), item.get("deadline_tz", ""))
        if closing and closing < iso_utc():  # a listing that has already closed is never added
            skipped += 1
            continue
        if dupes or query("SELECT 1 FROM opportunities WHERE slug = ?", (item.get("slug", ""),), one=True):
            skipped += 1
            continue
        O.save(item)
        added += 1

    guides_added = 0
    for g in ([] if listings_only else json.loads((SEED_DIR / "guides.json").read_text(encoding="utf-8"))):
        if query("SELECT 1 FROM guides WHERE slug = ?", (g["slug"],), one=True):
            continue
        now = iso_utc()
        execute(
            "INSERT INTO guides (slug, title, category, summary, body, status, author_note, meta_description, lang, published_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, 'published', ?, ?, ?, ?, ?)",
            (g["slug"], g["title"], g["category"], g["summary"], g["body"], g.get("author_note", ""),
             g.get("meta_description", ""), g.get("lang", "en"), g.get("published_at", now), now),
        )
        guides_added += 1
    return added, skipped, guides_added


GUIDE_PACK = "11"  # 11: link to the cost calculator in the budgeting guide; 10: internal links added between four research guides; 9: link to the closed UTRIP listing removed from two guides; raise this when guides are added to or rewritten in seed/guides.json
LISTING_PACK = "32"  # raise this when new listings are added to seed/opportunities.json


def top_up_listings(logger):
    """Add listings that were added to seed/opportunities.json after this database was first seeded.

    Runs once per LISTING_PACK value and skips anything already present or a duplicate, so
    listings you edited or deleted in the admin panel are left alone. Needs an app context.
    """
    done = query("SELECT value FROM settings WHERE key = 'seed_listing_pack'", one=True)
    if done and done["value"] == LISTING_PACK:
        return
    added, _skipped, _g = seed_content(listings_only=True)
    execute("INSERT INTO settings (key, value) VALUES ('seed_listing_pack', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (LISTING_PACK,))
    if added:
        logger.warning("Added %s new listings.", added)


SEO_PACK = "2"  # raise this when the titles, descriptions or eligibility in seed/opportunities.json are rewritten


def apply_seo_wording():
    """Copy the SEO title, description, "repeats every cycle" note and the nationalities the official page names
    from seed/opportunities.json onto listings that are already in the database. Only blank fields are filled: a title or description that was
    typed in the admin panel is never replaced, and no listing's visible text, URL, dates or timestamps change.
    Returns how many listings were updated. Needs an app context."""
    n = 0
    for item in json.loads((SEED_DIR / "opportunities.json").read_text(encoding="utf-8")):
        row = query("SELECT id, meta_title, meta_description, recurring, next_cycle_note, eligible_countries FROM opportunities WHERE slug = ?",
                    (item.get("slug", ""),), one=True)
        if not row:
            continue
        sets, args = [], []
        if item.get("meta_title") and not row["meta_title"]:
            sets.append("meta_title = ?")
            args.append(item["meta_title"])
        if item.get("meta_description") and not row["meta_description"]:
            sets.append("meta_description = ?")
            args.append(item["meta_description"])
        if item.get("eligible_countries") and not row["eligible_countries"]:
            sets.append("eligible_countries = ?")
            args.append(item["eligible_countries"])
        if item.get("recurring") and not row["recurring"] and not row["next_cycle_note"]:
            sets += ["recurring = 1", "next_cycle_note = ?"]
            args.append(item.get("next_cycle_note", ""))
        if sets:
            execute(f"UPDATE opportunities SET {', '.join(sets)} WHERE id = ?", (*args, row["id"]))
            n += 1
    return n


# Evidence-backed corrections to listings that are already in a database (one row per listing and field).
# A field is changed only while it still holds the exact old value, so anything edited in the admin panel is kept.
# 15 Jan 2027 (RELIC) and 15 Dec 2026 (TIGP) are the dates the official pages say applications OPEN; they had been
# stored as publication dates, which put a "Published" date in the future, after the "last checked" date.
DATA_FIX_PACK = "17"   # 17: research notes in five language requirements reworded for students (seed/listing_corrections_v2.json); 16: closing time and zone added where a listing's own text states them (seed/listing_corrections_v1.json), so the page no longer says "anywhere on Earth"; 15: 243 sentences in 123 listings reworded in our own words where they repeated the official page word for word (seed/listing_corrections_u7.json); 14: minimum grade added to 41 scholarships whose official page states one (seed/listing_corrections_u6.json); 13: repeated boilerplate removed from the remaining listings and 57 template-heavy listings rewritten (seed/listing_corrections_u5.json); 12: content rewrite of the last 80 thin/duplicated listings, batch 3 (seed/listing_corrections_u4.json); 11: content rewrite of 76 more listings, batch 2 (seed/listing_corrections_u3.json); 10: content rewrite of the 10 thinnest live listings, batch 1 (seed/listing_corrections_u2.json); 9: content rewrite of 13 sample listings from their official pages (seed/listing_corrections_u1.json); 8: PhD positions move to the new Doctoral category (seed/listing_corrections_s2.json); 7: EMLDS closing time and zone (seed/listing_corrections_s1.json); 6: EPFL fellowship dates and amount rechecked (seed/listing_corrections_r5.json); 5: FAQ answers and opportunity-specific questions (seed/listing_corrections_p2.json)
DATA_FIXES = [
    ("relic-erasmus-mundus-joint-master-in-responsible-leadership-in-cultura", {
        "published_date": ("2027-01-15", None), "opens_date": (None, "2027-01-15")}),
    ("tigp-international-internship-program-tigp-iip-2027-academia-sinica", {
        "published_date": ("2026-12-15", None), "opens_date": (None, "2026-12-15"),
        # The official page says GMT+8; the stored zone (Etc/GMT-8) was already right, only this wording was wrong.
        "important_dates": ("(GMT-8 time)", "(GMT+8 time)")}),
]
# Pack 2: wording that still called an opening date a publication date, and TIGP details taken from the official
# instructions PDF (https://tigp.sinica.edu.tw/archives/7a31198da5269cc7). Same rule: exact old value only.
DATA_FIXES += [
    ("relic-erasmus-mundus-joint-master-in-responsible-leadership-in-cultura", {
        "important_dates": ("Published or opened: 15 January 2027", "Applications open: 15 January 2027")}),
    ("tigp-international-internship-program-tigp-iip-2027-academia-sinica", {
        "important_dates": ("Published or opened: 15 December 2026", "Applications open: 15 December 2026"),
        "required_documents": ("The official page lists the documents to submit. Read it before you start.", '- Curriculum vitae\n- Statement of Purpose: your preferred intern supervisor, what you expect from the internship, and your plans for further study and career\n- Two letters of recommendation, submitted by your referees through the application website before 15 January 2027 (paper copies are not required)\n- Your original academic transcript with the official university stamp and signature, or a photocopy notarised by the Ministry of Foreign Education of your country, uploaded by you (copies without notarisation are not accepted)\n- A passport number, needed before you start the application\n- Optional: degree certificates, awards and honours as "Supporting Documents" (unprotected PDF, at most 5 pages)'),
        "official_source_url": ("https://tigpsip.apps.sinica.edu.tw/index.php", "https://tigp.sinica.edu.tw/archives/7a31198da5269cc7")}),
]
SUBSTRING_COLUMNS = {"important_dates"}  # a wording fix inside longer text


def apply_data_fixes():
    """Apply DATA_FIXES once. Returns how many fields changed. Needs an app context."""
    n = 0
    for slug, fields in DATA_FIXES:
        row = query("SELECT * FROM opportunities WHERE slug = ?", (slug,), one=True)
        if not row:
            continue
        for col, (old, new) in fields.items():
            current = row[col]
            if col in SUBSTRING_COLUMNS:
                if current and old in current:
                    execute(f"UPDATE opportunities SET {col} = ? WHERE id = ?", (current.replace(old, new), row["id"]))
                    n += 1
            elif current == old:
                execute(f"UPDATE opportunities SET {col} = ? WHERE id = ?", (new, row["id"]))
                n += 1
    return n + apply_listing_corrections()


# Columns a correction may change. Anything else in seed/listing_corrections.json is ignored.
CORRECTABLE = {"summary", "overview", "eligibility", "required_documents", "application_procedure", "organization_info",
               "important_dates", "funding_coverage", "funding_types", "language_req", "language_details", "min_qualification",
               "field_of_study", "salary_text", "salary_verified", "official_source_url", "verification_notes", "last_verified_at",
               "application_url", "job_category", "faq", "deadline_note", "deadline_time", "deadline_tz", "eligible_countries", "other_countries",
               "applicant_notes", "meta_title", "meta_description", "deadline_date", "duration", "verification_status", "title", "published_date", "international_eligible",
               "min_marks"}


def apply_listing_corrections():
    """Apply seed/listing_corrections.json (written by seo-research/tools/build_listing_corrections.py).

    Each row says "this field used to read `old`, it should read `new`". It is applied only while the stored value
    still equals `old` exactly (a missing `old` matches an empty value), so a value edited in the admin panel is never
    replaced and running it twice changes nothing. Returns how many fields changed. Needs an app context."""
    n = 0
    rows = []
    for path in sorted(SEED_DIR.glob("listing_corrections*.json")):  # one file per round, applied in name order
        rows += json.loads(path.read_text(encoding="utf-8"))
    for row in rows:
        col = row["field"]
        if col not in CORRECTABLE:
            continue
        rec = query("SELECT id, " + col + " AS v FROM opportunities WHERE slug = ?", (row["slug"],), one=True)
        if not rec:
            continue
        current, old = rec["v"], row["old"]
        if current == old or (old is None and current in (None, "", 0)):
            execute(f"UPDATE opportunities SET {col} = ? WHERE id = ?", (row["new"], rec["id"]))
            n += 1
            if col in ("deadline_time", "deadline_tz"):
                _recompute_deadline_utc(rec["id"])
    return n


def _recompute_deadline_utc(opp_id):
    """After a correction changes a closing time or zone, the stored UTC moment must follow it."""
    from .utils import deadline_to_utc
    r = query("SELECT deadline_date, deadline_time, deadline_tz FROM opportunities WHERE id = ?", (opp_id,), one=True)
    if r and r["deadline_date"]:
        utc = deadline_to_utc(r["deadline_date"], r["deadline_time"] or "", r["deadline_tz"] or "")
        if utc:
            execute("UPDATE opportunities SET deadline_utc = ? WHERE id = ?", (utc, opp_id))


def apply_no_vacancy():
    """Flag programme pages whose own text says no vacancy is open (seed/no_vacancy.json: slug -> evidence). Returns how many were flagged."""
    path = SEED_DIR / "no_vacancy.json"
    n = 0
    for slug, note in (json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}).items():
        rec = query("SELECT id FROM opportunities WHERE slug = ?", (slug,), one=True)
        if rec:
            execute("INSERT INTO opportunity_flags (opportunity_id, no_vacancy, note) VALUES (?, 1, ?) "
                    "ON CONFLICT(opportunity_id) DO UPDATE SET no_vacancy = 1, note = excluded.note", (rec["id"], note))
            n += 1
    return n


def apply_data_fix_pack(logger):
    done = query("SELECT value FROM settings WHERE key = 'seed_data_fix_pack'", one=True)
    if done and done["value"] == DATA_FIX_PACK:
        return
    n = apply_data_fixes() + apply_no_vacancy()
    execute("INSERT INTO settings (key, value) VALUES ('seed_data_fix_pack', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (DATA_FIX_PACK,))
    if n:
        logger.warning("Corrected %s listing fields (dates, wording and FAQ answers; see seed/listing_corrections*.json).", n)


FUNDING_PACK = "2"   # 2: reviewed funding facts for 5 sample scholarships (seed/funding_overrides.json); 1: structured funding facts (app/funding.py); labels follow the facts. Bump to re-run after reviewing seed/funding_overrides.json


def apply_funding_pack(logger):
    """Fill opportunity_funding and correct funding labels the facts do not support, once per FUNDING_PACK."""
    from . import funding
    done = query("SELECT value FROM settings WHERE key = 'seed_funding_pack'", one=True)
    if done and done["value"] == FUNDING_PACK:
        return
    changed = funding.apply()
    execute("INSERT INTO settings (key, value) VALUES ('seed_funding_pack', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (FUNDING_PACK,))
    if changed:
        logger.warning("Funding labels corrected on %s scholarships (see docs/funding-label-review.md).", len(changed))


def apply_seo_pack(logger):
    """Run apply_seo_wording once per SEO_PACK value, so a title you later clear on purpose stays cleared."""
    done = query("SELECT value FROM settings WHERE key = 'seed_seo_pack'", one=True)
    if done and done["value"] == SEO_PACK:
        return
    n = apply_seo_wording()
    execute("INSERT INTO settings (key, value) VALUES ('seed_seo_pack', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (SEO_PACK,))
    if n:
        logger.warning("Added SEO titles and descriptions to %s listings.", n)


def _body_hash(text):
    # Line endings and outer blank space differ after a form is saved, so ignore them.
    return hashlib.sha256((text or "").replace("\r\n", "\n").strip().encode("utf-8")).hexdigest()


def refresh_guides():
    """Replace the text of a seed guide that has been rewritten since this database was seeded.

    A guide in seed/guides.json that carries "previous_sha256" was rewritten; its body is replaced
    only when the stored body still hashes to that earlier text, i.e. nobody has edited it in the
    admin panel. Edited guides are never touched. Returns how many were replaced. Needs an app context.
    """
    n = 0
    for g in json.loads((SEED_DIR / "guides.json").read_text(encoding="utf-8")):
        previous = g.get("previous_sha256")
        if not previous:
            continue
        row = query("SELECT id, body FROM guides WHERE slug = ?", (g["slug"],), one=True)
        if row and _body_hash(row["body"]) == previous:
            execute("UPDATE guides SET body = ?, updated_at = ? WHERE id = ?", (g["body"], iso_utc(), row["id"]))
            n += 1
    return n


def top_up_guides(logger):
    """Add guides that were added to seed/guides.json after this database was first seeded, and
    replace the text of unedited guides that were rewritten.

    Runs once per GUIDE_PACK value, so a guide you later delete in the admin
    panel is not brought back. Needs an app context.
    """
    done = query("SELECT value FROM settings WHERE key = 'seed_guide_pack'", one=True)
    if done and done["value"] == GUIDE_PACK:
        return
    _added, _skipped, guides = seed_content(guides_only=True)
    refreshed = refresh_guides()
    execute("INSERT INTO settings (key, value) VALUES ('seed_guide_pack', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (GUIDE_PACK,))
    if guides:
        logger.warning("Added %s new guides.", guides)
    if refreshed:
        logger.warning("Updated the text of %s guides.", refreshed)


def _clean_env(value, password=False):
    """Environment values pasted into a host's settings often carry spaces, a newline or quotes."""
    v = (value or "").strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1].strip()
    return v if password else v.lower()


def bootstrap_admin(logger):
    """Create the first admin from ADMIN_EMAIL / ADMIN_PASSWORD when no admin exists. Needs an app context.

    ADMIN_RESET=yes makes the variables authoritative for one deploy: that email becomes the only admin,
    with that password, and every other admin account is removed. Remove ADMIN_RESET and ADMIN_PASSWORD afterwards.
    """
    email = _clean_env(os.environ.get("ADMIN_EMAIL"))
    password = _clean_env(os.environ.get("ADMIN_PASSWORD"), password=True)
    if not email or not password:
        return False
    exists = query("SELECT 1 FROM admin_users LIMIT 1", one=True)
    reset = os.environ.get("ADMIN_RESET", "").strip().strip("\"'").lower() in ("1", "yes", "true")
    if not valid_email(email) or len(password) < 12:
        logger.warning("ADMIN_EMAIL/ADMIN_PASSWORD were ignored: use a valid email and a password of 12+ characters "
                       "(got email %r, password length %d).", email, len(password))
        return False
    if exists and not reset:
        logger.warning("ADMIN_EMAIL/ADMIN_PASSWORD were ignored because an admin account already exists. "
                       "To make %s the only admin, also set ADMIN_RESET=yes for one deploy.", email)
        return False
    if reset:
        execute("DELETE FROM admin_users WHERE email != ?", (email,))
        if query("SELECT 1 FROM admin_users WHERE email = ?", (email,), one=True):
            execute("UPDATE admin_users SET password_hash = ? WHERE email = ?", (generate_password_hash(password), email))
        else:
            execute("INSERT INTO admin_users (email, password_hash, created_at) VALUES (?, ?, ?)",
                    (email, generate_password_hash(password), iso_utc()))
        logger.warning("%s is now the only admin account (password length %d). "
                       "Remove ADMIN_RESET and ADMIN_PASSWORD from the host now.", email, len(password))
        return True
    execute("INSERT INTO admin_users (email, password_hash, created_at) VALUES (?, ?, ?)",
            (email, generate_password_hash(password), iso_utc()))
    logger.warning("First admin account created for %s. You can now remove ADMIN_PASSWORD from the host.", email)
    return True


def run(app, countries):
    db_path = app.config["DATABASE"]
    with startup_lock(db_path):
        applied = prepare_database(db_path, countries)
        with app.app_context():
            brand_new = "001_initial" in applied
            if brand_new and not app.config.get("TESTING") and os.environ.get("SEED_ON_START", "1") == "1":
                added, _skipped, guides = seed_content()
                app.logger.warning("New database: loaded %s listings and %s guides.", added, guides)
            if not app.config.get("TESTING") and os.environ.get("SEED_ON_START", "1") == "1":
                top_up_guides(app.logger)
                top_up_listings(app.logger)
                apply_seo_pack(app.logger)
                apply_data_fix_pack(app.logger)
                apply_funding_pack(app.logger)
            bootstrap_admin(app.logger)
