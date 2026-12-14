# Cookie consent and analytics (Phase 2)

This page describes what the site does with Google Tag Manager (GTM), Google Analytics 4 (GA4) and AdSense, and how to
check it. It describes the implementation; it is not legal advice. Whether it satisfies the rules that apply to you
(for example the EU ePrivacy rules and GDPR, the UK PECR and UK GDPR, or Pakistani law) is a question for the site
owner or a lawyer.

## What happens on a page view

| Situation | What the browser does |
|---|---|
| First visit, no choice yet | The page is served with no Google code in it. `site.js` shows the cookie banner. **No request is made to any Google host, and no `_ga*` cookie is set.** Cookies left by the earlier version of the site (which loaded GTM without asking) are removed. |
| **Reject all** | The choice `{analytics:false}` is saved in `localStorage` (`cs_consent_v2`). Nothing from Google is ever loaded. The banner stays away for 180 days. |
| **Accept all** | `site.js` sets Google Consent Mode (`analytics_storage` denied, then updated to granted) and only then adds `https://www.googletagmanager.com/gtm.js?id=<GTM_ID>`. The GA4 tag inside the container sets `_ga` and `_ga_<property>`. |
| **Settings** | The visitor chooses per category (Analytics; Advertising only if an AdSense ID is set) and presses **Save my choices**. Nothing is ticked by default. |
| Changing the choice later | The footer link **Cookie settings** (and the button on `/cookies`) reopens the Settings. Turning analytics off removes the Google cookies and reloads the page so the Google scripts are gone. |
| JavaScript off | The banner is hidden (it needs JavaScript) and nothing from Google loads. The old `<noscript><iframe>` for GTM was removed because it would have loaded GTM without consent. |
| Choice older than 180 days, or from another version | Ignored; the banner asks again. |

The only things stored without a choice are essential: the `cs_session` cookie (form protection, admin sign-in) and
browser storage for the saved list, CV draft, theme and view mode. Rejecting never blocks content.

## Where it lives

* `app/templates/base.html`: the switches on `<body>` (`data-gtm`, `data-ga`, `data-adsense`), the banner and the footer link. No GTM script or iframe is in the HTML.
* `app/static/js/site.js` `consent()`: the only place that loads Google code. `analyticsEvents()` (the `ai_referral` and `apply_click` dataLayer events) also runs only after analytics is allowed.
* `app/security.py`: the CSP no longer needs an inline-script nonce or a GTM frame. The GTM and Google Analytics hosts stay allowed because they are used after opt-in.
* `app/templates/pages/cookies.html` and `privacy.html`: the policies. They change with the settings (no banner and "no analytics" wording when `GTM_ID` is empty and no GA4/AdSense ID is set).
* `tests/test_consent.py`: server-side checks, plus real-browser checks (Playwright; skipped if it is not installed).
* `tests/google_guard.py` and its baseline were regenerated on purpose for this change.

## What the owner still has to check (outside the code)

1. **Inside the GTM container (GTM-PD6ZQF8P)** the code can only see the container ID, not its tags. Open the container in Tag Manager and confirm it holds analytics tags only (the GA4 configuration tag). Anything else in it (Google Ads, remarketing, Meta pixel, custom HTML) would now run under the *Analytics* choice, and the Cookie Policy would be wrong. Add a separate consent category before adding such tags.
2. Consent Mode: tags that have built-in consent checks (the GA4 tag does) will respect the `analytics_storage` signal. Preview the container once with *Tag Assistant* on the live site to confirm the GA4 tag fires after **Accept all** and not after **Reject all**.
3. GA4 data settings (data retention, Google signals, IP handling, the data-sharing settings) are in the GA4 admin and are not visible to the code. The Privacy Policy says that Google receives the IP address and browser details when the tags load; it does not state a retention period for that reason. Add it once it is known.
4. Cookie lifetime: `_ga` and `_ga_<property>` were measured on the live site at 400 days (the limit of current browsers). The Cookie Policy says so.
5. If AdSense is switched on later, enter the publisher ID in Admin > Settings; the banner then shows an Advertising category and the ads load only after it is allowed.

## How to verify on the live site after deployment

In a private window with DevTools > Network open (filter: `google`):

1. Open the home page. The banner appears. Expect **no** request to `googletagmanager.com` or `google-analytics.com`, and no `_ga*` cookie under Application > Cookies.
2. Press **Reject all**, browse three pages. Expect the same.
3. Open **Cookie settings** in the footer, tick Analytics, **Save my choices**. Expect `gtm.js` and then a `g/collect` request, and the two `_ga*` cookies.
4. Open **Cookie settings** again, untick Analytics, **Save my choices**. The page reloads; expect the cookies gone and no Google requests.
