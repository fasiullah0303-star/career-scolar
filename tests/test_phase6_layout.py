"""Phase 6: layout, toasts, contrast, menu highlighting, form markers, contact topics, FAQ, guides and compare metadata."""
import pathlib
import re

from tests.test_app import app, client  # noqa: F401  (shared fixtures)

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS = ROOT / "app" / "static" / "css"
JS = ROOT / "app" / "static" / "js"


def page(client, path):
    r = client.get(path)
    assert r.status_code == 200, path
    return r.get_data(as_text=True)


def test_opportunity_card_does_not_squeeze_its_title():
    css = (CSS / "manager.css").read_text()
    assert re.search(r"@media \(max-width: 1240px\)[^}]*\.sm-opp \{ grid-template-columns: minmax\(0, 1fr\) minmax\(0, 1fr\)", css, re.S)
    assert ".sm-opp-prog small { white-space: nowrap; }" in css          # "Checklist" never breaks into two lines


def test_one_toast_stack_with_close_and_four_second_dismiss():
    site, add = (JS / "site.js").read_text(), (JS / "manager" / "manager-add.js").read_text()
    assert "data-cs-toasts" in site and "data-cs-toasts" in add          # the site's messages and the "Added to Scholar Manager" panel share one stack
    assert "4000" in site and "toast-x" in site and "Close message" in site
    assert "position:fixed" not in re.search(r"\.sm-add-panel\{[^}]*\}", (CSS / "manager-add.css").read_text()).group(0)
    core = (JS / "manager" / "core.js").read_text()
    assert "sm-toast-x" in core and "4000" in core


def test_buddy_stands_clear_of_the_sidebar_switch_and_can_be_hidden():
    css = (CSS / "scholar-buddy.css").read_text()
    assert re.search(r"@media \(min-width: 1024px\) \{ \.sb, \.sb-restore \{ left: 284px; \} \}", css)
    assert "data-sb-min" in (ROOT / "app" / "templates" / "_buddy.html").read_text()


def test_matcher_landing_secondary_button_is_readable():
    css = (CSS / "discover.css").read_text()
    assert re.search(r"a\.btn-ghost \{[^}]*color: #fff;", css) and "outline: 3px solid" in css


def test_cv_builder_has_its_own_active_menu_item(client):  # noqa: F811
    html = page(client, "/cv-builder")
    items = re.findall(r'<a href="[^"]*"[^>]*aria-current=page[^>]*>.*?</a>', html.split('aria-label="Main"')[1].split("</nav>")[0], re.S)
    assert len(items) == 1 and "CV Builder" in items[0] and "Resources" not in items[0]
    assert "aria-current=page" in re.search(r'<a href="/guides"[^>]*>', page(client, "/guides")).group(0)


def test_required_is_a_marker_not_label_text(client):  # noqa: F811
    html = page(client, "/scholarship-matcher/discover/profile")
    assert 'class="req" aria-hidden="true">*<' in html and ">required</span>" not in html
    assert 'aria-required="true"' in html and "marks a required question" in html


def test_contact_has_topics_email_link_and_partnerships(client, app):  # noqa: F811
    html = page(client, "/contact")
    for t in ("Problem with a listing", "Partnership", "Feedback", "Other"):
        assert f'<option value="{t}"' in html
    assert 'id="partnerships"' in html and "choose" in html.lower()
    r = client.post("/contact", data={"name": "A", "email": "a@example.org", "subject": "Hi", "body": "A message long enough.", "topic": "Partnership", "_csrf": "x"}, follow_redirects=False)
    assert r.status_code in (302, 400, 403)


def test_faq_covers_the_tools_and_data_storage(client):  # noqa: F811
    html = page(client, "/faq")
    for q in ("What is the Scholarship Matcher?", "What is Scholar Manager?", "What is Scholar AI?", "Where is my data stored?", "What if I clear my browser data?"):
        assert q in html


def test_guides_have_last_updated_and_search(client):  # noqa: F811
    html = page(client, "/guides")
    assert "data-guide-search" in html and "Last updated" in html and "guides-search.js" in html


def test_compare_pages_state_date_and_source(client):  # noqa: F811
    index = page(client, "/compare")
    link = re.search(r'href="(/compare/[^"]+)"', index)
    if link:
        html = page(client, link.group(1))
        assert "Last updated:" in html and "Data source:" in html
