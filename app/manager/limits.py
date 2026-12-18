"""Per-user rate limits (the site's own limiter is per IP). Uses the same rate_events table, with the user id as the key."""
from datetime import timedelta

from ..db import execute, query
from ..utils import iso_utc, utcnow


def limited(bucket, user_id, limit, minutes, record=True):
    from flask import current_app
    if current_app.config.get("MANAGER_MODE") == "local":
        from ..security import client_ip
        key = f"ip:{client_ip()}"        # no accounts: limit per network address, like the rest of the site
    else:
        key = f"user:{int(user_id)}"
    since = iso_utc(utcnow() - timedelta(minutes=minutes))
    n = query("SELECT COUNT(*) AS n FROM rate_events WHERE bucket = ? AND ip = ? AND at >= ?", (bucket, key, since), one=True)["n"]
    if n >= limit:
        return True
    if record:
        execute("INSERT INTO rate_events (bucket, ip, at) VALUES (?, ?, ?)", (bucket, key, iso_utc()))
    return False
