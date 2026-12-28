"""Scholar Buddy: the floating companion. It only links to the existing Scholar AI page; it has no AI backend of its own."""
import re
from pathlib import Path

import pytest

from app import create_app

ROOT = Path(__file__).resolve().parents[1]
JS = (ROOT / "app/static/js/scholar-buddy.js").read_text(encoding="utf-8")
FX = (ROOT / "app/static/js/scholar-buddy-fx.js").read_text(encoding="utf-8")
CSS = (ROOT / "app/static/css/scholar-buddy.css").read_text(encoding="utf-8")
TPL = (ROOT / "app/templates/_buddy.html").read_text(encoding="utf-8")


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    return app.test_client()


def test_buddy_is_on_public_pages_and_links_to_scholar_ai(client):
    for path in ("/", "/scholarship-matcher", "/scholarship-matcher/discover", "/scholarships", "/jobs"):
        html = client.get(path).get_data(as_text=True)
        assert "data-sb" in html and 'href="/scholarship-matcher/assistant"' in html, path
        assert "css/scholar-buddy.css" in html and "js/scholar-buddy.js" in html, path


def test_scholar_ai_page_has_no_second_buddy(client):
    html = client.get("/scholarship-matcher/assistant").get_data(as_text=True)
    assert "data-sb" not in html and "scholar-buddy" not in html and "data-ai" in html


