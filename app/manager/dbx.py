"""Where Scholar Manager reads and writes a user's rows.

accounts mode: the site database, scoped by user id (the original design).
local mode:    an in-memory copy of the data the visitor's own browser sent with this one request (see local.py). It is thrown away when
               the request ends, so nothing personal is ever written to the server. If a request reaches this point without such a copy,
               we fail loudly instead of silently falling back to the site database."""
from flask import current_app, g

from ..db import get_db as _site_db


def is_local():
    return current_app.config.get("MANAGER_MODE") == "local"


def get_db():
    if is_local():
        db = g.get("mgr_local_db")
        if db is None:
            raise RuntimeError("Scholar Manager local mode: no workspace is loaded for this request.")
        return db
    return _site_db()
