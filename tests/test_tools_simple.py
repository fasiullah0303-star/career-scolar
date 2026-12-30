"""The cost calculator page, the simpler Scholar Manager menu and the compare search are in place and indexable where they should be."""
import json
import re

import pytest

from app import create_app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    assert "added" in app.test_cli_runner().invoke(args=["seed"]).output
    return app.test_client()


def test_cost_calculator_page_is_a_real_indexable_page(client):
    r = client.get("/cost-calculator")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "noindex" not in html.lower().split("</head>")[0]
    assert '<link rel="canonical" href="https://example.org/cost-calculator">' in html
    assert len(re.findall(r"<h1[ >]", html)) == 1
    title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
    assert "cost calculator" in title.lower() and len(title) <= 100
    assert 'name="description"' in html
    types = {n.get("@type") for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
             for n in json.loads(blk).get("@graph", [])}
    assert {"WebPage", "BreadcrumbList", "WebApplication"} <= types
    for link in ("/guides/budgeting-for-study-abroad", "/guides/scholarship-types-fully-funded-partial-and-more", "/scholarships"):
        assert f'href="{link}"' in html
    assert "js/cost-calc.js" in html


def test_cost_calculator_is_in_the_sitemap_the_footer_and_llms_txt(client):
    assert "<loc>https://example.org/cost-calculator</loc>" in client.get("/sitemap.xml").get_data(as_text=True)
    assert 'href="/cost-calculator"' in client.get("/about").get_data(as_text=True)
    assert "/cost-calculator" in client.get("/llms.txt").get_data(as_text=True)


def test_cost_calculator_script_does_not_write_html_from_input():
    src = open("app/static/js/cost-calc.js", encoding="utf-8").read()
    assert "innerHTML" not in src and "document.write" not in src and "eval(" not in src


def test_manager_menu_has_three_plain_screens_and_a_home_button(client):
    html = client.get("/scholar-manager/checklist").get_data(as_text=True)
    nav = html.split('class="sm-nav"')[1].split("</nav>")[0]
    main = re.findall(r'<a href="[^"]+"[^>]*>(?:<svg.*?</svg>)?\s*([^<]+)</a>', nav, re.S)
    assert [m.strip() for m in main] == ["Overview", "Track", "Extra info", "My documents", "My profile", "Backup"]
    assert "<details" not in nav                                                    # nothing is folded away
    assert 'class="btn btn-primary btn-sm sm-home" href="/"' in html


def test_manager_pages_are_still_private(client):
    r = client.get("/scholar-manager/checklist")
    assert "noindex" in r.headers.get("X-Robots-Tag", "")


def test_compare_page_has_a_name_search_and_links_to_the_calculator(client):
    html = client.get("/scholarship-matcher/discover/compare").get_data(as_text=True)
    assert "data-dc-find" in html and 'name="q"' in html
    assert 'href="/cost-calculator"' in html


def test_manager_copies_the_matcher_profile_in_the_browser_code():
    src = open("app/static/js/manager/core.js", encoding="utf-8").read()
    assert '"cs_profile"' in src and '"cs_profile_sm"' in src and "profile/import" in src


def test_my_list_cards_use_plain_words_and_big_actions():
    src = open("app/static/js/manager/opportunities.js", encoding="utf-8").read()
    for word in ("Start Application", "Add Your Tasks", "Tasks Completed", "Eligibility Requirements", "Edit", "Delete"):
        assert word in src
    css = open("app/static/css/manager.css", encoding="utf-8").read()
    assert ".sm-opp2" in css and ".sm-task { display: flex" in css


def test_my_list_page_has_a_simple_search_add_and_folded_filters(client):
    html = client.get("/scholar-manager/opportunities").get_data(as_text=True)
    assert "Search my list" in html and "data-add" in html and "<details class=\"sm-filters\">" in html
    assert 'data-f="status"' in html and 'data-f="sort"' in html           # still there for the script, just folded away


def test_profile_page_no_longer_asks_the_student_to_import_it_by_hand():
    src = open("app/static/js/manager/eligibility.js", encoding="utf-8").read()
    assert "data-import" not in src and "offerProfile" in src                # the shared form brings it across by itself


def test_manager_opens_on_the_overview_with_counts_and_add_buttons(client):
    html = client.get("/scholar-manager").get_data(as_text=True)
    assert "data-counts" in html and "Add from Scholar Career" in html and "js/manager/home.js" in html
    assert "js/manager/overview.js" in client.get("/scholar-manager/overview").get_data(as_text=True)
    assert 'data-sm-pick="steps"' in client.get("/scholar-manager/track").get_data(as_text=True)
    assert 'data-sm-pick="info"' in client.get("/scholar-manager/info").get_data(as_text=True)


def test_to_do_screen_shows_next_dates_and_the_documents_button(client):
    html = client.get("/scholar-manager/checklist").get_data(as_text=True)
    assert "data-dates-list" in html and 'href="/scholar-manager/reminders"' in html and 'href="/scholar-manager/documents"' in html


def test_every_generated_step_has_a_button_to_the_place_it_is_done():
    js = open("app/static/js/manager/core.js", encoding="utf-8").read()
    for label in ("Check eligibility", "Check this rule", "Add document", "Open application form", "Submit on official site", "Check everything"):
        assert label in js
    assert "#requirements:" in js and "#documents:" in js
    assert 'rel="noopener noreferrer"' in js.split("function stepButton")[1].split("SM.step = ")[0]


def test_item_page_keeps_every_control():
    js = open("app/static/js/manager/opportunity.js", encoding="utf-8").read()
    for hook in ("data-status", "data-edit", "data-del", "data-selfconf", "data-have", "data-applied", "data-rdupload", "data-radd", "data-extract", "data-rdadd", "data-remadd"):
        assert hook in js
    assert "style=" not in js


