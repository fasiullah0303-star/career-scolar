"""JSON-LD building blocks (schema.org) shared by the public views.

Rules every function here follows:

* Only real data from the site is written. A value that is missing is left out, never filled in.
* A date is written only when it is a real YYYY-MM-DD day, and never in the future.
* Scholarships are not jobs. schema.org has no scholarship type, so a scholarship page is a WebPage with a
  BreadcrumbList (and FAQPage when it has questions). Only genuine, open, verified employment vacancies get a
  JobPosting, and that decision stays in public._job_posting.
* Each page writes one node per type, so the same thing is never described twice.
"""


from .seo import day
from .utils import iso_utc

DESCRIPTION = ("Independent information site that lists scholarships, university jobs and research internships "
               "from official sources, with deadlines and links to apply on the official website.")


def _https(url):
    return isinstance(url, str) and url.startswith("https://") and " " not in url


def real_day(value):
    """A stored date or timestamp as YYYY-MM-DD, or None when it is empty, invalid or in the future."""
    return day(value, iso_utc()[:10]) if value else None


def organization(site, settings=None, logo_url=None, full=False):
    """The publisher. `full` (home page) adds an id, a logo, the founder and real social profile links."""
    settings = settings or {}
    org = {"@type": "Organization", "name": (settings.get("site_name") or "Scholar Career").strip(), "url": site + "/"}
    if not full:
        return org
    org["@id"] = site + "/#organization"
    org["description"] = DESCRIPTION
    if logo_url:
        org["logo"] = {"@type": "ImageObject", "url": logo_url, "width": 512, "height": 512} if logo_url.endswith(".png") \
            else {"@type": "ImageObject", "url": logo_url}
    # The site's own contact page (and the contact email only when the owner has entered one in Settings): nothing else is known.
    contact = {"@type": "ContactPoint", "contactType": "customer support", "url": site + "/contact"}
    email = (settings.get("contact_email") or "").strip()
    if email and "@" in email and " " not in email:
        contact["email"] = email
    org["contactPoint"] = contact
    owner = (settings.get("owner_name") or "").strip()
    if owner:
        org["founder"] = {"@type": "Person", "name": owner}
    same_as = [settings.get(k, "").strip() for k in ("whatsapp_url", "telegram_url", "facebook_url")]
    same_as = [u for u in same_as if _https(u)]
    if same_as:
        org["sameAs"] = same_as
    return org


def website(site, settings=None):
    name = ((settings or {}).get("site_name") or "Scholar Career").strip()
    return {"@type": "WebSite", "@id": site + "/#website", "name": name, "url": site + "/", "inLanguage": "en",
            "description": DESCRIPTION, "publisher": {"@id": site + "/#organization"},
            "potentialAction": {"@type": "SearchAction", "target": site + "/scholarships?q={search_term_string}",
                                "query-input": "required name=search_term_string"}}


def breadcrumb(site, crumbs, page_path):
    """BreadcrumbList for [(name, path), ...], with an id the WebPage node can point to."""
    return {"@type": "BreadcrumbList", "@id": site + page_path + "#breadcrumb",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": site + p}
                                for i, (n, p) in enumerate(crumbs)]}


def webpage(site, path, name, description=None, settings=None, page_type="WebPage", modified=None, published=None,
            reviewed=None, with_breadcrumb=True):
    """The page itself. `reviewed` is the date its facts were last compared with the official source (schema.org
    lastReviewed); `modified` is the last edit. Pass raw stored values: invalid or future dates are dropped."""
    node = {"@type": page_type, "@id": site + path + "#webpage", "url": site + path, "name": name, "inLanguage": "en",
            "isPartOf": {"@type": "WebSite", "name": ((settings or {}).get("site_name") or "Scholar Career").strip(),
                         "url": site + "/"}}
    if description:
        node["description"] = " ".join(description.split())
    for key, value in (("datePublished", published), ("dateModified", modified), ("lastReviewed", reviewed)):
        d = real_day(value)
        if d:
            node[key] = d
    if with_breadcrumb:
        node["breadcrumb"] = {"@id": site + path + "#breadcrumb"}
    return node


def listing_properties(opp):
    """Extra, real properties of a listing's WebPage node (all valid schema.org CreativeWork properties): the
    organisation the page is about, the country it covers, the education levels it is for (scholarships), the
    application deadline as `expires`, and the official page it is based on. Anything the listing does not hold is
    left out."""
    out = {}
    if (opp.get("organization") or "").strip():
        out["about"] = {"@type": "Organization", "name": opp["organization"].strip()}
    if opp.get("country_name"):
        out["spatialCoverage"] = {"@type": "Country", "name": opp["country_name"]}
    if opp.get("kind") == "scholarship" and opp.get("levels"):
        out["audience"] = {"@type": "Audience", "audienceType": ", ".join(opp["levels"])}
    deadline = real_day_any(opp.get("deadline_date"))
    if deadline:
        out["expires"] = deadline
    if _https(opp.get("official_source_url")):
        out["isBasedOn"] = opp["official_source_url"]
    return out


def real_day_any(value):
    """A stored YYYY-MM-DD day (past or future: a deadline is in the future while a listing is open), or None."""
    return day(value, "9999-12-31") if value else None


def item_list(site, name, items, limit=30):
    """ItemList of listings or pages: [{"path": ..., "title": ...}, ...]."""
    shown = items[:limit]
    return {"@type": "ItemList", "name": name, "numberOfItems": len(items),
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": site + o["path"], "name": o["title"]}
                                for i, o in enumerate(shown)]}


def web_application(site, path, name, description):
    """A free tool that runs in the browser (the CV builder)."""
    return {"@type": "WebApplication", "@id": site + path + "#app", "name": name, "url": site + path,
            "description": description, "applicationCategory": "BusinessApplication",
            "operatingSystem": "Any (runs in a web browser)", "inLanguage": "en",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}


