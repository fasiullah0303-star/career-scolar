"""Writes app/static/css/black.css, the jet black colour mode. Run it again after changing colours in any stylesheet:

    python3 tools/build_black_css.py

It copies only the colour declarations (backgrounds, borders, shadows, variables) of the other stylesheets, takes the navy
out of them and scopes them to <html data-black>. Nothing about size or layout is ever copied.
"""
import re
from pathlib import Path

CSS = Path(__file__).resolve().parent.parent / "app" / "static" / "css"
# Load order matters: it is the order the pages link these files in. CV paper designs and the error page keep their colours.
FILES = ["site.css", "futuristic.css", "manager.css", "manager-add.css", "discover.css", "cv-ats.css", "calc.css",
         "cost-calc.css", "scholar-ai.css", "scholar-buddy.css"]
COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^()]*\)")
# The background and border shorthands reset their longhands, so those are copied too or gradient text and arrows break.
WANTED = re.compile(r"^(--[\w-]+|(-webkit-)?background(-(color|image|clip|size|position|repeat|origin|attachment))?"
                    r"|border(-(top|right|bottom|left))?(-(color|width|style))?|box-shadow)$")


def read(text):
    """(r, g, b, a) of a colour, or None."""
    if text.startswith("#"):
        h = text[1:]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        if len(h) not in (6, 8):
            return None
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        return r, g, b, int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
    try:
        parts = [float(p) for p in text[text.index("(") + 1:-1].split(",")]
    except ValueError:
        return None
    return int(parts[0]), int(parts[1]), int(parts[2]), parts[3] if len(parts) > 3 else 1.0


def is_blue(r, g, b):
    return b - max(r, g) > 8  # navy and blue only: greens, teals, purples and golds are left alone


def recolour(name, value):
    """Only the blue *background* goes black. Buttons, badges, icon tiles, banners and coloured cards keep their colours."""
    found = [c for c in map(read, COLOUR.findall(value)) if c]
    if any(is_blue(r, g, b) and a >= 0.45 and max(r, g, b) > 125 for r, g, b, a in found):
        return value  # it paints with bright blue: a button or a banner, not the page behind them
    line = name.startswith(("border", "--line")) or name.endswith("-line")
    wash = "gradient" in value

    def swap(match):
        colour = read(match.group(0))
        if not colour or not is_blue(*colour[:3]):
            return match.group(0)
        r, g, b, a = colour
        if a < 0.45:  # a flat see-through blue is a badge or a selected state: keep it
            if line:
                return "rgba(255, 255, 255, %.3f)" % (a * 0.6)
            return "rgba(255, 255, 255, %.3f)" % (a * 0.3) if wash else match.group(0)
        if max(r, g, b) > 125:
            return match.group(0)
        v = round((r + g + b) / 3 * 0.42)
        return "rgba(%d, %d, %d, %g)" % (v, v, v, a)

    return COLOUR.sub(swap, value)


def blocks(css):
    """Top level (prelude, body) pairs."""
    depth, start, prelude = 0, 0, ""
    for i, ch in enumerate(css):
        if ch == "{":
            if depth == 0:
                prelude, start = css[start:i].strip(), i + 1
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                yield prelude.split(";")[-1].strip(), css[start:i]
                start = i + 1


def split_top(text, sep):
    out, depth, last = [], 0, 0
    for i, ch in enumerate(text):
        depth += (ch == "(") - (ch == ")")
        if ch == sep and depth == 0:
            out.append(text[last:i])
            last = i + 1
    out.append(text[last:])
    return [p.strip() for p in out if p.strip()]


def scope(selector):
    # :where() adds no weight, so these rules keep the same order of precedence as the ones they copy
    for root in ("html", ":root"):
        if re.match(re.escape(root) + r"(?![\w-])", selector):
            return root + ":where([data-black])" + selector[len(root):]
    return ":where(html[data-black]) " + selector


