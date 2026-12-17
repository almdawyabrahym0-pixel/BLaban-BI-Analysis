# Design guidelines - B.Laban Enterprise Premium

## Palette

| Token | Hex | Use |
|---|---|---|
| Page background | #071B33 | canvas |
| Sidebar / secondary | #0B2D50 | sidebar, nav buttons |
| Visual background | #12466B | KPI cards, chart cards |
| Primary accent | #29B6E6 | card titles, chart series 1, table header |
| Secondary accent | #22B8A7 | sidebar edge, positive status |
| Neutral accent | #F0B84B | series 3, warning |
| Negative status | #F06464 | series 6, alerts |
| Primary text | #E8F1F8 | values, titles on dark |
| Secondary text | #8EA9C1 | axis labels, subtitles, insight line |
| Filter panel | #E8F1F8 on #C6D8E6 border | sidebar slicers |

## Typography

- Family: Segoe UI, Semibold for titles.
- Page title 20, card title 12, KPI label 12, KPI value 24, body 9, axis 9, footnote 8.

## Components

- Sidebar 236 px: brand block (y 18-70), page name (80), three filter panels from y 104 with 16 px gaps, page navigation list from y 556, build stamp at y 684.
- Header band 56 px: title 20 at y 10, insight 9 at y 36, "Data as of" right aligned, 1 px rule at y 56.
- KPI row: y 64, height 78, six equal cards, 10 px gaps; emoji + label on top, value centred.
- Card grid: row 1 y 152 height 252 (560 + 432 wide), row 2 y 414 height 286 (330 + 330 + 320), 12 px gaps, 10 px radius, 1 px #1B5A87 border.
- Every card carries a centred title in #29B6E6 and a centred subtitle in #8EA9C1.

## Chart rules

- Bar charts: sorted descending, data labels outside end, 9 px.
- Line charts: 3 px line, markers off, 9 px axis.
- Donut: 62% inner radius, percent-of-total labels inside, legend right at 8 px.
- Tables: header #29B6E6 with white bold text, banded rows #12466B / #164F76, total row bold.
- No gridlines on category axes; value gridlines #12466B at 1 px.

## Not applied, and why

- Donut centre total: not supported by the native donut visual; it would need a custom visual, which the brief rules out.
- Previous-period comparison on KPI cards: the model has no prior-period measures; adding them is a model change and needs approval.
