"""Jet black mode: it must cover every page, touch only colours, and leave no navy panel behind."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_black_css as black  # noqa: E402


def rules(css, inside=""):
    for prelude, body in black.blocks(re.sub(r"/\*.*?\*/", "", css, flags=re.S)):
        if prelude.startswith("@"):
            yield from rules(body, prelude)
        else:
            yield prelude, [d.partition(":")[::2] for d in black.split_top(body, ";")]


def test_black_css_is_up_to_date():
    assert (black.CSS / "black.css").read_text(encoding="utf-8") == black.build(), "run: python3 tools/build_black_css.py"


def test_black_css_only_applies_in_black_mode():
    for prelude, _ in rules(black.build()):
        for selector in black.split_top(prelude, ","):
            assert "data-black" in selector, selector


def test_no_navy_panel_is_left_in_black_mode():
    """The last rule for each selector is the one that shows. It may hold a bright blue (a button) but not a navy gradient."""
    last = {}
    for prelude, decls in rules(black.build()):
        for selector in black.split_top(prelude, ","):
            key = re.sub(r":where\((html)?\[data-black\]\)|html\[data-black\] body|\[data-black\]|\[data-theme=\"dark\"\]|:not\(\[data-theme=\"light\"\]\)|^html\b|^:root", "", selector).strip()
            for name, value in decls:
                if name in ("background", "background-image", "background-color") or name.startswith("--") and "gradient" in value:
                    last[(key, "background" if name.startswith("background") else name)] = value
    left = []
    for (selector, name), value in last.items():
        colours = [c for c in map(black.read, black.COLOUR.findall(value)) if c]
        if any(black.is_blue(*c[:3]) and max(c[:3]) <= 125 and c[3] >= .3 for c in colours):
            left.append(f"{selector} {name}: {value[:90]}")
    assert not left, "\n".join(left)


def test_every_page_can_go_black():
    templates = ROOT / "app" / "templates"
    for name in ("base.html", "manager/_base.html", "admin/base.html", "admin/login.html"):
        html = (templates / name).read_text(encoding="utf-8")
        assert "css/black.css" in html, name
        assert html.index("css/site.css" if "manager" not in name else "css/manager.css") < html.index("css/black.css"), name
    assert "html[data-black]" in (black.CSS / "errors.css").read_text(encoding="utf-8")          # error pages have their own stylesheet
