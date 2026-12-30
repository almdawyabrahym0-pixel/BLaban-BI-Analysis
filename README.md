<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=24&duration=2600&pause=900&color=29B6E6&center=true&vCenter=true&width=820&height=44&lines=B.Laban+Business+Intelligence" alt="B.Laban Business Intelligence" />
</p>

<p align="center">
  A full year of B.Laban dessert sales: 80,830 sales lines on 40,000 orders, cleaned in Python, modelled in SQL Server, reported in a six-page Power BI project and shown in a live dashboard.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-071B33?style=for-the-badge&logo=python&logoColor=29B6E6" alt="Python" />
  <img src="https://img.shields.io/badge/SQL_Server-071B33?style=for-the-badge&logo=microsoftsqlserver&logoColor=29B6E6" alt="SQL Server" />
  <img src="https://img.shields.io/badge/Power_BI-071B33?style=for-the-badge&logo=powerbi&logoColor=29B6E6" alt="Power BI" />
  <img src="https://img.shields.io/badge/Streamlit-071B33?style=for-the-badge&logo=streamlit&logoColor=29B6E6" alt="Streamlit" />
  <a href="https://almdawyabrahym0-pixel.github.io/BLaban-BI-Analysis/"><img src="https://img.shields.io/badge/Live_dashboard-29B6E6?style=for-the-badge&logo=githubpages&logoColor=white" alt="Live dashboard" /></a>
</p>

<p align="center">
  <a href="https://almdawyabrahym0-pixel.github.io/BLaban-BI-Analysis/"><img src="Images/dashboard_overview.png" alt="B.Laban executive overview dashboard" width="100%" /></a>
</p>

## The business problem

- **What the year was worth.** EGP 9,395,719 net sales on 36,937 completed orders, gross profit EGP 5,231,685 at a 55.68% gross margin, average order value EGP 254.37, 104,234 units sold.
- **What is not revenue.** 992,428 EGP (9.6%) of line value sits on cancelled and refunded orders. Those lines are held out of every revenue figure in the model by rule, not by deletion.
- **Which product carries the range.** Qashtota is 36.5% of net sales, Koshari 26.1%, Drinks 12.8%, Bambouza 12.6%. Rice Pudding earns the highest margin at 61.71% on 8.26% of revenue.
- **Where the money is.** Cairo is the largest region (EGP 2,163,368, 23.0% of net sales), then Upper Egypt (EGP 1,842,100), Giza and Delta. Gross margin barely moves between regions: 55.64% to 55.72%.
- **Which channel sells.** Walk-in takes EGP 4,014,725 (42.7%), Delivery EGP 2,577,775, Pickup EGP 1,131,644, Website/App EGP 926,965, Call Center EGP 744,610.
- **How delivery performs.** 91.4% of deliveries are on time by status, but only 39.2% land inside a 45-minute target, and transit is 72% of the elapsed time.
- **Whether the branch plan holds.** Branch revenue follows the branch demand index at r = 0.985, and margin varies by only 0.3 points across branches.

## Data source, date and licence

| | |
|---|---|
| Dataset | A 15-sheet Excel workbook built for this project |
| Publisher | Synthetic. Transactions, costs, customers and operational fields were generated; product and category names follow B.Laban's public menu |
| Link | None: the workbook is generated for the project |
| Licence | No licence file in the repository |
| Period | 1 January 2025 to 31 December 2025, one full year |
| Size | 131,742 rows across 14 tables; 80,830 sales lines on 40,000 orders |
| Grain | One row per order line in the fact table; branch by product by day for inventory; branch by day for operations |
| Provenance status | Recorded and stated plainly: the data is synthetic and no figure describes B.Laban's actual trading |

The manifest is the contract: `Data/_manifest.csv` records the row count, column count, byte size and SHA-256 of every export.

The full record, including what is and is not in the repository, is in [`Docs/DATA_SOURCE.md`](Docs/DATA_SOURCE.md).

| Table | Rows | Grain |
|---|---:|---|
| fact_sales | 80,830 | One row per order line, 40,000 orders |
| fact_delivery | 18,252 | One row per delivered order |
| fact_inventory | 14,400 | Branch by product by day |
| fact_promotions | 5,760 | Promotion by branch by day |
| fact_branch_operations | 1,800 | Branch by day |
| dim_date | 365 | Day, 2025-01-01 to 2025-12-31 |
| dim_customer | 10,000 | Customer |
| dim_employee | 240 | Employee |
| dim_product | 40 | Product, 6 categories |
| dim_branch | 30 | Branch, 7 regions |
| dim_promotion | 8 | Promotion |
| dim_channel | 5 | Channel |
| dim_payment | 4 | Payment method |
| rls_useraccess | 8 | Row-level security map |

131,742 rows in total, exported from a 15-sheet workbook. `Data/_manifest.csv` carries the row count and SHA-256 of every file, so the export can be checked rather than trusted.
`Python/` cleans the source workbook and writes the 14 model-ready tables into `Data/`; `SQL/` loads them into SQL Server, builds the typed star schema, the views and the row-level security; `PowerBI/` holds the PBIP project with the six-page report, the 80-measure DAX library and the brand theme; `App/` is the Streamlit portal on the same tables; `Scripts/build_dashboard.py` turns the CSVs into the static page at `index.html`, which is what GitHub Pages serves.

