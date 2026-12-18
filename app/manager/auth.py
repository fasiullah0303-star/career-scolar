"""Student accounts for Scholar Manager: sign up, log in, log out, verify email, reset password.

Kept apart from the admin login (admin_users / session["admin_id"]): a student session carries session["user_id"] and can never reach /admin.
Passwords are hashed with Werkzeug. Verification and reset tokens are random, single use, expire, and only their SHA-256 is stored."""
import hashlib
import re
import secrets
from datetime import timedelta
from functools import wraps

from flask import Blueprint, abort, current_app, flash, g, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from ..db import execute, get_db, query
from ..security import client_ip, rate_limited
from ..utils import clean, iso_utc, utcnow, valid_email
from . import mail

bp = Blueprint("account", __name__, url_prefix="/account")

MIN_PASSWORD, MAX_PASSWORD = 10, 128
TOKEN_HOURS = {"verify_email": 72, "reset_password": 2}
HOME = "/scholar-manager"
# A hash to check against when the email is unknown, so a login takes about as long either way.
_DUMMY_HASH = generate_password_hash("not-a-real-password")


# ---------------------------------------------------------------- current user

LOCAL_USER = {"id": 1, "email": "", "display_name": "", "email_verified_at": None, "status": "active"}


def current_user():
    if current_app.config.get("MANAGER_MODE") == "local":
        return LOCAL_USER          # no accounts in local mode: one anonymous workspace per browser, kept in that browser
    if "user" in g:
        return g.user
    uid = session.get("user_id")
    user = query("SELECT id, email, display_name, email_verified_at, status FROM users WHERE id = ?", (uid,), one=True) if isinstance(uid, int) else None
    if user and user["status"] != "active":
        user = None
    g.user = user
    return user


def login_required(view):
    """Page routes: send a visitor who is not logged in to the login page."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            return redirect(url_for("account.login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)
    return wrapped


def api_login_required(view):
    """JSON routes: 401 instead of a redirect."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            return jsonify(error="Please log in to continue.", code="login_required"), 401
        return view(*args, **kwargs)
    return wrapped


def uid():
    """The id of the logged-in user. Every Manager query is scoped by this."""
    return current_user()["id"]


# ---------------------------------------------------------------- helpers

def _safe_next(value):
    value = value or ""
    if value.startswith(HOME) and "//" not in value and "\\" not in value and "\n" not in value:
        return value
    return HOME


def _email_key(email):
    return "email:" + hashlib.sha256(email.encode("utf-8")).hexdigest()[:20]


def _email_limited(bucket, email, limit, minutes, record):
    """Rate limit per email address (on top of the per-IP limit), so one account cannot be hammered from many addresses."""
    key = _email_key(email)
    since = iso_utc(utcnow() - timedelta(minutes=minutes))
    n = query("SELECT COUNT(*) AS n FROM rate_events WHERE bucket = ? AND ip = ? AND at >= ?", (bucket, key, since), one=True)["n"]
    if n >= limit:
        return True
    if record:
        execute("INSERT INTO rate_events (bucket, ip, at) VALUES (?, ?, ?)", (bucket, key, iso_utc()))
    return False


def check_password(pw):
    if len(pw) < MIN_PASSWORD:
        return f"Use at least {MIN_PASSWORD} characters."
    if len(pw) > MAX_PASSWORD:
        return f"Use at most {MAX_PASSWORD} characters."
    if pw.strip().lower() in {"password123", "1234567890", "qwertyuiop", "passwordpassword"}:
        return "That password is too easy to guess."
    return ""


