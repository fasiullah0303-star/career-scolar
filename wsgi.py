"""WSGI entry point: `gunicorn wsgi:app` in production, `flask --app wsgi run` locally.

If a `.env` file sits next to this file, its KEY=value lines are loaded into the
environment first. Values already set by the host (dashboard variables) win.
"""
import os
from pathlib import Path


def _load_dotenv(path):
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


_load_dotenv(Path(__file__).resolve().parent / ".env")

from app import create_app  # noqa: E402

app = create_app()