## Structure and how to run

<p align="center">
  <img src="Docs/ARCHITECTURE.svg" alt="B.Laban architecture: 15-sheet workbook, Python ETL with 109 checks, 14 CSV exports with hashes, SQL Server star schema, Power BI report, Streamlit and static page" width="100%" />
</p>

The workbook is cleaned once by the Python pipeline, exported as fourteen typed tables with a hash manifest, and then every consumer - SQL Server, Power BI, Streamlit and the static page - reads the same tables, so a number cannot drift between them.
```
.
├── index.html                               Live dashboard: one static page, aggregates embedded
├── Scripts/
│   ├── build_dashboard.py                   Rebuilds index.html from Data/
│   └── template.html                        Page template the build script fills in
├── Data/                                    14 model-ready tables + the manifest with SHA-256 hashes
├── Python/                                  ETL: 5 modules + run_pipeline.py, requirements.txt
├── SQL/                                     7 scripts: database, staging, dimensions, facts, views, indexes, RLS
├── PowerBI/
│   ├── BLaban.pbip                          PBIP project entry point
│   ├── BLaban.Report/                       Report definition: 6 pages, visuals, bookmarks
│   ├── BLaban.SemanticModel/                Model definition: tables, relationships, measures
│   ├── DAX/                                 12 files, 80 measures and the RLS roles
│   ├── Theme/BLaban_Theme.json              Report theme
│   ├── MEASURES.md                          Every measure with its formula and intent
│   └── CAPTURE_THESE_SEVEN.md               Screenshots still to capture in Power BI Desktop
├── Docs/                                    Data dictionary, model, ETL, KPI catalogue, QA, power BI docs
└── App/                                     Streamlit app on the same tables
```
```
raw workbook  ->  Python ETL  ->  Data/*.csv  ->  SQL Server (staging -> dw)
                                                   |
                                                   +->  Power BI PBIP (6 pages, 80 measures)
                                                   +->  Streamlit app
                                                   +->  index.html (static dashboard)
```

`python Python/run_pipeline.py` runs the five stages in about 40 seconds: inspect the workbook, clean it, run 109 validation checks, profile the result, export the 14 CSVs with their hashes. The SQL scripts then load the CSVs into `staging` as text, type and key them into `dw`, and expose eleven analytical views. Row-level security runs through one predicate function driven by `dw.RLS_UserAccess`.
Six pages, each with a header, filters, KPI cards, main visuals and a footer signature:

| Page | What it shows |
|---|---|
| Executive Overview | Net sales, margin, orders, AOV, monthly trend, category and region mix |
| Sales & Products | Category, product and price-band performance, margin by product |
| Branch Performance | Branch and region ranking against the demand index, margin spread |
| Customer & Delivery | Customer value, repeat behaviour, delivery timing and ratings |
| Inventory & Promotions | Stock cover, waste, promotion lift and redemption |
| Workforce Operations | Shift coverage, hours, labour cost per order |

The 80 measures live in `PowerBI/DAX/`, grouped by subject: Sales (12), Profit (5), Orders (8), Products (7), Branches (7), Customers (7), Delivery (10), Inventory (7), Promotions (6), Workforce (8), Data quality (3), plus the RLS role definitions. `PowerBI/MEASURES.md` lists each measure with its formula.

