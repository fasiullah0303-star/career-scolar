# Site-wide futuristic design (page-by-page plan and how it works)

One stylesheet, `app/static/css/futuristic.css`, is loaded after `site.css` on every page (public, matcher, admin shell). It only
re-maps the existing colour tokens and adds finish (glass cards, gradients, glow). It changes no layout, content or behaviour, so every
page keeps working, and it can be switched off by removing one `<link>` in `base.html`.

Palette: `#050B1A #0A1530 #0D1930` (dark surfaces), `#1265FF` blue, `#00D9FF` cyan, `#8B5CF6` violet, `#FFC247` gold, `#F4F7FF` / `#A8B7D4` text.
Light mode uses `#F4F7FF` / `#EAF0FF` / white with the same blue and cyan accents.

## Navigation for every visitor (guest, registered, new, returning)

- Top bar on every page: search pill that opens the **command palette** (Ctrl/Cmd+K), the **status island**, and the Saved button.
- Palette (`templates/_palette.html`, `static/js/palette.js`): the six matcher destinations, site pages, "Ask Scholar AI", a dark/light switch,
  real published scholarships and "UK scholarships"-style shortcuts (server side, `app/matcher/palette.py`), and "Search the whole site".
- Island: numbers come from `POST /scholarship-matcher/api/discover/status` (profile and saved ids read from this device), cached for five
  minutes per tab. Without a profile it says so; nothing is invented.
- Mobile: icon button opens the palette, the island sits under the top bar, Discover keeps its bottom bar (now real buttons).
- Nothing here depends on an account; the main left sidebar is unchanged.

## Page by page

| Page | What changes | What stays |
|---|---|---|
| Home | ambient glow, gradient buttons and tabs, glass category/opportunity cards, matcher callout | hero art, copy, listings, filters |
| Scholarships, Jobs, Internships | glass cards with cyan hover glow, gradient page header (dark) / soft blue header (light), glass filter panels | all filters, saving, pagination |
| Guides, guide article | glass guide rows and TOC, gradient header | article text and structure |
| Deadlines | glass rows, month chips | dates, calendar links |
| Countries, country pages | glass country cards | counts and links |
| CV Builder | glass form sections and preview frame, gradient buttons | all themes, PDF export, local storage |
| About, FAQ, policies, Contact | gradient header, glass content panels | text, forms, CSRF |
| Saved, Compare | glass panels | local saved list, comparison tables |
| Matcher / Discover | same tokens as before; side rail already removed | all pages and routes |
| Admin | inherits the darker tokens only | unchanged layout |
