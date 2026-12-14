"""Google integrations must survive every SEO change: Tag Manager, AdSense, Analytics switches, Search Console, ads.txt.

The expected values are in tests/fixtures/google_baseline.json, taken from the commit before the SEO work.
If one of these tests fails, an SEO change touched an integration: undo that change instead of updating
the baseline (the Phase 2 consent work is the one deliberate exception: see tests/google_guard.py) (regenerate it only for a deliberate integration change: python -m tests.google_guard --write).
"""
import json
import re

import pytest

from tests import google_guard as GG

BASE = json.loads(GG.BASELINE.read_text(encoding="utf-8"))
GTM = "GTM-PD6ZQF8P"
ADSENSE_META_ID = "ca-pub-6620264685340583"  # hard-coded in base.html, kept exactly as it is


@pytest.fixture(scope="module")
def now(tmp_path_factory):
    return GG.snapshot(tmp_path_factory.mktemp("google"))


def test_the_baseline_describes_the_live_setup():
    d = BASE["default"]["/"][1]
    assert d["ids"] == {GTM: 1, ADSENSE_META_ID: 1}          # nothing else is tracked or advertised; the GTM ID is only the data-gtm switch
    assert d["gtm_loader"] is None and d["gtm_loader_count"] == 0 and d["gtm_noscript"] == []   # nothing loads before consent
    assert d["meta_google"] == [f'<meta name="google-adsense-account" content="{ADSENSE_META_ID}">']
    assert d["body_switches"] == ['data-ga=""', f'data-gtm="{GTM}"', 'data-adsense=""']


@pytest.mark.parametrize("scenario", ["default", "all_on", "gtm_off"])
def test_every_page_has_exactly_the_baseline_google_tags(now, scenario):
    for path, (status, fp) in BASE[scenario].items():
        got_status, got = now[scenario][path]
        assert got_status == status, (scenario, path)
        assert got == fp, (scenario, path)


def test_source_that_emits_google_code_is_unchanged(now):
    assert now["_static_hashes"] == BASE["_static_hashes"]


def test_ads_txt_behaviour_is_unchanged(now):
    assert now["_ads_txt_default"] == BASE["_ads_txt_default"] == 404       # empty publisher setting -> 404, as before
    assert now["_ads_txt_all_on"] == BASE["_ads_txt_all_on"]               # with a publisher ID -> the same line as before


def test_no_new_tracking_ids_or_duplicate_tags_on_any_public_page(now):
    for scenario, pages in BASE.items():
        if scenario.startswith("_"):
            continue
        for path in pages:
            fp = now[scenario][path][1]
            ids = fp["ids"]
            assert all(i.startswith(("GTM-", "ca-pub-", "G-")) for i in ids), (scenario, path, ids)
            assert ids.get(GTM, 0) in (0, 1), (scenario, path)                # the data-gtm switch only
            assert fp["gtm_loader_count"] == 0 and fp["gtm_noscript"] == [], (scenario, path)   # no loader, no noscript: GTM starts only after consent
            assert len(fp["meta_google"]) <= 2


def test_search_console_token_still_renders_when_set(now):
    metas = now["all_on"]["/"][1]["meta_google"]
    assert '<meta name="google-site-verification" content="test-token_123">' in metas
    assert sum("google-site-verification" in m for m in metas) == 1
    assert not any("google-site-verification" in m for m in now["default"]["/"][1]["meta_google"])  # live: no token set


def test_admin_can_still_save_the_google_settings(tmp_path, monkeypatch):
    from tests.test_app import ADMIN_EMAIL, ADMIN_PASSWORD, csrf_from, login  # noqa: F401
    from app import create_app
    from werkzeug.security import generate_password_hash
    from app.db import connect
    from app.utils import iso_utc
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    conn = connect(app.config["DATABASE"])
    conn.execute("INSERT INTO admin_users (email, password_hash, created_at) VALUES (?, ?, ?)",
                 (ADMIN_EMAIL, generate_password_hash(ADMIN_PASSWORD), iso_utc()))
    conn.commit()
    conn.close()
    c = app.test_client()
    login(c)
    page = c.get("/admin/settings").get_data(as_text=True)
    for name in ("adsense_publisher_id", "ga_measurement_id", "search_console_token"):
        assert f'name="{name}"' in page
