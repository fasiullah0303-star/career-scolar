"""The three tools (CV builder, Scholarship Matcher, Scholar Manager): what their public pages and policies say must match what they do."""
import html as htmllib
import re
from pathlib import Path

from tests.test_app import app, client  # noqa: F401  (shared fixtures)

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "app" / "static"


def flat(page):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", page)))


def test_no_public_page_asks_a_third_party_for_fonts():
    for path in (ROOT / "app" / "templates").rglob("*.html"):
        if "admin" in path.parts:
            continue                       # the owner's admin screens are not public pages
        text = path.read_text(encoding="utf-8")
        assert "fonts.googleapis.com" not in text and "fonts.gstatic.com" not in text, path.name


def test_every_font_file_the_cv_builder_needs_is_hosted_here():
    css = (STATIC / "css" / "cv-fonts.css").read_text(encoding="utf-8")
    files = re.findall(r'url\("\.\./fonts/cv/([^"]+)"\)', css)
    assert len(files) >= 6 and all((STATIC / "fonts" / "cv" / f).read_bytes()[:4] == b"wOF2" for f in files)
    families = set(re.findall(r'font-family: "([^"]+)"', css))
    themes = (STATIC / "css" / "cv-themes.css").read_text(encoding="utf-8")
    for fam in ("DM Sans", "Lora", "Playfair Display"):
        assert fam in families and fam in themes, fam
    assert "JetBrains Mono" in families
    assert (STATIC / "fonts" / "cv" / "LICENSES.txt").exists()


def test_cv_builder_page_explains_the_tool_and_hides_the_explanation_when_printing(client):
    page = client.get("/cv-builder").get_data(as_text=True)
    text = flat(page)
    assert "cv-fonts.css" in page and "fonts.googleapis.com" not in page
    for needle in ("About this CV builder", "How it works", "Which theme to choose", "ATS Professional", "Your data stays on your device",
                   "Do I need an account, and does it cost anything?"):
        assert needle in text, needle
    for slug in ("building-an-academic-cv-that-is-easy-to-scan", "scholarship-document-checklist"):
        assert f'href="/guides/{slug}"' in page, slug
    assert ".cv-about" in (STATIC / "css" / "cv-themes.css").read_text(encoding="utf-8")      # not printed with the CV


def test_policies_describe_the_scholar_manager_and_the_fonts(client):
    privacy = flat(client.get("/privacy").get_data(as_text=True))
    for needle in ("Scholar Manager, what stays in your browser", "there is no account", "Scholar Manager, what is sent",
                   "in memory", "Groq", "never their contents", "Download backup"):
        assert needle in privacy, needle
    assert "Fonts: every public page, including the CV builder, uses fonts hosted on this site" in privacy
    cookies = flat(client.get("/cookies").get_data(as_text=True))
    assert "No page asks Google's servers for fonts" in cookies


def test_matcher_page_claims_match_the_privacy_policy(client):
    page = flat(client.get("/scholarship-matcher").get_data(as_text=True))
    assert "No account required" in page and "stay in this browser" in page
    privacy = flat(client.get("/privacy").get_data(as_text=True))
    assert "the profile is sent to our server to compute the result and is not saved there" in privacy
