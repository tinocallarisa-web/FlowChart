# AppSource listing copy — Flow Chart v1.3.0.0

Copy ready to paste into Partner Center, English only (the listing; the visual itself has 44
languages). **The marketplace description is the documentation most people read** — update it on
every release.

Limits measured in Partner Center: *Search results summary* 100 characters, *Description*
5,000 (truncated silently). **Editing this file does not change the offer**: the field
Microsoft reviews lives only in the console.

Counted with Python on 2026-12-22: summary **92** characters, description **4,393** characters (4,458 counting CRLF line breaks).

**Video 1.2 (27-10-2026):** `https://www.youtube.com/watch?v=FotaI7ziHxg` — already in `src/visual.ts`, support.html,
the notes and the README. Paste it in Partner Center → Offer listing → Videos (canonical form only).

---

## Offer name

```
Flow Chart
```

---

## Search results summary

```
Process and hierarchy diagrams for Power BI: levels to nodes, with swimlanes and KPI badges.
```

---

## Description

```
A process lives in a table: one row per case, one column per step. Flow Chart turns those columns into the diagram people actually argue about — where the volume goes, where it comes back, and where it stops.

Power BI has no built-in flow diagram, and the decomposition tree opens one branch at a time. Flow Chart shows every step and every branch at once, sized by your measure. Best for analysts and report authors mapping a sales channel, a supply chain, an order process or a customer journey.

GETTING STARTED

Two fields are enough: drag one field per level (step) into Levels, in order, and optionally a measure into Value; without it each row counts 1. The visual builds the nodes (boxes), links them, orders each level so the lines cross as little as possible and sizes every link by the measure.

WHAT'S NEW IN 1.3.0.0

Report theme as the default style, copy or paste format, 44 languages, an Accessibility card, text in points that shrinks with the visual, readable node text on any fill. New in Pro: six collection styles.

THE DIAGRAM

• One field per level, in the order you drag them — the field names do not matter
• Link width by value, so the main route is visible before anyone reads a number
• A node can have more than one parent: two channels feeding the same step draw correctly
• Rework loops back to an earlier level are drawn as dashed returns, not hidden
• Horizontal or vertical, with node and layer spacing under your control
• Zoom, fit and a minimap; large diagrams fit the visual when they load

MAKE IT YOURS (FREE)

• Report theme by default: nodes and levels take the colors of your report theme
• Classic and five more templates, and setup tips while you edit that apply them in one click
• Copy or paste format: give another Flow Chart the same look in one step
• 44 languages, following Power BI
• Link labels: the value, its share of the total, or both
• Level headers with your field names, a background grid, a background color and step numbers
• Legend position, size and field names
• Format on the canvas: click a node, a link or the legend to format it there
• Numbers in your model's format, dynamic format strings included

NATIVE INTEGRATION

• Click a node or a link to cross-filter the report; Escape clears the selection
• Tooltips on nodes and links: value, share of the total, inflow, outflow and origin
• Keyboard: arrow keys along the flow, Home and End, + / − / 0 to zoom; screen reader labels and high contrast
• Accessibility card: forced high contrast, focus ring color and width, minimum text size
• Text in points that shrinks with the visual: a small visual shows the whole diagram instead of cutting it

PRO

• Collapse and expand branches — the first thing you reach for in a large diagram
• Node search, to find one step in a diagram you cannot read at a glance
• The Variants panel: the most traveled complete paths (variants), first step to last, ranked and traceable on the diagram
• Swimlanes: labeled bands across the diagram by department, region or phase
• Node images from a Base64 (image as text) column in your model, with a background and a shape
• The KPI badge: add a Target measure and every node shows actual against target, with ▲/▼ and the % variance
• Color rules: up to three rules that color a node by its value, its share of the total or its variance against Target
• Extra measures in the tooltip
• Six collection styles shared with the other TCViz visuals: Boardroom, Ledger, Editorial, Signal, Aurora, Terrace

FREE AND PRO

The free tier draws your whole diagram — every node, every link, in a published report too. What Pro adds is the layer on top: the tools that only start to matter once a diagram is too big to read at a glance, and the wells that turn it into an analysis.

While you edit a report without a license, the Pro features you turn on are drawn working on the five largest nodes, under a "Pro preview" watermark naming them, so you can see them on your own data. Reading view shows the free result with no watermark.

PRIVACY

No network requests of its own: the only call is Power BI's license check to Microsoft. No analytics, no telemetry, no external scripts. Your data never leaves the report. Node images must be Base64 in your model: web image links are rejected on purpose.

Documentation: https://tinocallarisa-web.github.io/FlowChart/support.html
Support: support@tcviz.com
```

