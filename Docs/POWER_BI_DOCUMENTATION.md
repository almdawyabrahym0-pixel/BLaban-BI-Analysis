# Power BI Documentation

## Target

**Power BI Desktop 2.159.1231.0 (October 2026), 64-bit.** The project is a PBIP folder with a TMSL
semantic model (`model.bim`) and a report definition (`report.json`) — the documented format that
opens without enabling any preview feature. If your build offers to upgrade the project format when
you open it, accept: the upgrade rewrites the file layout, not the model.

## What is in the project

| Part | Contents |
|---|---|
| Semantic model | 14 tables, 160 columns, 21 relationships, 80 measures, 5 hierarchies |
| Report | 7 pages, 200 visuals, one theme, real page-navigation buttons |
| Theme | `themes/BLaban_Theme.json` — palette, rounded cards, shadow, typography |
| DAX | 11 `.dax` files mirroring the measure folders |

## Data source

Every table is an M query reading a CSV from one parameter:

```
CsvRoot = "C:\BLABAN_DAHEMA_ANALYTICS\data\processed"
```

If you move the project, change that single value in **Transform data → Edit parameters** and
refresh. Nothing else references a path.

## Pages

| # | Page | Purpose |
|---|---|---|
| 1 | **HOME** | six navigation cards, each a real page-navigation action |
| 2 | Executive Overview | six KPIs, monthly trend, category, region, channel |
| 3 | Sales & Products | product table, margin by category, revenue by product |
| 4 | Branch Performance | branch ranking, region revenue, branch matrix |
| 5 | Customer & Delivery | segments, delivery outcomes, partner scorecard |
| 6 | Inventory & Promotions | stock, waste, promotion performance |
| 7 | Workforce Operations | roles, shifts, employee table, RLS overview |

Every analysis page carries the same furniture: header band with section number and title, a Home
button, a filter row, six KPI cards, two rows of visuals and a footer with the DA.HEMA signature.

## Model conventions

- Revenue measures filter `'Fact Sales'[Is Revenue Line] = 1`.
- Every ratio uses `DIVIDE()` so a zero denominator returns blank, never an error.
- `Dim Date` is marked as the date table; time intelligence assumes a continuous 2025 calendar.
- Column display names use spaces ("Net Sales") while the source columns stay snake_case, so the
  field list reads well without renaming files.

## Security

Three roles, managed in **Modeling → Manage roles**:

| Role | Rule |
|---|---|
| HQ | sees every branch (`TRUE()`) |
| Regional Manager | `Dim Branch[Region]` = the user's `Access Value` where scope is Region |
| Branch Manager | `Dim Branch[Branch ID]` = the user's `Access Value` where scope is Branch |

Test identities: `hq@blaban-demo.local`, `cairo@blaban-demo.local`, `br001@blaban-demo.local`.
Expressions are in `dax/RLS_Roles.dax`.

## The seven screenshots you must capture

No Power BI Desktop existed in the build environment, so the deck contains **labelled design
renders**, not screenshots. Capture these seven yourself, in this order, at 1600×900 or larger, with
no filters applied:

| # | Page | View to capture |
|---|---|---|
| 1 | HOME | full page, nothing selected |
| 2 | Executive Overview | full page, no slicer selection |
| 3 | Sales & Products | full page; keep the product table on its first page of rows |
| 4 | Branch Performance | full page, matrix visible |
| 5 | Customer & Delivery | full page |
| 6 | Inventory & Promotions | full page |
| 7 | Workforce Operations | full page, RLS overview table visible |

Save them into `power_bi/screenshots/` using the names `01_HOME.png` … `07_Workforce.png`, then
replace the design renders in `presentation/screenshots/` and rebuild the PDF if you want the deck
to carry the real pages.

## What is not verified here

The PBIP could not be opened in Power BI Desktop in this environment. What was verified: the JSON
is well formed, every field reference in all 200 visuals resolves against a real column or measure
in the model, and the model's relationships match the keys in the CSVs. See `QA_REPORT.md`.
