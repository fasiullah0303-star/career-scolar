"""Share images (1200 x 630 PNG) for WhatsApp, Facebook, X and LinkedIn link previews.

Each listing and guide gets its own image with its title, organisation and deadline, drawn
with Pillow in the brand colours. Images are cached on disk and redrawn when the page changes.
"""
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = Path(__file__).resolve().parent / "fonts"
W, H = 1200, 630
NAVY, NAVY_DEEP, EMERALD, WHITE, MUTED = (11, 18, 32), (7, 12, 22), (59, 130, 246), (255, 255, 255), (175, 192, 216)  # EMERALD now holds the brand blue
AMBER = (245, 166, 91)


def _font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


def _wrap(draw, text, font, width, max_lines):
    words, lines, line = (text or "").split(), [], ""
    for w in words:
        trial = (line + " " + w).strip()
        if draw.textlength(trial, font=font) <= width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = w
        if len(lines) == max_lines:
            break
    if line and len(lines) < max_lines:
        lines.append(line)
    if len(lines) == max_lines and " ".join(lines) != " ".join(words):
        last = lines[-1]
        while last and draw.textlength(last + "…", font=font) > width:
            last = last[:-1]
        lines[-1] = last.rstrip() + "…"
    return lines


def _logo(draw, x, y):
    # mortarboard + swoosh, matching the site logo
    draw.polygon([(x + 24, y + 3), (x + 46, y + 13.5), (x + 24, y + 24), (x + 2, y + 13.5)], fill=WHITE)
    draw.polygon([(x + 10.5, y + 18.6), (x + 24, y + 25), (x + 37.5, y + 18.6), (x + 37.5, y + 26), (x + 24, y + 31), (x + 10.5, y + 26)], fill=(215, 225, 238))
    draw.line([(x + 45, y + 14), (x + 45, y + 24)], fill=EMERALD, width=3)
    draw.arc([x + 2, y + 14, x + 46, y + 42], start=20, end=160, fill=EMERALD, width=4)
    f = _font("Inter-Bold.otf", 30)
    draw.text((x + 60, y - 2), "Scholar", font=f, fill=WHITE)
    draw.text((x + 60 + draw.textlength("Scholar ", font=f), y - 2), "Career", font=f, fill=EMERALD)


def render(kind_label, title, line1, line2, accent_line="", urgent=False):
    img = Image.new("RGB", (W, H), NAVY_DEEP)
    d = ImageDraw.Draw(img)
    # background: soft gradient and the blue arc
    for i in range(H):
        t = i / H
        d.line([(0, i), (W, i)], fill=(int(7 + 6 * t), int(12 + 10 * t), int(22 + 18 * t)))
    d.arc([900, -260, 1640, 700], start=95, end=200, fill=EMERALD, width=46)
    d.arc([840, -200, 1580, 760], start=100, end=195, fill=(147, 197, 253), width=3)
    _logo(d, 64, 56)
    # type pill
    pf = _font("Inter-Bold.otf", 26)
    pw = d.textlength(kind_label, font=pf) + 40
    d.rounded_rectangle([64, 150, 64 + pw, 196], radius=23, fill=EMERALD)
    d.text((84, 157), kind_label, font=pf, fill=(255, 255, 255))
    # title
    tf = _font("Inter-Bold.otf", 60)
    lines = _wrap(d, title, tf, 900, 3)
    y = 222
    for ln in lines:
        d.text((64, y), ln, font=tf, fill=WHITE)
        y += 72
    mf = _font("Inter-Medium.otf", 30)
    y += 14
    if line1:
        d.text((64, y), _wrap(d, line1, mf, 1000, 1)[0], font=mf, fill=MUTED)
        y += 44
    if line2:
        d.text((64, y), _wrap(d, line2, mf, 1000, 1)[0], font=mf, fill=AMBER if urgent else (220, 230, 242))
    # footer strip
    d.rectangle([0, H - 64, W, H], fill=NAVY)
    ff = _font("Inter-Medium.otf", 24)
    d.text((64, H - 47), accent_line or "Every listing links to its official source", font=ff, fill=MUTED)
    return img


def cached_png(cache_dir, key, draw_fn):
    """Return PNG bytes for `key`, drawing and caching them on first use."""
    cache = Path(cache_dir)
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / (hashlib.sha256(key.encode("utf-8")).hexdigest()[:32] + ".png")
    if path.exists():
        return path.read_bytes()
    img = draw_fn()
    tmp = path.with_suffix(".tmp")
    img.save(tmp, "PNG", optimize=True)
    tmp.replace(path)
    return path.read_bytes()
