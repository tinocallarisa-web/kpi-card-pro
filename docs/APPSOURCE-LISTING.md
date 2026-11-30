# AppSource listing copy — KPI Card Pro v2.6.0.0

Copy ready to paste into Partner Center. **The marketplace description is the documentation most
people read and the one that goes stale fastest** — update it on every release, not only when the
code changes.

**2.6 changes what the buyer sees in a report, not what is sold:** cross-highlighting right on every figure,
fonts and sizes like the native visuals, cards that shrink as a whole, Secondary KPIs without stretching. The
Free/Pro split and the price do not change. Only the "What's new" block of the description changes;
infographics and short description stay. The certification notes must be pasted again.

Rules for this listing: no comparisons with other marketplace visuals, not even implied; compare
only with Power BI's own card. "Power BI" always with that capitalisation (rejection 100.7.1).

---

## Short description (max 100 characters)

```
KPI cards with color rules, variance, target and trend — one per category, set up in a minute.
```

*(95 characters)*

---

## Long description (max 5,000 characters, "What's new" included)

```
A number on a dashboard is only half an answer. 9.7M in revenue — is that good? Against target, against last month, compared with the other countries? A plain card leaves the reader to work it out.

KPI Card Pro puts the answer on the card: the value, its variance, the target, a trend line and a color that says on track, warning or off track. Add a category and the single card becomes a grid — up to fifty cards, one per country, product or team, each with its own figures and line.

WHAT'S NEW IN 2.6.0.0

• Click a bar in another visual and every figure follows: prior, target, variance, Secondary KPIs and trend show the highlighted part
• Fonts and sizes like the native visuals: Power BI's font picker and sizes in points
• Small cards shrink as a whole, single or in a grid, and Secondary KPIs show beside the value at any size
• Format on the canvas on every part of the card, and grids above 5,000 rows load in full

Since 2.4: follows your report's theme by default, six Pro styles, the trend below or beside the figures, and percentages that vary in points.

NO DATE TABLE, NO DAX

Comparing against the previous period normally means a date table, DATEADD and one measure per KPI. Bind your date field to Trend and the card reads the comparison off the series it already draws:

• Total of the period — the whole range
• Latest point — December against November, or against the same month last year
• Last N points — the rolling twelve months against the twelve before them

The card prints what it compares — "Dec 2025 vs Nov 2025" — so the step back can be checked, not assumed.

THREE KPIS BESIDE THE HEADLINE

Sales 5.2M means little without margin, orders and average ticket. Up to three Secondary KPIs sit next to the main value, each with its own variance; when space is short the card scales as a whole instead of squeezing the headline.

WHAT YOU GET

• Variance against a prior period, with a direction arrow and invert logic for costs
• A target, on the card and drawn on the trend line period by period
• Color rules with three states, written under the value by default, so meaning does not depend on colour alone
• Conditional formatting (fx) on the value colour and the card background, per card in a grid
• A trend line: area, line or bars, below or beside the figures, over any date or ordered period
• One card per category, in up to six columns that adapt to the width
• A logo or flag on each card, from Base64 images already in your model
• Your model's number formats, in the language of the report
• Cross-filtering by card and by period, cross-highlighting and bookmarks
• Keyboard navigation, screen-reader summaries and high-contrast support

PRIVACY

No network calls of any kind: no telemetry, no analytics, no CDN. Everything happens inside Power BI. Images must already be in your model as Base64 — links to images on a web server are rejected on purpose, which is what makes that claim literally true.

FREE AND PRO

The card is complete without a licence: value, variance with its arrow and invert logic, target, your number formats, images, the report's theme, Classic and five more styles, the setup guide, the size-adaptive layout, format on the canvas, bookmarks, keyboard, screen readers and high contrast.

Pro adds the context: six more styles, color rules and conditional formatting (fx), the trend line with clickable points and its period comparisons, Small Multiples with filtering by card and by point, Secondary KPIs, prefix and suffix, the variance pill and colours, extra tooltip measures, and the card border, radius, padding and shadow.

SEE IT BEFORE YOU BUY

While you edit a report without a licence, every Pro feature you turn on is drawn working, under a "Pro preview" watermark naming it; Small Multiples shows the first five cards. Reading view shows the free result, so a published report does not show those features unless the reader has a licence.

30-day free trial on AppSource.

Video, documentation, FAQ and sample data: https://tinocallarisa-web.github.io/kpi-card-pro/support.html
Questions: https://github.com/tinocallarisa-web/kpi-card-pro/discussions
Support: support@tcviz.com
```

---

## URLs to keep in sync

| Field | Value |
|---|---|
| Support / documentation | https://tinocallarisa-web.github.io/kpi-card-pro/support.html |
| Privacy policy | https://tinocallarisa-web.github.io/kpi-card-pro/privacy.html |
| Terms of use | https://tinocallarisa-web.github.io/kpi-card-pro/terms.html |
| Repository (certification branch) | https://github.com/tinocallarisa-web/kpi-card-pro/tree/certification |
| Demo video | https://www.youtube.com/watch?v=4fP7zYKnhWo |

No new video for 2.2 (decision 12-10-2026) nor, for now, for 2.4 (decision 05-11-2026): the current
one does not show the theme default or the Pro styles.

**The certification notes field caps at 2,500 characters** (counting CRLF) and truncates without
warning, mid-word. Paste `docs/CERTIFICATION-NOTES-SHORT.txt`. The full notes live in
`CERTIFICATION-NOTES.md` in the repository, linked from the short version.

**`privacyTermsLink` does not travel inside the `.pbiviz`.** The privacy URL shown to users comes
from Partner Center, so correcting it in `pbiviz.json` alone changes nothing.

---

## Listing images

| Asset | File | Notes |
|---|---|---|
| Offer screenshot 1 | `docs/infographic.png` (from `docs/infographic.html`) | 1366×768, general guide |
| Offer screenshot 2 | `docs/infographic-styles.png` (from `docs/infographic-styles.html`) | 1366×768, the two free styles shown and the six Pro styles |
| Offer logo | `assets/logo_300x300.png` | New Nord icon. Uploaded by hand: it does not travel in the package |
| Package icon | `assets/icon.png` | 36×36, embedded in the `.pbiviz` |

---

## Before submitting — what must be pasted by hand in Partner Center

Editing this file changes nothing in the offer.

- [ ] Long description (only the "What's new" block changes; the short description does not)
- [ ] Screenshots: upload again `docs/Infographic.png` and `docs/infographic-styles.png` (2.6: version removed from the footer, Classic named among the free styles, "the card shrinks")
- [ ] Video field unchanged: `https://www.youtube.com/watch?v=4fP7zYKnhWo` (canonical form only)
- [ ] Certification notes from `docs/CERTIFICATION-NOTES-SHORT.txt` — the field is cleared on every resubmission
- [ ] Version 2.6.0.0 is above the one currently published (check Partner Center); 2.5 must be resolved first
- [ ] Support, privacy and terms URLs checked with a real request
