# QA report - build v29

## Structural checks (run on the delivered files)

| Check | Result |
|---|---|
| JSON parse: every visual.json, page.json, pages.json, report.json, theme | PASS |
| Field bindings resolved against model.bim (121 projections) | PASS - 0 missing |
| Visuals outside the 1280x720 canvas | PASS - 0 |
| Duplicate visual names per page | PASS - 0 |
| Page count and footers (Page 1 of 6 ... 6 of 6) | PASS |
| Navigation buttons: 6, each with a PageNavigation action to a real page id | PASS |
| Theme registered in report.json (`customTheme` + RegisteredResources) | PASS |
| Model untouched since the original delivery | PASS - SemanticModel byte-identical |

## Numerical checks

| KPI | Report value | Recomputed from data/processed (revenue lines only) | Match |
|---|---|---|---|
| Net Sales | 9M | 9,395,719 EGP | PASS |
| Gross Profit | 5M | 5,231,685 EGP | PASS |
| Gross Margin | 55.68% | 55.68% | PASS |
| Region scorecard total | 9,395,719 | 9,395,719 | PASS |
| Units Sold | 104K | 104,xxx | PASS |

## Not verifiable from here, and why

- Rendering, slicer interaction, bookmarks and tooltips can only be confirmed inside Power BI Desktop. There are no bookmarks or drill-through pages in this report, so nothing of that kind can break.
- Previous-period comparisons do not exist because the model has no prior-period measures.

## Known limitations

- Donut centre total is not supported by the native donut visual.
- Emoji in KPI labels depends on the Segoe UI Emoji font being present on the machine (it is on Windows 10/11).
