"""CV builder themes: the list shown in the "Select Theme" gallery.

The layout of each theme lives in static/js/cv.js (keyed by `id`) and its look in static/css/cv-themes.css
(every rule is scoped under `.cvt-<id>`). Keep the three in step when adding a theme.
"""

DEFAULT_THEME = "academic"   # the site is about scholarships and academic jobs

THEMES = [
    {"id": "corporate", "name": "Corporate Pro",
     "blurb": "Navy and white, structured sections. For business, finance and management."},
    {"id": "minimal", "name": "Minimal Elite",
     "blurb": "Black and white, generous whitespace, one elegant column."},
    {"id": "creative", "name": "Creative Studio",
     "blurb": "Bold violet and coral accents, numbered sections and skill chips."},
    {"id": "executive", "name": "Executive Gold",
     "blurb": "Dark navy header with gold details and serif headings."},
    {"id": "tech", "name": "Tech Modern",
     "blurb": "Developer style: monospace accents and grouped technical skills."},
    {"id": "blue", "name": "Blue Horizon",
     "blurb": "Modern blue and white with a clean timeline."},
    {"id": "classic", "name": "Elegant Classic",
     "blurb": "Beige and brown, editorial serif type and ornamental dividers."},
    {"id": "sidebar", "name": "Modern Sidebar",
     "blurb": "Two columns with a coloured sidebar for contact, skills and languages."},
    {"id": "ats", "name": "ATS Professional",
     "blurb": "Plain single column, standard headings, no graphics. Best for applicant tracking systems."},
    {"id": "european", "name": "European Pro",
     "blurb": "International layout with structured personal details and an optional photo."},
    {"id": "academic", "name": "Academic Classic",
     "blurb": "The original Scholar Career template, kept as it was."},
]

THEME_IDS = [t["id"] for t in THEMES]
