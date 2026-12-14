"""A fingerprint of every Google integration a page carries, used to prove SEO work never changes them.

`fingerprint()` reads a rendered page and its Content-Security-Policy header and returns only the
Google-related parts: the Tag Manager loader and noscript, the AdSense and Search Console meta tags, the
`data-ga` / `data-gtm` / `data-adsense` switches on <body>, every Google host the page loads from, every tracking or
publisher ID, and the Google tokens of the CSP. `tests/fixtures/google_baseline.json` holds the
fingerprints taken from the commit before the SEO work (see the generator at the bottom of this file).

Run `python -m tests.google_guard --write` only when an integration is changed ON PURPOSE.

Phase 2 (cookie consent) was such a change: Google Tag Manager is no longer in the page at all (no inline loader, no
<noscript> iframe). /static/js/site.js loads it only after the visitor allows analytics, so the fingerprints now record
`gtm_loader: null`, no noscript, and the Tag Manager ID once, as the `data-gtm` switch on <body>.
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = Path(__file__).resolve().parent / "fixtures" / "google_baseline.json"

GTM_LOADER = re.compile(r'<script nonce="[^"]*">(\(function\(w,d,s,l,i\).*?)</script>', re.S)
GTM_NOSCRIPT = re.compile(r"<noscript><iframe[^>]*googletagmanager[^>]*></iframe></noscript>")
META_GOOGLE = re.compile(r'<meta name="google[^"]*"[^>]*>')
BODY_SWITCHES = re.compile(r'<body[^>]*?(data-ga="[^"]*")\s+(data-gtm="[^"]*")\s+(data-adsense="[^"]*")', re.S)
ADS_INS = re.compile(r"<ins class=\"adsbygoogle\"[^>]*>")
HOSTS = re.compile(r'(?:src|href)="(https?://[^"/]*(?:google|gstatic|doubleclick)[^"/]*)')
IDS = re.compile(r"\b(GTM-[A-Z0-9]{4,12}|G-[A-Z0-9]{6,12}|UA-\d+-\d+|ca-pub-\d+)\b")
GOOGLE_WORDS = ("google", "gstatic", "doubleclick", "adtrafficquality")

# One page of every kind that carries the shared layout.
PAGES = ["/", "/scholarships", "/jobs", "/research-internships", "/guides", "/deadlines", "/countries",
         "/fully-funded-scholarships", "/opportunities-in/germany", "/about", "/cookies",
         "/scholarships/gates-cambridge-scholarship-2027-28", "/jobs/hzdr-summer-student-program-2027",
         "/guides/scholarship-document-checklist", "/saved"]


def csp_google_tokens(csp):
    """{directive: [tokens that mention Google or Tag Manager]} with the per-request nonce made constant."""
    out = {}
    for part in (csp or "").split(";"):
        bits = part.strip().split()
        if not bits:
            continue
        keep = sorted(("'nonce-*'" if t.startswith("'nonce-") else t) for t in bits[1:]
                      if t.startswith("'nonce-") or any(w in t for w in GOOGLE_WORDS))
        if keep:
            out[bits[0]] = keep
    return out


def fingerprint(html, csp=""):
    loader = GTM_LOADER.search(html)
    sw = BODY_SWITCHES.search(html)
    ids = sorted(IDS.findall(html))
    return {
        "gtm_loader": loader.group(1) if loader else None,
        "gtm_loader_count": len(re.findall(r"googletagmanager\.com/gtm\.js\?id=", html)),
        "gtm_noscript": GTM_NOSCRIPT.findall(html),
        "meta_google": META_GOOGLE.findall(html),
        "body_switches": list(sw.groups()) if sw else None,
        "adsense_slots": ADS_INS.findall(html),
        "google_hosts": sorted(set(HOSTS.findall(html))),
        "ids": {i: ids.count(i) for i in sorted(set(ids))},
        "csp_google": csp_google_tokens(csp),
    }


def site_js_consent_hash():
    """Hash of the consent / analytics / ads loader in site.js (it must not change by accident)."""
    js = (ROOT / "app" / "static" / "js" / "site.js").read_text(encoding="utf-8")
    block = js[js.index("/* ---------- consent, analytics and ads"):js.index("function focusErrors()")]
    return hashlib.sha256(block.encode("utf-8")).hexdigest()


def template_hash(name, start, end):
    text = (ROOT / "app" / "templates" / name).read_text(encoding="utf-8")
    a = text.index(start)
    b = text.index(end, a + len(start)) if end != start else a
    assert b > a, (name, start)
    return hashlib.sha256(text[a:b].encode("utf-8")).hexdigest()


def static_hashes():
    """Hashes of the source that decides what Google code is emitted."""
    return {
        "site.js consent block": site_js_consent_hash(),
        "base.html consent switches (no GTM loader in the page)": template_hash("base.html", "{#- Google Tag Manager, Google Analytics and AdSense are NOT in this page.", "{% include \"_icons.html\" %}"),
        "base.html cookie banner": template_hash("base.html", '{% if consent_analytics or consent_ads %}\n<div class="cookie-bar"', "</body>"),
        "base.html verification+adsense meta": template_hash("base.html", "{% if settings.search_console_token %}", '<meta name="theme-color"'),
        "_macros.html ad slot": template_hash("_macros.html", "{% if settings.adsense_publisher_id %}", "{% endif %}"),
    }


def render_scenarios(tmp_dir, monkeypatch=None):
    """Render PAGES in three setups and return {scenario: {path: (status, fingerprint)}}.

    default   the production setup: GTM-PD6ZQF8P from the code, no GA4 / AdSense / Search Console setting;
    all_on    GA4, AdSense and the Search Console token filled in the settings table;
    gtm_off   GTM switched off (GTM_ID empty), as the code allows."""
    from app import create_app
    from app.db import connect

    out = {}
    env_keys = ("SECRET_KEY", "DATABASE_PATH", "SITE_URL", "GTM_ID")
    saved = {k: os.environ.get(k) for k in env_keys}
    try:
        for name in ("default", "all_on", "gtm_off"):
            os.environ.update(SECRET_KEY="test-secret", DATABASE_PATH=str(Path(tmp_dir) / f"{name}.db"), SITE_URL="https://example.org")
            if name == "gtm_off":
                os.environ["GTM_ID"] = ""
            else:
                os.environ.pop("GTM_ID", None)
            app = create_app({"TESTING": True})
            app.test_cli_runner().invoke(args=["seed"])
            if name == "all_on":
                conn = connect(app.config["DATABASE"])
                for k, v in (("ga_measurement_id", "G-TESTGA4ID1"), ("adsense_publisher_id", "ca-pub-1234567890123456"),
                             ("search_console_token", "test-token_123")):
                    conn.execute("UPDATE settings SET value = ? WHERE key = ?", (v, k))
                conn.commit()
                conn.close()
            client = app.test_client()
            out[name] = {}
            for path in PAGES:
                r = client.get(path)
                out[name][path] = [r.status_code, fingerprint(r.get_data(as_text=True), r.headers.get("Content-Security-Policy", ""))]
            if name == "default":
                out["_ads_txt_default"] = client.get("/ads.txt").status_code
            if name == "all_on":
                r = client.get("/ads.txt")
                out["_ads_txt_all_on"] = [r.status_code, r.get_data(as_text=True)]
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    return out


def snapshot(tmp_dir):
    data = render_scenarios(tmp_dir)
    data["_static_hashes"] = static_hashes()
    return data


if __name__ == "__main__":
    import tempfile
    if "--write" not in sys.argv:
        sys.exit("Pass --write to (re)create tests/fixtures/google_baseline.json")
    sys.path.insert(0, str(ROOT))
    with tempfile.TemporaryDirectory() as tmp:
        snap = snapshot(tmp)
    BASELINE.parent.mkdir(parents=True, exist_ok=True)
    BASELINE.write_text(json.dumps(snap, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", BASELINE, "pages:", len(PAGES))
