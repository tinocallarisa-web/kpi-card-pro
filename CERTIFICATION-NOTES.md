# KPI Card Pro — Certification Notes — v2.7.0.0

> **2.7.0.0** — no change to licensing, privileges or Pro features. New free function *Style template → Copy or paste format*: a panel inside the visual, in edit mode only, that shows the card's own format settings as text (JSON) to copy and accepts the same text from another KPI Card Pro. On Apply, only properties that exist in the Format pane are accepted, each with its type and range; texts, fx rules, units, thresholds and periods are never included. Saved in a single `persistProperties` call from the click, never from the selection callback. Copying uses `document.execCommand("copy")` on a click; the clipboard is never read (the user pastes into a text box). `privileges` stays empty. Pro settings pasted without a licence follow the usual gating. The trend line below the figures now fills the width of the card. Full list: CHANGELOG.md.
>
> **2.6.0.0** — no change to licensing, privileges or the Free/Pro split. Cross-highlighting: Prior, Target, the Secondary KPIs and the trend now read `highlight` too (they used the totals, so the variance was wrong while highlighting). More than 5,000 rows: `dataReductionAlgorithm.window` 5,000 plus `fetchMoreData(true)` while `metadata.segment` is present, up to 20 segments; every `update()` still emits exactly one `renderingStarted` and one `renderingFinished`/`Failed`, including the one that asks for more rows; if rows remain, `displayWarningIcon`. Format mode: the click handlers no longer call `stopPropagation()` in format mode, so `HtmlSubSelectionHelper` receives them; Prior & Target, Secondary KPIs, image and status are now sub-selectable. Font pickers and sizes in points; the whole card scales when it does not fit. Full list: CHANGELOG.md.
>
> **2.5.0.0** — filter out (1180.2.2.3, flagged on 2.1 and 2.4): the sample .pbix shows it on two pages — page 2 "KPI Pro 2" (Small Multiples by country beside a native bar chart: click a card, or a point of its trend line, and the chart filters) and page 1 "KPI Pro" (click a country card and the other four KPI cards recalculate for that country). In edit mode without a licence both are drawn under the Pro preview watermark and the clicks work there too; a single card with no Small Multiples and no Trend has no category to filter by, like the native Card. Also new: conditional formatting selectors created with createDataViewWildcardSelector (same behaviour), the common TCViz Pro preview watermark, npm audit 0. See docs/CERTIFICATION-NOTES-SHORT.txt.
>
> 2.4.0.0 enforces Latest point and Last N points as Pro, limits the Small Multiples preview to five cards, makes the report's theme the default look (Classic stays available), adds six Pro styles drawn under the preview watermark without a licence, a trend position (bottom, right, auto) and variance in points for percentage measures. With a Trend bound, values now read Power BI's subtotal (`rowSubtotalsPerLevel` is on by default) instead of summing the months. A style changes colours, weights, the trend's line style and, in Ledger and Editorial, the serif; never font sizes or padding. Everything else below is unchanged from 2.3. Full list: CHANGELOG.md.

> The text pasted into Partner Center is `docs/CERTIFICATION-NOTES-SHORT.txt` (the field caps at
> 2,500 characters and is cleared on every resubmission). This file is the complete reference the
> short version points to.

**Visual GUID:** `kpiCardProTCViz`
**Plan:** `kpi-card-pro-tcviz` (matched on a Service ID ending in it)
**Publisher:** TCViz — support@tcviz.com

| | |
|---|---|
| Source (certification branch) | https://github.com/tinocallarisa-web/kpi-card-pro/tree/certification |
| Support / documentation | https://tinocallarisa-web.github.io/kpi-card-pro/support.html |
| Privacy policy | https://tinocallarisa-web.github.io/kpi-card-pro/privacy.html |
| Terms of use | https://tinocallarisa-web.github.io/kpi-card-pro/terms.html |
| Changelog | https://tinocallarisa-web.github.io/kpi-card-pro/changelog.html |
| Video walkthrough | https://www.youtube.com/watch?v=4fP7zYKnhWo |