**Opening the PBIP.** In Power BI Desktop 2.159.1231.0 or later: File → Open → `PowerBI/BLaban.pbip`. The project opens the report and the semantic model from the two folders next to it; the model expects the tables to be reachable on SQL Server, so point the connection at your instance first. `PowerBI/CAPTURE_THESE_SEVEN.md` lists the seven screenshots that must be taken on a machine with Desktop, because they cannot be rendered here.
**[almdawyabrahym0-pixel.github.io/BLaban-BI-Analysis](https://almdawyabrahym0-pixel.github.io/BLaban-BI-Analysis/)** - one static page, no server, Plotly from a CDN.

It opens on an executive overview: six KPI cards, monthly net sales, net sales by category, by region and by channel, and a region scorecard with net sales and gross margin. Three filter rows - quarter, region, channel - re-render every number and chart in the browser. The region and channel charts keep all seven regions and all five channels on screen and highlight the selected one, so the shape of the business stays visible while you filter.

The page carries pre-computed cubes, not the 80,830 rows: the whole payload is 33 KB. Rebuild it with:

```
python Scripts/build_dashboard.py --data Data
```

```bash
pip install -r Python/requirements.txt
python Python/run_pipeline.py
python Scripts/build_dashboard.py --data Data
cd App && streamlit run app.py
```

The full walkthrough, including the data step and any SQL load, is in [`Docs/RUNBOOK.md`](Docs/RUNBOOK.md).

## Data quality tests

Run of record: a fresh run on 30 December 2026 against the 14 exported tables in this repository, plus the ETL's own 109 checks.

- **Manifest hashes** - every exported file against its recorded SHA-256: 14 of 14 match
- **Row counts** - each table against the count in the manifest: 131,742 rows in total, as recorded
- **Duplicate rows** - exact duplicate rows in each table: 0 in all 14 tables
- **Missing cells** - nulls in each table: 0 in all 14 tables
- **Revenue rule** - cancelled and refunded lines held out of net sales by rule: EGP 992,428 (9.6% of line value) excluded
- **Delivery timing** - on-time by status against a 45-minute target: 91.37% by status, 39.2% inside 45 minutes
- **Branch plan** - branch revenue against the branch demand index: r = 0.985
- **ETL validation** - the pipeline's own checks before export: 109 checks in `Python/`

Every check, with the method and what it does not cover, is in [`Docs/DATA_QUALITY_CHECKS.md`](Docs/DATA_QUALITY_CHECKS.md).

## Results and limits

| KPI | Value |
|---|---|
| Net sales | EGP 9,395,719 |
| Gross profit | EGP 5,231,685 |
| Gross margin | 55.68% |
| Completed orders | 36,937 of 40,000 |
| Average order value | EGP 254.37 |
| Units sold | 104,234 |
| Active customers | 9,757 |
| On-time delivery (by status) | 91.37% |
| Waste rate | 2.61% |
| Promotion redemption | 6.95% |

The monthly line is flat by design: the dataset is a synthetic full year, and net sales stay between EGP 739,449 (February) and EGP 815,963 (August). Nothing in the data supports a seasonal claim, so the report does not make one.

**Limits.** The workbook is **synthetic**. Product names and categories follow B.Laban's publicly visible menu; transactions, costs, customers and operational fields were generated. No figure here describes B.Laban's actual trading.

There is no Power BI Desktop and no SQL Server in the environment this project was built in. The PBIP was validated as files (schema, page definitions, measure syntax, theme), and the SQL scripts were reviewed and their identifiers checked against the exported column names, but neither was executed there. `PowerBI/QA_REPORT.md` and `Docs/QA_REPORT.md` say so plainly.

## Dashboard

<p align="center">
  <a href="https://almdawyabrahym0-pixel.github.io/BLaban-BI-Analysis/"><img src="Images/web_overview.png" alt="B.Laban executive overview, live page: net sales, gross margin, orders, AOV, monthly net sales" width="100%" /></a>
</p>
<p align="center">
  <img src="Images/web_detail.png" alt="B.Laban executive overview, live page: net sales by category, region and channel, region scorecard" width="100%" />
</p>
<p align="center"><sub>Screenshots captured from the live page on 30 December 2026, 2400 px wide.</sub></p>

## Reproducing the results

```
pip install -r Python/requirements.txt
python Python/run_pipeline.py            # ~40 s: inspect, clean, validate, profile, export
cd App && streamlit run app.py           # the interactive app
python Scripts/build_dashboard.py        # rebuild index.html from Data/
```

The Streamlit app reads the same tables and never writes to them.
```bash
pip install -r Python/requirements.txt
python Python/run_pipeline.py
python Scripts/build_dashboard.py --data Data
cd App && streamlit run app.py
```

The full walkthrough, including the data step and the SQL Server load, is in
[`Docs/RUNBOOK.md`](Docs/RUNBOOK.md).

## Documentation

- [`Docs/DATA_SOURCE.md`](Docs/DATA_SOURCE.md) - where the data comes from, its period, size and licence.
- [`Docs/DATA_QUALITY_CHECKS.md`](Docs/DATA_QUALITY_CHECKS.md) - every check run against the files, with its result.
- [`Docs/RUNBOOK.md`](Docs/RUNBOOK.md) - setup, data, pipeline, SQL load and dashboard rebuild.



- [`Docs/DATA_SOURCE.md`](Docs/DATA_SOURCE.md) - where the data comes from, its period, size and licence.
- [`Docs/DATA_QUALITY_CHECKS.md`](Docs/DATA_QUALITY_CHECKS.md) - every check run against the files, with its result.
- [`Docs/RUNBOOK.md`](Docs/RUNBOOK.md) - setup, data, pipeline, SQL load and dashboard rebuild.
- [`Docs/ARCHITECTURE.svg`](Docs/ARCHITECTURE.svg) - the pipeline diagram used above.

Run `python scripts/check_repo.py` to re-check the data and the documentation contract; the same script is
ready as a GitHub Actions job in `scripts/ci/checks.yml`.

<p align="center">
  <a href="https://github.com/almdawyabrahym0-pixel/BLaban-BI-Analysis"><img src="https://img.shields.io/badge/Repository-071B33?style=for-the-badge&logo=github&logoColor=white" alt="Repository" /></a>
  <a href="https://almdawyabrahym0-pixel.github.io/BLaban-BI-Analysis/"><img src="https://img.shields.io/badge/Live_dashboard-29B6E6?style=for-the-badge&logo=githubpages&logoColor=white" alt="Live dashboard" /></a>
  <a href="https://almdawyabrahym0-pixel.github.io/Portfolio/"><img src="https://img.shields.io/badge/Portfolio-071B33?style=for-the-badge&logo=googlechrome&logoColor=29B6E6" alt="Portfolio" /></a>
</p>