def _new_token(user_id, purpose):
    raw = secrets.token_urlsafe(32)
    now = utcnow()
    execute("UPDATE user_tokens SET used_at = ? WHERE user_id = ? AND purpose = ? AND used_at IS NULL", (iso_utc(now), user_id, purpose))
    execute("INSERT INTO user_tokens (user_id, purpose, token_hash, expires_at, created_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, purpose, hashlib.sha256(raw.encode()).hexdigest(), iso_utc(now + timedelta(hours=TOKEN_HOURS[purpose])), iso_utc(now)))
    return raw


def _use_token(raw, purpose):
    """The user id when the token is valid and unused (it is then marked used), else None."""
    if not raw or len(raw) > 100:
        return None
    h = hashlib.sha256(raw.encode()).hexdigest()
    db = get_db()
    row = db.execute("SELECT * FROM user_tokens WHERE token_hash = ? AND purpose = ?", (h, purpose)).fetchone()
    if not row or row["used_at"] or row["expires_at"] < iso_utc():
        return None
    claimed = db.execute("UPDATE user_tokens SET used_at = ? WHERE id = ? AND used_at IS NULL", (iso_utc(), row["id"])).rowcount
    db.commit()
    return row["user_id"] if claimed else None


def _site(path):
    from flask import current_app
    return current_app.config["SITE_URL"] + path


def send_verification(user_id, email):
    """Best effort: signup must work without email. Returns True when a message went out."""
    if not mail.available():
        return False
    token = _new_token(user_id, "verify_email")
    try:
        mail.send(email, "Confirm your Scholar Manager email",
                  f"Confirm your email address for Scholar Manager:\n\n{_site('/account/verify/' + token)}\n\nThe link works for 3 days. "
                  "If you did not create this account, ignore this message.\n")
        return True
    except Exception:
        return False


def _start_session(user_id):
    session.clear()
    session.permanent = True
    session["user_id"] = user_id
    execute("UPDATE users SET last_login_at = ? WHERE id = ?", (iso_utc(), user_id))


# ---------------------------------------------------------------- pages

@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user():
        return redirect(HOME)
    errors, form = {}, {"name": "", "email": ""}
    if request.method == "POST":
        form = {"name": clean(request.form.get("name"), 80), "email": clean(request.form.get("email"), 254).lower()}
        password = request.form.get("password", "")
        if rate_limited("user_signup", 10, 60, record=False):
            errors["form"] = "Too many sign-ups from your network. Please try again later."
        else:
            if not valid_email(form["email"]):
                errors["email"] = "Enter a valid email address."
            msg = check_password(password)
            if msg:
                errors["password"] = msg
            if password != request.form.get("password2", ""):
                errors["password2"] = "The two passwords do not match."
            if request.form.get("terms") != "1":
                errors["terms"] = "Please agree to the terms and privacy policy."
            if not errors and query("SELECT 1 FROM users WHERE email = ?", (form["email"],), one=True):
                errors["email"] = "That email already has an account. Log in, or reset your password."
            if not errors:
                rate_limited("user_signup", 10, 60)
                user_id = execute("INSERT INTO users (email, password_hash, display_name, created_at) VALUES (?, ?, ?, ?)",
                                  (form["email"], generate_password_hash(password), form["name"], iso_utc()))
                sent = send_verification(user_id, form["email"])
                _start_session(user_id)
                flash("Welcome to Scholar Manager." + (" We sent you a link to confirm your email." if sent else ""), "success")
                return redirect(HOME)
    return render_template("manager/auth_signup.html", errors=errors, form=form, min_password=MIN_PASSWORD, meta=_meta("Create your account"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(HOME)
    error, email = "", ""
    if request.method == "POST":
        email = clean(request.form.get("email"), 254).lower()
        password = request.form.get("password", "")[:MAX_PASSWORD + 1]
        if rate_limited("user_login", 10, 15, record=False) or _email_limited("user_login_email", email, 8, 15, record=False):
            error = "Too many attempts. Please wait 15 minutes and try again."
        else:
            user = query("SELECT * FROM users WHERE email = ?", (email,), one=True)
            ok = check_password_hash(user["password_hash"] if user else _DUMMY_HASH, password)
            if user and ok and user["status"] == "active":
                _start_session(user["id"])
                return redirect(_safe_next(request.args.get("next")))
            rate_limited("user_login", 10, 15)
            _email_limited("user_login_email", email, 8, 15, record=True)
            error = "That email and password don't match an account."
    return render_template("manager/auth_login.html", error=error, email=email, meta=_meta("Log in"))


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("account.login"))


@bp.route("/forgot", methods=["GET", "POST"])
def forgot():
    sent = False
    if request.method == "POST":
        email = clean(request.form.get("email"), 254).lower()
        if rate_limited("user_forgot", 5, 60) or _email_limited("user_forgot_email", email, 3, 60, record=True):
            abort(429)
        user = query("SELECT * FROM users WHERE email = ? AND status = 'active'", (email,), one=True)
        if user and mail.available():
            token = _new_token(user["id"], "reset_password")
            try:
                mail.send(email, "Reset your Scholar Manager password",
                          f"Choose a new password:\n\n{_site('/account/reset/' + token)}\n\nThe link works for 2 hours and only once. "
                          "If you did not ask for this, ignore this message: your password is unchanged.\n")
            except Exception:
                pass
        sent = True   # the same answer whether or not the address has an account
    return render_template("manager/auth_forgot.html", sent=sent, email_ready=mail.available(), meta=_meta("Reset your password"))


@bp.route("/reset/<token>", methods=["GET", "POST"])
def reset(token):
    h = hashlib.sha256(token.encode()).hexdigest() if len(token) <= 100 else ""
    row = query("SELECT * FROM user_tokens WHERE token_hash = ? AND purpose = 'reset_password' AND used_at IS NULL AND expires_at > ?",
                (h, iso_utc()), one=True)
    error = ""
    if request.method == "POST" and row:
        pw = request.form.get("password", "")
        error = check_password(pw) or ("" if pw == request.form.get("password2", "") else "The two passwords do not match.")
        if not error:
            user_id = _use_token(token, "reset_password")
            if user_id:
                execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(pw), user_id))
                flash("Your password was changed. Log in with the new one.", "success")
                return redirect(url_for("account.login"))
            row = None
    return render_template("manager/auth_reset.html", valid=bool(row), error=error, token=token, min_password=MIN_PASSWORD, meta=_meta("Choose a new password"))


