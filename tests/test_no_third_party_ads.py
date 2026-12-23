"""No third-party ad network runs on the site (AdSense review): no ad scripts, no ad hosts in the CSP, no verification file."""
import re

from app import create_app

AD_HOSTS = ("5gvci.com", "nap5k.com", "n6wxm.com", "my.rtmark.net", "jhnwr.com", "ldrws.com", "al5sm.com", "quge5.com", "monetag", "propeller")


def test_no_page_loads_an_ad_network():
    c = create_app().test_client()
    for path in ("/", "/scholarships", "/jobs", "/internships", "/guides", "/countries", "/about", "/contact", "/privacy",
                 "/cookies", "/terms", "/cv-builder", "/scholarship-matcher", "/search?q=x", "/no-such-page"):
        r = c.get(path)
        text = r.get_data(as_text=True).lower() + " " + r.headers.get("Content-Security-Policy", "").lower()
        for host in AD_HOSTS:
            assert host not in text, (path, host)
        assert "dataset.zone" not in text, path


def test_the_monetag_verification_file_is_gone():
    assert create_app().test_client().get("/sw.js").status_code == 404


def test_csp_allows_no_ad_host_and_no_unsafe_inline_script():
    csp = create_app().test_client().get("/").headers["Content-Security-Policy"]
    script = [d for d in csp.split("; ") if d.startswith("script-src")][0]
    assert "'unsafe-inline'" not in script and "'unsafe-eval'" not in script
    assert not re.search(r"https://(?!www\.googletagmanager\.com)[a-z0-9.-]+", script) or "pagead2.googlesyndication.com" in script