def convert(css):
    out = []
    for prelude, body in blocks(css):
        if prelude.startswith(("@media", "@supports")):
            inner = convert(body)
            if inner:
                out.append("%s {\n%s\n}" % (prelude, inner))
            continue
        if prelude.startswith("@") or 'data-theme="light"' in prelude.replace(':not([data-theme="light"])', ""):
            continue
        decls = []
        for decl in split_top(body, ";"):
            name, _, value = decl.partition(":")
            if WANTED.match(name.strip()) and value:
                decls.append("%s: %s" % (name.strip(), recolour(name.strip(), " ".join(value.split()))))
        if decls:
            out.append("%s { %s; }" % (", ".join(scope(s) for s in split_top(prelude, ",")), "; ".join(decls)))
    return "\n".join(out)


def build():
    parts = ["/* Jet black colour mode. Made by tools/build_black_css.py: do not edit by hand. Colours only. */"]
    for name in FILES:
        css = re.sub(r"/\*.*?\*/", "", (CSS / name).read_text(encoding="utf-8"), flags=re.S)
        parts.append("/* from %s */\n%s" % (name, convert(css)))
    parts.append("""/* the pure black base */
html[data-theme="dark"][data-black] { --bg: #000000; --surface: #0E0E0F; --surface-2: #161617; --sidebar: #000000; }
html[data-black] body, html[data-black] .sidebar, html[data-black] .sm-main, html[data-black] .sm-side { background: #000000; }
html[data-black] body::before { background: none; }
html[data-black] .topbar { background: rgba(0, 0, 0, .85); }
/* the big blue panels go black inside too, like the CV builder banner */
html[data-black] body .dc-banner, html[data-black] body .sm-hero, html[data-black] body .sm-od-hero { background: linear-gradient(135deg, #18181B, #0A0A0B 70%); }
html[data-black] body .dc .dc-profile-card { background: #121214; }
/* page headers, the glow behind the compare, saved and alerts pages, the matcher box on the home page */
html[data-theme="dark"][data-black] { --fx-grad-hero: linear-gradient(120deg, #0A0A0B 0%, #111112 55%, #1C1C1E 100%); }
html[data-black] body .page-head, html[data-black] body .list-head { border-bottom-color: rgba(255, 255, 255, .1); }
html[data-black] body .dc { --grad-hero: linear-gradient(110deg, #0A0A0B, #18181B, #2A2A2E); --grad-profile: linear-gradient(135deg, #121214, #1C1C1F, #2A2A2E); }
html[data-black] body .dc::before { background-image: radial-gradient(700px 360px at 95% 0%, rgba(255, 255, 255, .06), transparent 70%); background-size: auto; }
html[data-black] body:has(.dc[data-dc-page="compare"]) { background-color: #000000; }
html[data-black] body .dc[data-dc-page="compare"] .dc-pring { background: conic-gradient(#00C8FF calc(var(--p, 0) * 1%), #2A2A2E 0); }
html[data-black] body .dc-table tr.dc-differs td { background: rgba(255, 255, 255, .07); }
html[data-black] body .mx-home { background: linear-gradient(135deg, #18181B, #0A0A0B 70%); border-color: rgba(255, 255, 255, .12); }
/* large blue-tinted boxes: notes, chat answers, the next step card. Badges and buttons keep their colour. */
html[data-black] body .sm-note:not(.amber, .red, .green), html[data-black] body .sm-msg.bot, html[data-black] body .sm-flash, html[data-black] body .ai-context,
html[data-black] body .ai-msg.user, html[data-black] body .tip-box, html[data-black] body .editor-note { background: #161617; }
html[data-black] body .sm-next { background: linear-gradient(135deg, #1C1C1F, #0E0E0F 70%); }
html[data-black] body .dc-globe { background: radial-gradient(circle at 35% 30%, #2A2A2E, #111113 60%, #0A0A0B); box-shadow: none; }
html[data-black] body .dc, html[data-black] body .dc[data-dc-page] { --shadow-blue: 0 14px 34px -18px rgba(0, 0, 0, .8); --shadow-purple: 0 0 0 transparent; }""")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    (CSS / "black.css").write_text(build(), encoding="utf-8")