---

## URLs to keep in sync

| Field | URL |
|---|---|
| Support / documentation | https://tinocallarisa-web.github.io/FlowChart/support.html |
| Privacy policy | https://tinocallarisa-web.github.io/FlowChart/privacy.html |
| Terms / licence | https://tinocallarisa-web.github.io/FlowChart/terms.html |
| GitHub repo | https://github.com/tinocallarisa-web/FlowChart |
| Video | https://www.youtube.com/watch?v=FotaI7ziHxg |

Canonical YouTube URL only (policy 100.3.3.3). Shortened links, `/shorts/` and `/embed/` are
rejected automatically.

## Keywords (3)

```
flow chart
process flow
process mining
```

**`process mining` replaces `Organization Chart` (2026-10-27).** That keyword was a bet,
made on 2026-09-22, on a parent–child mode for Flow Chart. Org charts went to their own visual
instead (Org Chart by TCViz, `Employee` + `Manager`), so the keyword was promising something Flow
Chart does not do: people arrived with the wrong data shape. Measured against the 85 visuals in
this niche, the most used keywords are `hierarchy` (18), `process mining` (10), `flow` (7) and
`tree` (5); `process mining` describes what the Variants panel and the rework loops actually do.

**`KPI` was dropped earlier.** It brought the wrong audience — someone searching KPI wants a card,
not a diagram — and it competed with KPI Card Pro for one of only three slots.

## Plan

| Field | Value |
|---|---|
| Plan ID | `flow-chart-tcviz` — Service ID `tino_callarisa.flow-chart.flow-chart-tcviz`, matched by `SP_IDENTIFIER` in `src/visual.ts` |
| Plan name | Flow Chart Pro |
| Plan description | Unlocks collapse and expand, the node search, the Variants panel, swimlanes, node images, the KPI badge, extra tooltip fields, color rules and the six collection styles. |
| Price | 4.99 USD per user per month, 49.99 USD per user per year (unchanged; `datos/cartera/precios.csv`) |
| Trial | Yes (unchanged) |

## Offer setup

Existing offer: nothing here changes in 1.3.0.0. Check against the console, do not retype.

| Field | Value |
|---|---|
| Offer ID | `flow-chart` (from the Service ID `tino_callarisa.flow-chart.flow-chart-tcviz`; it can never be changed) |
| Offer alias | `flow-chart` (not verified: keep the one in Partner Center) |
| Categories (max 2) | unchanged: keep the ones in Partner Center |
| Industries (max 2) | unchanged: keep the ones in Partner Center |

## Images

| Asset | File |
|---|---|
| Images (Partner Center takes 5, in this order) | `assets/Screenshot_1.png` … `Screenshot_5.png` (1366×768) |
| Infographics | `assets/infographic.png`, `assets/infographic-pro.png`: for the website, not for Partner Center |
| Offer icon | `assets/logo_300x300.png`, uploaded by hand: it does not travel inside the package |
| Package icon | `assets/icon.png`, embedded as `content.iconBase64` |

## What to paste in Partner Center for 1.3.0.0

1. Offer listing → Description: paste the HTML (counted by `ficha_html.py`, it must stay under 5,000) of `docs/APPSOURCE-DESCRIPTION.html` (generated by `utillaje/ficha_html.py`), not the text above.
2. Images: Screenshot_1 to Screenshot_5, in order, replacing the 1.2 infographic.
3. Plan "Flow Chart Pro" → Plan description (adds the six collection styles).
4. Videos: unchanged unless a 1.3 video is made (canonical URL only).
5. Notes for certification: `docs/CERTIFICATION-NOTES-SHORT.txt` (the field empties on every submission).