def test_buddy_has_no_ai_backend_and_no_unsafe_patterns():
    assert not re.search(r"fetch\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource", JS), "the buddy must not call any service"
    assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(|new Function", JS)
    assert "http://" not in JS and "https://" not in JS and "groq" not in JS.lower() and "openrouter" not in JS.lower()
    assert "textContent" in JS


def test_buddy_storage_and_accessibility():
    keys = set(re.findall(r'localStorage\.(?:get|set|remove)Item\(\s*(\w+|"[^"]+")', JS))
    assert 'KEY = "cs_buddy"' in JS and 'SEEN = "cs_buddy_seen"' in JS and "cs_profile" not in JS
    assert "prefers-reduced-motion" in JS and "prefers-reduced-motion" in CSS
    assert "aria-label" in TPL and "data-sb-min" in TPL and "data-sb-restore" in TPL
    assert "style=" not in TPL, "inline styles are blocked by the site's content security policy"
    assert "touch-action: none" in CSS and "@media print" in CSS
    assert all(c in (CSS + TPL).lower() for c in ("#080f24", "#2563eb", "#22d3ee", "#8b5cf6", "#f8fafc"))
    assert not re.search(r"#(?:ff|f[0-9a-f]|e[0-9a-f])[0-9a-f]{4}\b|#d8ad48|#1456d9", (CSS + TPL).lower().replace("#f8fafc", ""))


def test_cookie_banner_stays_above_the_buddy():
    z = lambda text, sel: int(re.search(re.escape(sel) + r"[^}]*z-index:\s*(\d+)", text).group(1))
    site = (ROOT / "app/static/css/site.css").read_text(encoding="utf-8")
    assert z(site, ".cookie-bar {") > z(CSS, ".sb {")


def test_buddy_is_removed_by_delete_my_data():
    assert '"cs_buddy"' in (ROOT / "app/static/js/discover.js").read_text(encoding="utf-8")


def test_animations_are_pure_presentation():
    """Scholar Buddy 2.0 is entertainment only: both scripts are free of network calls, AI wording and student data."""
    for name, src in (("scholar-buddy.js", JS), ("scholar-buddy-fx.js", FX)):
        assert not re.search(r"fetch\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource", src), name
        assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(|new Function", src), name
        assert not re.search(r"groq|openrouter|gemini|/api/|scholar_ai|cs_profile|cs_saved|apikey", src, re.I), name
        assert not re.search(r"location\.(assign|href)|history\.(push|replace)State", src), name
    assert not re.search(r"localStorage|sessionStorage|document\.cookie", FX), "the animation file stores nothing"
    assert 'data-fx="' in TPL and "scholar-buddy-fx.js" in TPL and "scholar-buddy-fx" not in (ROOT / "app/templates/base.html").read_text(encoding="utf-8")


def test_all_ten_moods_and_the_requested_interactions_exist():
    for mood in ("happy", "sleepy", "dancing", "crazy", "shy", "angry", "surprised", "curious", "excited", "bored"):
        assert f"def('{mood}','mood'" in FX, mood
    for anim in ("glass", "peekaboo", "edgewalk", "fall", "ball", "examine", "throw", "floatobj", "stretch", "hands", "adjust", "poses", "spin", "magic", "sit", "explorer"):
        assert f"def('{anim}'," in FX, anim
    # the palette stays blue / cyan / violet / white
    assert not re.search(r"#(?:ff|f[0-9a-f]|e[0-9a-f])[0-9a-f]{4}\b", FX.lower().replace("#f8fafc", ""))


def test_behaviour_engine_rules():
    for needle in ('"visibilitychange"', "reduce", "CD = {", "PRI = {", "armTimers", "clearTimers", "goSleep"):
        assert needle in JS, needle
    assert re.search(r"\.sb \{[^}]*right: 18px; bottom: 18px", CSS) and not re.search(r"\.sb \{[^}]*left: 18px", CSS), "default position is the bottom-right"


# ---------- event-based behaviour (Director) ----------
def _rows():
    return re.findall(r'\{ k: "(\w+)",(?: g: "\w+",)? ev: "(\w+)", a: (\[[^\]]*\]|"AMB"|SHOW), p: (\d)', JS)


def test_reaction_table_covers_the_approved_events():
    keys = {k for k, *_ in _rows()}
    for k in ("welcome", "welcomeBack", "pgDiscover", "pg404", "matchesFirst", "matchesMore", "eligYes", "eligNo", "profileFull", "deadline", "save", "save5",
              "compare", "remind", "calendar", "apply", "appYes", "appNo", "copy", "palette", "error", "tabShort", "tabLong", "wake", "article"):
        assert k in keys, k


def test_every_reaction_animation_exists_in_the_fx_file():
    ids = set(re.findall(r"def\('(\w+)'", FX))
    used = set()
    for _, _, a, _ in _rows():
        used |= set(re.findall(r'"(\w+)"', a))
    for m in re.finditer(r"AMB = \{(.*?)\};", JS, re.S):
        used |= set(re.findall(r"(\w+): \d", m.group(1)))
    used -= {"AMB"}
    assert used and not (used - ids), used - ids


def test_speech_bubbles_only_for_major_moments():
    said = {k for k in re.findall(r'k: "(\w+)"[^\n]*? say: "', JS)}
    assert said == {"welcome", "welcomeBack", "pg404", "matchesFirst", "matchesMore", "deadline", "appYes", "appNo", "tabLong"}, said


def test_attention_budget_and_calm_rules_exist():
    assert "BUDGET = 3" in JS and "WINDOW = 300000" in JS
    assert "n - lastScroll > 2500" in JS and "typingNow()" in JS and 'document.querySelector("dialog[open]")' in JS
    assert "visibilitychange" in JS


def test_no_clock_based_nudges():
    low = JS.lower()
    assert "late night" not in low and "getHours" not in JS
    assert not re.search(r"(15|30)\s*\*\s*60\s*\*\s*1000|900000\s*\)\s*\{\s*say", JS), "no fixed 15/30 minute reminders"


def test_discover_reports_events_without_touching_the_buddy():
    d = (ROOT / "app/static/js/discover.js").read_text(encoding="utf-8")
    for ev in ("save", "compare", "appstatus", "matches", "search", "profile", "remind", "error"):
        assert f'ev: "{ev}"' in d, ev
    assert 'ev: "elig"' in (ROOT / "app/static/js/detail-fit.js").read_text(encoding="utf-8")      # the eligibility reaction now comes from the one listing page
    assert "scholar-buddy" not in d and "CSBuddyFX" not in d


def test_no_manual_menu_and_no_random_tricks():
    for gone in ("data-sb-fun", "data-sb-menu", "data-sb-act", "data-sb-quiet", 'role="switch"'):
        assert gone not in TPL and gone not in JS, gone
    for gone in (".sb-menu", ".sb-fun", ".sb-quiet"):
        assert gone not in CSS, gone
    assert "longTimer" not in JS and "autoTick" not in JS and "AMB" not in JS and "SHOW" not in JS, "nothing happens without a real event"
    assert not re.search(r'k: "(ambient|idle30|idleRest|show)"', JS)
    link = re.search(r'<a class="sb-char".*?</a>', TPL, re.S).group(0)
    assert "matcher.assistant" in link


def test_it_only_falls_asleep_when_the_visitor_is_inactive():
    assert "60000 - since" in JS and "goSleep" in JS
