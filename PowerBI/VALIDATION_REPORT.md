# BLaban BI Report - build v29 validation report

## What changed after the design review

| Point in the review | What this build does |
|---|---|
| Header needs a title and last-updated date | Top header bar: page title, the page insight under it, "Data as of 31 Dec 2025" on the right |
| Sidebar crowded, small fonts | Three filters per page instead of four to five, label font 9, item font 9, 16 px spacing between panels |
| Region and channel charts too small | Grid rebalanced: first row 560 + 432 px wide cards, second row 330 + 330 + 320 px, cards now run to the bottom of the canvas |
| Donut gives too little information | Percent-of-total labels inside the slices plus the legend on the right |
| Region ranking | Bar charts sorted descending on the category, so the biggest is always first |
| Empty space at the bottom | Cards extend to y=700; only the page number sits below |
| Weak colour identity | Teal #2EC4B6 accent added to the sidebar edge, cyan #39BDEB kept for card titles |
| KPI cards need previous-period comparison | Not in this build: it needs new DAX measures in the model. Say the word and I add them as a separate model change |

## Checks on the delivered files

- Pages: 6, footers read Page 1 of 6 ... Page 6 of 6.
- JSON parse of every visual/page/report/theme file: valid.
- Field bindings: 121 projections resolved against model.bim - 0 missing.
- Canvas: every visual inside 1280x720 - 0 out of bounds.
- Model untouched: BLaban.SemanticModel/ unchanged, DAX, relationships and RLS are the originals.

## Pages and filters

1. Executive Overview - Quarter, Region, Channel.
2. Sales & Products - Category, Subcategory, Channel.
3. Branch Performance - Region, Quarter, Branch (dropdown).
4. Customer & Delivery - Segment, Channel, Delivery status.
5. Inventory & Promotions - Category, Stock status, Promotion type.
6. Workforce Operations - Role, Shift, Branch (dropdown).

## Insights on each page (from data/processed, revenue lines only)

- Executive: Walk-in 42.7% of net sales; gross margin flat at 55.6-55.7% in every region.
- Sales & Products: Qashtota 36.5% of net sales; Rice Pudding 61.7% margin, Bambouza 51.9%.
- Branch: Nasr City 395K EGP; top branch only 1.7x the smallest.
- Customer & Delivery: late deliveries 7.3%; door-to-door 34.6 minutes.
- Inventory & Promotions: 1.6% of product-branch months low or critical; waste 7.7%.
- Workforce: 11.5 orders per staff hour; 1.25 complaints per employee-day.

## Apply

1. Close Power BI Desktop completely.
2. Delete `power_bi/BLaban.Report`.
3. Extract this ZIP into `power_bi`.
4. Open `BLaban.pbip`. Every page footer reads `build v29`.