---

## Please read first — Pro preview

Without a licence, **in edit mode only**, a Pro feature the user turns on is drawn *working*
under a "Pro preview" watermark that names it, together with Power BI's own licence notification
(banner naming the feature, then the persistent Upgrade bar). This is intentional, not missing
gating: it is how the author sees what they would be buying. The Small Multiples preview draws the
first five cards, and the watermark says so.

In reading view, before the licence has resolved, and wherever licences cannot be read (Publish to
Web, embedding, export), the **free** result is drawn with no watermark. Power BI's own licence notice can still appear in
reading view when the report asks for a Pro feature and the licence can be read. A published report
therefore does not show an unpaid Pro feature. The gate is the host view mode
(`options.viewMode !== 0`), not Desktop versus Service, and it is granted **per feature**.

---

## Filter out — note 1180.2.2.3 on 2.1.0.0, fixed in 2.2.0.0

2.1.0.0 passed certification with the soft failure *"Your visual does not appear to filter outwards
to other visuals"*. The cause was not missing selection: in Small Multiples a click already called
`selectionManager.select()`, but the card itself did not change, so nothing on screen showed it, and
the single card had nothing selectable at all. In 2.2.0.0:

1. **Small Multiples:** click a card — the rest of the page filters by its category, the selected card
   stays sharp and the others dim to 30%. `aria-pressed` reflects it.
2. **Trend:** every point of the line carries its own selection ID (chained with the card's in small
   multiples), so a click filters by that period — March of Spain, not March of every card. Selected
   points are marked with a ring; in bar trends the other bars dim.
3. **Ctrl+click** adds, a second click removes, a click on empty space calls `selectionManager.clear()`.
4. Our own selection does not arrive through `registerOnSelectCallback` (only external changes such as
   bookmarks do), so after `select()` the visual repaints through `render()` — not `update()`, so no
   rendering events are emitted outside `update()`.
5. A single card with no Small Multiples and no Trend has no category to filter by, like the native
   Card; with Trend it filters through its points.

## What is new in 2.2.0.0

- **Color rules (Pro)** replace Status with the same settings plus *Value itself* as basis and the card
  background or border as targets. [2.3: superseded — fx works per card in Small Multiples] Power BI's conditional formatting (fx) is documented as not supported
  for matrix-based visuals, and this visual uses the matrix mapping to combine Small Multiples and Trend,
  so the rules are custom conditional formatting.
- **Style templates** (free) apply only to properties absent from `metadata.objects`, and only to free
  properties, so a template cannot unlock Pro card styling.
- **Setup guide** (free): a panel inside the visual in edit mode only (never in reading view, never in
  format mode). It reads which wells are bound and offers the templates. Its two buttons call
  `persistProperties` for `style.template` and `style.guide` (2.7: also the format applied with *Copy or paste format*) — always from a user click, never from the
  selection callback.
- **On-object formatting** (`supportsOnObjectFormatting`, `enablePointerEventsFormatMode`): number,
  label, variance, trend and card, with styles and shortcuts. In format mode a click formats and does not
  select.
- **Size-adaptive layout:** the main number shrinks to fit; Small Multiples columns are a maximum; a
  short single card withdraws its extras in a fixed order.
- **Accessibility:** each card's `aria-label` carries value, period, variance, target and status; arrow
  keys, Home and End move between cards; the trend is a `role="slider"` with `aria-valuetext` per point.
- **Localisation:** 12 languages. The Format pane was English-only up to 2.1 because the settings had no
  keys; the keys in `capabilities.json` are now applied at runtime (`src/i18n.ts`).

## What is new in 2.1.0.0

- **Status (Pro).** The value as a percentage of the target or the prior period, against two
  thresholds, in three states (on track, warning, off track), with a "lower is better" mode. The
  state is written as text under the value as well as coloured, so it does not rely on colour; in
  high contrast only the text is drawn.
- **Native number formatting.** Every figure uses its own measure's format string and the report
  locale through `powerbi-visuals-utils-formattingutils` (`valueFormatter`, 6.1.2). Display units
  scale on top of the format; percentages are never scaled.
