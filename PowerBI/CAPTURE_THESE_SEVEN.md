# The seven screenshots to capture in Power BI Desktop

No Power BI Desktop existed in the build environment, so no real screenshot could be taken.
The images in `presentation/screenshots/` are **design renders** of the same pages, produced from
`report.json`, and they are labelled as such on every deck slide.

Capture these seven yourself, at 1600x900 or larger, with no slicer selection:

| # | Page in the report | Save as | What must be visible |
|---|---|---|---|
| 1 | HOME | `01_HOME.png` | all six navigation cards |
| 2 | Executive Overview | `02_Executive_Overview.png` | six KPI cards, trend, donut, region and channel charts |
| 3 | Sales & Products | `03_Sales_and_Products.png` | product table and margin-by-category chart |
| 4 | Branch Performance | `04_Branch_Performance.png` | branch matrix with rank column |
| 5 | Customer & Delivery | `05_Customer_and_Delivery.png` | delivery outcomes donut and partner scorecard |
| 6 | Inventory & Promotions | `06_Inventory_and_Promotions.png` | stock charts and promotion table |
| 7 | Workforce Operations | `07_Workforce_Operations.png` | employee table and RLS overview table |

Windows: `Win + Shift + S` and save into this folder. Then, if you want the deck to carry the real
pages, overwrite the files of the same name in `presentation/screenshots/` and re-export the PDF.