@bp.get("/verify/<token>")
def verify(token):
    user_id = _use_token(token, "verify_email")
    if user_id:
        execute("UPDATE users SET email_verified_at = ? WHERE id = ?", (iso_utc(), user_id))
        flash("Your email is confirmed.", "success")
    else:
        flash("That confirmation link is invalid or has expired.", "error")
    return redirect(HOME if current_user() else url_for("account.login"))


def _limited(bucket, user_id, limit, minutes):
    from .limits import limited
    return limited(bucket, user_id, limit, minutes)


@bp.put("/password")
@api_login_required
def change_password():
    """Signed-in password change. Needs the current password; other devices stay signed in only until their cookie lapses, so the session is renewed."""
    user = current_user()
    b = request.get_json(silent=True) or {}
    if _limited("mgr_pw_change", user["id"], 8, 60):
        return jsonify(error="Too many attempts. Please try again later."), 429
    row = query("SELECT password_hash FROM users WHERE id = ?", (user["id"],), one=True)
    if not check_password_hash(row["password_hash"], str(b.get("current") or "")[:MAX_PASSWORD + 1]):
        return jsonify(error="Your current password is not right.", fields={"current": "Your current password is not right."}), 400
    new = str(b.get("new") or "")
    err = check_password(new)
    if err:
        return jsonify(error=err, fields={"new": err}), 400
    execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(new), user["id"]))
    csrf = session.get("_csrf")
    _start_session(user["id"])
    if csrf:
        session["_csrf"] = csrf
    return jsonify(ok=True)


@bp.post("/resend-verification")
@api_login_required
def resend_verification():
    user = current_user()
    if user["email_verified_at"]:
        return jsonify(ok=True)
    if _limited("mgr_resend", user["id"], 3, 60):
        return jsonify(error="Too many requests. Please try again later."), 429
    if not send_verification(user["id"], user["email"]):
        return jsonify(error="Email is not set up on this site, so a message could not be sent."), 400
    return jsonify(ok=True)


def _meta(title):
    from ..public import page_meta
    return page_meta(f"{title} | Scholar Manager", "Your private Scholar Manager workspace.", noindex=True)


# Only these characters may appear in a display name or title that is shown back to the user.
NAME_RE = re.compile(r"[^\w\s.'-]", re.U)
