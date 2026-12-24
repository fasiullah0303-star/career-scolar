# Country guides review (24 country pages)

Each country page that appears in the sitemap now carries an original guide below its listing cards: three sections (funding routes, academic year and application timing, visas and arrival), three questions and answers, and three to five official links. The text lives in `seed/country_guides.json` and is shown by `app/templates/landing.html`; pages for other countries are unchanged.

## How it was written

- Written by helpers from official pages they fetched themselves (ministries, national study portals, immigration authorities, scholarship bodies, EURAXESS, university admission pages), in their own words.
- Money amounts, fees, percentages, hour limits and counts were left out on purpose, because they go stale; each text says where the current figure is published.
- Every guide passed a quality gate: 330 to 520 words in the sections, banned filler wording, no first person, no stale figures, no run of 14 or more words identical to a fetched page.
- Checked afterwards: no sentence is shared between two countries (test), 119 of 120 official links open (the one exception, `univcan.ca`, answers 403 to automated requests only), and distinctive claims were spot-checked against the saved source text (China scholarship window and visa forms, Canada Mitacs Globalink partner list, Germany uni-assist requirements, UK ATAS and English rules, Taiwan TOCFL and ARC).
- The page states that the guide was written from the official pages in December 2026.

## Per country

| Country | Words | Official pages used | Links shown |
|---|---|---|---|
| Australia | 502 | 15 | 5 |
| Austria | 517 | 10 | 5 |
| Belgium | 512 | 24 | 5 |
| Canada | 493 | 11 | 5 |
| China | 514 | 9 | 5 |
| Denmark | 471 | 17 | 5 |
| Finland | 485 | 15 | 5 |
| France | 509 | 20 | 5 |
| Germany | 507 | 6 | 5 |
| Hong Kong | 490 | 11 | 5 |
| Ireland | 486 | 13 | 5 |
| Italy | 510 | 11 | 5 |
| Japan | 519 | 13 | 5 |
| Netherlands | 516 | 17 | 5 |
| New Zealand | 518 | 12 | 5 |
| Norway | 455 | 18 | 5 |
| Portugal | 519 | 5 | 5 |
| Singapore | 504 | 11 | 5 |
| Spain | 500 | 13 | 5 |
| Sweden | 509 | 17 | 5 |
| Switzerland | 514 | 9 | 5 |
| Taiwan | 493 | 10 | 5 |
| United Kingdom | 495 | 10 | 5 |
| United States | 502 | 5 | 5 |

## Gaps the helpers reported (nothing was invented to fill them)

- **Germany:** the DAAD sites were down (a notice dated 21 December 2026) while this was written, so no DAAD link is shown. The facts come from BAMF, EURAXESS Germany, DFG, the Humboldt Foundation and uni-assist. Re-add a DAAD link once the site is back.
- **Spain:** partly verified. Several national portals were unreachable (study portal, universities and research ministries, immigration pages). The text uses EURAXESS Spain, the State Research Agency, AECID and university pages, and does not state national fee rules or a central calendar.
- **Italy:** the Italian foreign ministry's scholarship pages and CIMEA could not be read, so the text says nothing about non-EU tuition rules or accepted language certificates.
- **China:** the China Scholarship Council sites blocked automated access; its facts come from Tsinghua and Wuhan University admission pages and Chinese embassy pages.
- **Portugal:** DGES, AIMA and the consular visa portal were unreachable. Visa steps rely on University of Porto and EURAXESS Portugal pages; student working rights could not be confirmed from an official page, so the text only says to ask AIMA and the international office.
- **Singapore:** NUS pages are script-rendered and came back empty, so the text uses NTU, the Ministry of Education, ICA and MOM.
- **United Kingdom, Ireland, Taiwan, Australia, Japan, France, Belgium:** a few points could not be confirmed and were left out (listed in each helper note, not shown on the site).

## Text that will need a refresh

- The UK text mentions the Commonwealth Scholarship Commission's 2027/28 master's call (closed October 2026) and a change to the Graduate visa length from January 2027; the Swiss text describes the 2027 to 2028 Swiss government scholarship round; the Swedish text describes the Swedish Institute 2027 intake lists. These should be re-read each autumn.
- Pakistan and India are named only where the official page lists them, with the wording "on the list checked" or "for the 2027 intake": Sweden (SI lists name neither), New Zealand (Manaaki lists name neither), Belgium (VLIR-UOS lists name neither), France (India is on the Etudes en France platform list, Pakistan was not on the list fetched), Canada (the Mitacs student page lists both; the faculty page lists only Pakistan), Germany (uni-assist document lists for both).

## Information required from owner

- Nothing new. Reading the guides once and telling me of anything that looks wrong is enough; they are not legal or immigration advice and say so by pointing to the authorities.