- **Dynamic format strings.** `general.formatString` is declared in `capabilities.json`; when the
  host sends a per-value format it is used, otherwise the column format.
- **Secondary KPIs layout.** Right, row or list, chosen automatically, identical on every card of a
  grid. The grid never scrolls horizontally.
- **Trend hover value** and `supportEnhancedTooltips`.

## Rendering events

Every `update()` emits exactly one `renderingStarted` followed by exactly one `renderingFinished`
or `renderingFailed`, on every exit path. Repaints triggered outside `update()` (licence
resolution, the layout retry when the host element has no size yet) call the render routine
directly and emit no events.

## Privacy and network

- `privileges: []`. No HTTP requests, telemetry, analytics or CDN.
- The Image role accepts only `data:image/<type>;base64,<payload>`. Every other scheme — http,
  https, blob, javascript — is rejected at parse time. Images are rendered through an `<img>` src
  attribute, never by building markup from user data. No `innerHTML` anywhere.
- Nothing is stored outside the report.

## Data handling

The Total/SubTotal API is enabled for row subtotals, so the figure on each card is the aggregate
Power BI computes with the measure's own aggregation, not a sum performed by the visual. Subtotal
nodes are filtered out of the hierarchy: they are not rendered as cards and are excluded from the
trend series.

## Licensing

`IVisualLicenseManager` only. `getAvailableServicePlans()` is requested after the first paint and
never blocks it; on failure the visual stays Free and shows no purchase prompt. Plans in state
Active or Warning are accepted. `isLicenseUnsupportedEnv` and `isLicenseInfoAvailable` are
respected. Notifications follow `clearLicenseNotification` → `notifyFeatureBlocked` (banner naming
the feature) → `notifyLicenseRequired` after ~10 s. No licensing UI of the visual's own.

## Free and Pro

**Free:** one KPI card with value, prior-period variance with arrow and invert logic, and target;
the model's number formats, display units and decimals; label styling; card background and border
colour; images; the report's theme and six style templates; the setup guide; format on the canvas; native and modern tooltips; cross-filtering, cross-highlighting, bookmarks
(`registerOnSelectCallback`); keyboard navigation, ARIA labels, high contrast; context menu.

**Pro:** Color rules and conditional formatting (fx); the trend line with its target and hover values, and the value modes it enables;
six more styles (Boardroom, Ledger, Editorial, Signal, Aurora, Terrace); Small Multiples (up to 50 cards, 1–6 columns); Secondary KPIs (up to 3); prefix and suffix; the
variance pill and custom variance colours; extra tooltip measures; card border width, radius,
padding and drop shadow.

## Testing instructions

1. Import the `.pbiviz` (Insert → More visuals → Import from file) and open the sample `.pbix`,
   which includes a "Tips & Hints" page.
2. **Free, no licence.** A measure in Value renders one card. Add Prior Period and Target: the
   variance with its arrow and the "Prior: / Target:" line appear. With Small Multiples (Pro; without a licence, in edit mode under the Pro preview watermark), click a card: the report cross-filters. A single card has nothing to filter by, like the native Card; with Trend it filters through its points.
   Right-click: the Power BI context menu opens.
3. Format the Value measure as a percentage in the model: the card shows it as a percentage, in
   the report's language.
4. In **edit mode**, turn on Color rules, bind Small Multiples or Trend, or add Secondary KPIs: each
   renders working under the "Pro preview" watermark, a banner names the feature, and after about
   10 seconds the Upgrade bar appears. Remove the feature and both go.
5. Switch to **reading view**: the free result, no watermark; Power BI's own licence notice may appear.
6. With Small Multiples, 6 columns and Secondary KPIs, make the visual narrower: every card keeps the
   same layout and they scale down together (to 40 %), with no horizontal scrollbar; the grid
   scrolls vertically only below that.
7. Switch to another report page and back: the state is kept.
8. With an active plan, the same features render without the watermark.

No external accounts, API keys or credentials are required.
