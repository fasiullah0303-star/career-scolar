"""Original cover illustrations, drawn in code.

Every card and guide gets a clean vector picture instead of a stock photo. The picture
is chosen from the topic (a graduation cap, a document, a globe...) and coloured from a
fixed brand palette using a hash of the slug, so each page keeps the same picture.
Nothing is copied from other websites and nothing is uploaded or stored.
"""
import hashlib
import json
import re
from pathlib import Path

PALETTES = [
    ("#0b1f3a", "#0f766e"), ("#102a4c", "#0d9488"), ("#17325c", "#2563eb"),
    ("#0b1f3a", "#b45309"), ("#115e59", "#17325c"), ("#1e3a5f", "#0e7490"),
]

W = '<g fill="#ffffff" stroke="none">'
MOTIFS = {
    "cap": '<path d="M320 105 L440 158 L320 211 L200 158 Z" fill="#fff"/>'
           '<path d="M250 190 v46 c0 26 140 26 140 0 v-46 L320 221 Z" fill="#fff" opacity=".85"/>'
           '<path d="M440 158 v58" stroke="#fff" stroke-width="7" stroke-linecap="round"/><circle cx="440" cy="222" r="9" fill="#fbbf24"/>',
    "doc": '<rect x="245" y="95" width="150" height="185" rx="14" fill="#fff"/>'
           '<rect x="268" y="128" width="104" height="10" rx="5" fill="#0f766e"/><rect x="268" y="156" width="104" height="8" rx="4" fill="#94a3b8"/>'
           '<rect x="268" y="178" width="104" height="8" rx="4" fill="#94a3b8"/><rect x="268" y="200" width="70" height="8" rx="4" fill="#94a3b8"/>'
           '<path d="M338 262 l62 -62 l20 20 l-62 62 l-26 6 z" fill="#fbbf24"/>',
    "chat": '<path d="M225 112 h190 a18 18 0 0 1 18 18 v84 a18 18 0 0 1 -18 18 h-108 l-46 36 v-36 h-36 a18 18 0 0 1 -18 -18 v-84 a18 18 0 0 1 18 -18 z" fill="#fff"/>'
            '<circle cx="272" cy="172" r="11" fill="#0f766e"/><circle cx="320" cy="172" r="11" fill="#0f766e"/><circle cx="368" cy="172" r="11" fill="#0f766e"/>',
    "calendar": '<rect x="235" y="108" width="170" height="160" rx="16" fill="#fff"/><path d="M235 124 a16 16 0 0 1 16 -16 h138 a16 16 0 0 1 16 16 v34 h-170 z" fill="#0f766e"/>'
                '<rect x="268" y="92" width="10" height="34" rx="5" fill="#fff"/><rect x="362" y="92" width="10" height="34" rx="5" fill="#fff"/>'
                + "".join(f'<rect x="{258 + c * 36}" y="{180 + r * 30}" width="22" height="18" rx="4" fill="{"#fbbf24" if (r, c) == (1, 2) else "#cbd5e1"}"/>' for r in range(3) for c in range(4)),
    "globe": '<circle cx="320" cy="180" r="84" fill="#fff"/><g fill="none" stroke="#0f766e" stroke-width="6" stroke-linecap="round">'
             '<ellipse cx="320" cy="180" rx="36" ry="84"/><path d="M236 180 h168 M250 138 h140 M250 222 h140"/></g>'
             '<path d="M404 118 q36 -26 56 -4" fill="none" stroke="#fbbf24" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 12"/><circle cx="462" cy="118" r="9" fill="#fbbf24"/>',
    "briefcase": '<rect x="230" y="135" width="180" height="125" rx="16" fill="#fff"/><path d="M285 135 v-18 a12 12 0 0 1 12 -12 h46 a12 12 0 0 1 12 12 v18" fill="none" stroke="#fff" stroke-width="10"/>'
                 '<rect x="230" y="188" width="180" height="10" fill="#0f766e" opacity=".85"/><rect x="304" y="178" width="32" height="30" rx="6" fill="#fbbf24"/>',
    "shield": '<path d="M320 98 L406 130 V192 C406 240 364 268 320 284 C276 268 234 240 234 192 V130 Z" fill="#fff"/>'
              '<path d="M278 190 l30 30 l56 -64" fill="none" stroke="#0f766e" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>',
}
_KEYS = [
    (r"scam|fake|real|safe|verif", "shield"),
    (r"cv|cover letter|statement|proposal|letter|document|checklist|call for|motivation", "doc"),
    (r"interview|supervisor|email|referee|reference", "chat"),
    (r"deadline|managing|rejection|mistake|calendar", "calendar"),
    (r"abroad|country|budget|ielts|toefl|language|visa", "globe"),
    (r"job|lecturer|postdoc|internship|profile|career|faculty", "briefcase"),
]


def motif_for(text, default="cap"):
    t = (text or "").lower()
    for pattern, name in _KEYS:
        if re.search(pattern, t):
            return name
    return default


def cover_svg(seed, motif):
    motif = motif if motif in MOTIFS else "cap"
    h = int(hashlib.md5(seed.encode("utf-8")).hexdigest(), 16)
    a, b = PALETTES[h % len(PALETTES)]
    cx, cy = 60 + (h >> 8) % 120, 40 + (h >> 16) % 80
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>'
        '<rect width="640" height="360" fill="url(#g)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="120" fill="#fff" opacity=".07"/><circle cx="{600 - cx // 2}" cy="{330 - cy // 2}" r="150" fill="#fff" opacity=".06"/>'
        '<g fill="none" stroke="#fff" opacity=".12" stroke-width="2"><path d="M0 300 C160 250 320 330 640 250"/><path d="M0 330 C200 290 360 360 640 300"/></g>'
        f'<g>{MOTIFS[motif]}</g></svg>'
    )


# ---------------------------------------------------------------- real photographs
# Photos live in app/static/photos and are described in app/photo_credits.json
# (file name, tags, author, licence, source page). Pages without a matching photo keep
# the drawn picture above, so the site works with any number of photos, including none.
BASE = Path(__file__).resolve().parent
_TAGS = {
    "cap": ["campus", "library", "graduation"], "doc": ["library", "study"], "chat": ["office", "study"],
    "calendar": ["study", "library"], "globe": ["campus", "library"], "briefcase": ["lab", "office"],
    "shield": ["library", "office"],
}
_cache = {}


def photo_credits():
    if "c" not in _cache:
        f = BASE / "photo_credits.json"
        items = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
        _cache["c"] = [i for i in items if (BASE / "static" / "photos" / i["file"]).exists()]
    return _cache["c"]


def photo_for(seed, motif):
    """Pick a real photo for a page: stable for a seed, matched to the topic. None if there is none."""
    credits = photo_credits()
    if not credits:
        return None
    h = int(hashlib.md5(("p" + seed).encode("utf-8")).hexdigest(), 16)
    tags = _TAGS.get(motif, _TAGS["cap"])
    for k in range(len(tags)):
        tag = tags[(h + k) % len(tags)]
        pool = [c for c in credits if tag in c["tags"]]
        if pool:
            return pool[(h >> 8) % len(pool)]["file"]
    return credits[h % len(credits)]["file"]
