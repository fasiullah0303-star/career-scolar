"""Opening a listing in the admin panel and saving it unchanged must not change any stored field (time zone included)."""
from html.parser import HTMLParser

from werkzeug.datastructures import MultiDict

from app import opportunities as O
from app.db import execute, query
from tests.test_app import app, client, csrf_from, login  # noqa: F401  (shared fixtures)

TIGP = "tigp-international-internship-program-tigp-iip-2027-academia-sinica"


class FormReader(HTMLParser):
    """Collects what a browser would submit for the listing form (the form that holds the `title` field)."""

    def __init__(self):
        super().__init__()
        self.forms, self.cur, self.sel, self.opts, self.ta = [], None, None, [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.cur = {"fields": [], "names": set()}
            self.forms.append(self.cur)
        elif self.cur is None:
            return
        elif tag == "input" and a.get("name"):
            kind = (a.get("type") or "text").lower()
            self.cur["names"].add(a["name"])
            if kind in ("checkbox", "radio"):
                if "checked" in a:
                    self.cur["fields"].append((a["name"], a.get("value", "on")))
            elif kind not in ("submit", "button", "file"):
                self.cur["fields"].append((a["name"], a.get("value") or ""))
        elif tag == "select" and a.get("name"):
            self.sel, self.opts = a["name"], []
            self.cur["names"].add(a["name"])
        elif tag == "option" and self.sel:
            self.opts.append((a.get("value", ""), "selected" in a))
        elif tag == "textarea" and a.get("name"):
            self.ta = [a["name"], ""]
            self.cur["names"].add(a["name"])

    def handle_data(self, data):
        if self.ta is not None:
            self.ta[1] += data

    def handle_endtag(self, tag):
        if tag == "select" and self.sel:
            for value, chosen in self.opts:
                if chosen:
                    self.cur["fields"].append((self.sel, value))
            self.sel = None
        elif tag == "textarea" and self.ta is not None:
            text = self.ta[1][1:] if self.ta[1].startswith("\n") else self.ta[1]
            self.cur["fields"].append((self.ta[0], text))
            self.ta = None
        elif tag == "form":
            self.cur = None

    def listing_form(self):
        return next(f for f in self.forms if "title" in f["names"])


def same(field, a, b):
    if field in ("other_countries", "eligible_countries", "education_levels", "funding_types", "employment_types"):
        return set((a or "").strip(",").split(",")) == set((b or "").strip(",").split(","))  # a set: order is not meaningful
    return a == b


def submit_unchanged(client, opp_id):
    page = client.get(f"/admin/opportunities/{opp_id}").get_data(as_text=True)
    reader = FormReader()
    reader.feed(page)
    fields = reader.listing_form()["fields"]
    fields = [(k, v) for k, v in fields if k != "_csrf"] + [("_csrf", csrf_from(page))]
    r = client.post(f"/admin/opportunities/{opp_id}", data=MultiDict(fields))
    return r, page


COMPARE = [f for f in O.FIELDS if f not in ("source_type", "confidence")]  # these two are set to "manual" on any admin save


def test_saving_any_listing_unchanged_keeps_every_field_including_the_time_zone(app, client):
    login(client)
    with app.app_context():
        ids = [(r["slug"], r["id"]) for r in query("SELECT id, slug FROM opportunities ORDER BY id")]
    assert len(ids) >= 150
    problems = {}
    for slug, opp_id in ids:
        with app.app_context():
            before = dict(query("SELECT * FROM opportunities WHERE id = ?", (opp_id,), one=True))
        resp, _ = submit_unchanged(client, opp_id)
        if resp.status_code != 302:
            problems[slug] = "not saved: " + resp.get_data(as_text=True)[:0]
            continue
        with app.app_context():
            after = dict(query("SELECT * FROM opportunities WHERE id = ?", (opp_id,), one=True))
        changed = {f: (before[f], after[f]) for f in COMPARE if same(f, before[f], after[f]) is False}
        if changed:
            problems[slug] = {f: (str(a)[:60], str(b)[:60]) for f, (a, b) in changed.items()}
    assert problems == {}


def test_a_stored_zone_outside_the_dropdown_is_still_offered_and_kept(app, client):
    login(client)
    with app.app_context():
        opp_id = query("SELECT id FROM opportunities WHERE slug = ?", (TIGP,), one=True)[0]
        execute("UPDATE opportunities SET deadline_tz = 'Pacific/Auckland' WHERE id = ?", (opp_id,))
    page = client.get(f"/admin/opportunities/{opp_id}").get_data(as_text=True)
    assert 'value="Pacific/Auckland" selected' in page
    resp, _ = submit_unchanged(client, opp_id)
    assert resp.status_code == 302
    with app.app_context():
        assert query("SELECT deadline_tz FROM opportunities WHERE id = ?", (opp_id,), one=True)[0] == "Pacific/Auckland"


def test_an_invalid_zone_is_rejected_when_a_time_is_given(app, client):
    login(client)
    with app.app_context():
        opp_id = query("SELECT id FROM opportunities WHERE slug = ?", (TIGP,), one=True)[0]
    page = client.get(f"/admin/opportunities/{opp_id}").get_data(as_text=True)
    reader = FormReader()
    reader.feed(page)
    fields = [(k, "Not/AZone" if k == "deadline_tz" else v) for k, v in reader.listing_form()["fields"] if k != "_csrf"]
    r = client.post(f"/admin/opportunities/{opp_id}", data=MultiDict(fields + [("_csrf", csrf_from(page))]))
    assert r.status_code == 200 and "Choose the time zone" in r.get_data(as_text=True)
