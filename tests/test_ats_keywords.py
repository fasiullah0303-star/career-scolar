"""The ATS checker's keyword matching runs in the visitor's browser, so its cases are in ats_keywords.js and run with node."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
APP = HERE.parent / "app"


def test_keyword_cases():
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    run = subprocess.run([node, str(HERE / "ats_keywords.js")], capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, run.stdout + run.stderr


def test_high_scores_say_what_100_means():
    html = (APP / "templates/_ats_panel.html").read_text(encoding="utf-8")
    line = re.search(r"<p[^>]*data-ats-honest hidden>(.*?)</p>", html).group(1)
    assert line == ("100 means your CV matches the job&rsquo;s keywords, not that it is a strong CV. "
                    "Only list skills you can discuss in an interview.")
    assert "honest.hidden = !r || r.score < 90" in (APP / "static/js/cv-ats.js").read_text(encoding="utf-8")


def test_uploaded_cv_tools_keep_their_width_beside_the_job_tool():
    css = (APP / "static/css/cv-ats.css").read_text(encoding="utf-8")
    assert '[data-ats="upload"].show-jd .ats-side { grid-template-columns: minmax(0, 1fr); }' in css


def test_search_bar_shortcut_is_a_keyboard_badge():
    html = (APP / "templates/base.html").read_text(encoding="utf-8")
    assert re.search(r'<kbd class="gx-kbd" data-gx-kbd>Ctrl K</kbd>', html)
    assert "`" not in re.search(r'<a class="gx-cmdpill".*?</a>', html, re.S).group(0)


def test_clear_cv_button_stays_under_the_mouse_between_the_two_presses():
    js = (APP / "static/js/cv.js").read_text(encoding="utf-8")
    assert "x.style.width = on ? x.getBoundingClientRect().width" in js                      # it used to grow and move to the next line
    assert "Date.now() - askedAt < 400" in js                                                # a double click must not delete a CV


def test_a_finished_step_shows_its_tick_while_it_is_open():
    assert 'textContent = done ? "\\u2713"' in (APP / "static/js/cv-ui.js").read_text(encoding="utf-8")


def test_adverts_from_many_professions():
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    run = subprocess.run([node, str(HERE / "ats_professions.js")], capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, run.stdout + run.stderr


def test_no_name_is_declared_twice_in_the_checker():
    # The scoring part is tested by itself, where a second "root" further down the page's script would go unnoticed.
    js = (APP / "static/js/cv-ats.js").read_text(encoding="utf-8")
    names = re.findall(r"^  function (\w+)", js, re.M)
    for line in re.findall(r"^  var (.+)", js, re.M):
        names += re.findall(r"(?:^|, )(\w+)(?= = |,|;|$)", line)
    assert sorted(n for n in set(names) if names.count(n) > 1) == []


def test_optional_keywords_have_their_own_group():
    js = (APP / "static/js/cv-ats.js").read_text(encoding="utf-8")
    assert 'chips("Nice to have (optional)", r.nice, "")' in js
    assert '!(p.name === "Writing" && mine.stats.weak)' in js                                # not "well written" beside weak lines