def test_a_ticked_document_counts_without_a_file():
    from app.manager.documents import required_status
    assert required_status({"document_id": None, "review_state": "ok"}, None, False) == "have"
    assert required_status({"document_id": None, "review_state": "pending"}, None, False) == "missing"


def test_manager_sidebar_links_back_to_the_website(client):
    html = client.get("/scholar-manager").get_data(as_text=True)
    site = html.split('class="sm-site"')[1].split("</nav>")[0]
    for href in ('href="/"', 'href="/scholarships"', 'href="/jobs"', 'href="/internships"', 'href="/guides"', 'href="/faq"', 'href="/about"'):
        assert href in site


def test_cost_calculator_has_the_before_you_leave_and_home_currency_boxes(client):
    html = client.get("/cost-calculator").get_data(as_text=True)
    for key in ("home", "rate", "ftrips", "outflight", "cout", "deposit", "rent", "advance", "have"):
        assert f'data-k="{key}"' in html
    assert "data-cc-undo" in html and "scholar-buddy.js" not in html          # the floating helper covered the boxes


def test_a_stated_closing_time_is_not_shown_as_anywhere_on_earth(client):
    """The corrections file gives the Flood Risk listing its official 23:59 Dutch time (22:59 UTC in January)."""
    from app.bootstrap import apply_listing_corrections
    from app.db import query
    with client.application.app_context():
        apply_listing_corrections()
        r = query("SELECT deadline_time, deadline_utc FROM opportunities WHERE slug = ?",
                  ("erasmus-mundus-joint-master-flood-risk-management-frm-scholarship-2027-intake",), one=True)
    assert r["deadline_time"] == "23:59" and r["deadline_utc"].startswith("2027-01-03T22:59")


def test_compare_search_understands_subjects_and_quick_starts(client):
    from app.matcher import palette
    with client.application.test_request_context("/"):
        cs = [s["title"] for s in palette.search("computer science")["scholarships"]]
        assert cs and not any("Genome" in t for t in cs)
        assert palette.search("closing soon") is not None and palette.search("master's")["scholarships"]


def test_compare_shared_link_passes_only_numbers_to_the_page(client):
    html = client.get("/scholarship-matcher/discover/compare?ids=3,abc,3,5,<x>,7,9").get_data(as_text=True)
    assert 'data-shared="3,5,7"' in html


def test_compare_page_can_import_from_the_other_tools(client):
    html = client.get("/scholarship-matcher/discover/compare").get_data(as_text=True)
    for source in ("saved", "manager", "all", "matcher"):
        assert f'data-source="{source}"' in html
    from app.matcher import palette
    with client.application.test_request_context("/"):
        assert len(palette.search("all open")["scholarships"]) > palette.LIMIT


def test_every_cv_theme_count_on_the_site_matches_the_theme_list(client):
    from app.cv_themes import THEMES
    count = len(THEMES)                                           # one number everywhere: every theme in the gallery
    page = client.get("/cv-builder").get_data(as_text=True)
    assert f"<title>Free CV builder with {count} professional themes" in page
    assert f"Choose from {count} professional themes" in page
    assert f"{count} themes, save as PDF" in client.get("/").get_data(as_text=True)


def test_cv_builder_has_the_ats_check_and_keeps_files_on_the_device(client):
    html = client.get("/cv-builder").get_data(as_text=True)
    for hook in ("data-ats-num", "data-ats-jd", "data-ats-file", "data-ats-paste", "data-ats-chip"):
        assert hook in html
    assert html.index("js/cv-ats.js") < html.index("js/cv.js"), "cv-ats.js must be listening before cv.js draws"
    for name in ("cv-ats.js", "vendor-pdf.min.js", "vendor-pdf.worker.min.js"):
        r = client.get(f"/static/js/{name}")
        assert r.status_code == 200 and "javascript" in r.content_type
    js = client.get("/static/js/cv-ats.js").get_data(as_text=True)
    for sends in ("fetch(", "XMLHttpRequest", "sendBeacon", "innerHTML"):
        assert sends not in js


def test_website_and_uploaded_cv_checks_share_nothing(client):
    html = client.get("/cv-builder").get_data(as_text=True)
    start, middle = html.index('data-ats="builder"'), html.index('data-ats="upload"')
    end = html.index('id="panel-templates"')
    builder, upload = html[start:middle], html[middle:end]
    for panel in (builder, upload):                       # each has its own score, job description and way to remove it
        for hook in ("data-ats-num", "data-ats-jd", "data-ats-jdclear", "data-ats-splittext", "data-ats-parts", "data-ats-kw"):
            assert len(re.findall(rf"{hook}[ >]", panel)) == 1, hook
    for hook in ("data-ats-file", "data-ats-paste", "data-ats-check", "data-pdfjs"):
        assert hook in upload and hook not in builder, hook
    assert "Website CV" in builder and "Uploaded CV" in upload
    ids = re.findall(r'\sid="([^"]+)"', html)
    assert len(ids) == len(set(ids)), "an id is used twice"

    js = client.get("/static/js/cv-ats.js").get_data(as_text=True)
    assert js.count('"cs_cv_jd"') == 1 and js.count('"cs_upload_jd"') == 1, "one storage key per check"
    own = js[js.index("1. the website CV"):js.index("2. an uploaded CV")]
    other = js[js.index("2. an uploaded CV"):]
    assert "cs_cv_jd" in own and "fromText" not in own and "uploadBox" not in own
    assert "cs_upload_jd" in other and not re.search(r"typed\.|formDoc|formEmpty|builder\.\w", other)
    assert "cs_upload_jd" in client.get("/cookies").get_data(as_text=True)
