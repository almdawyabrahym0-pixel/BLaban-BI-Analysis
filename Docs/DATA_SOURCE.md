# Data source

Everything the dashboard reports starts here. This page records where the data came from, what
period it covers, how much of it there is, and what the licence allows.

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

## What is in this repository

All 14 model-ready CSVs with their manifest, the Power BI PBIP project with 80 DAX measures, the Streamlit app under `App/`, the documentation package under `Docs/` and the static page. The Python ETL (`src/`) and the 7 SQL scripts are described in `Docs/` but are **not** in this repository.

## What is not in this repository

The source workbook itself, which the ETL reads before exporting the 14 tables, and the ETL and SQL code (`src/`, `sql/`) that produced those tables.

## Known limits of the source

- Every figure is synthetic and must not be read as B.Laban's trading.
- The monthly line is flat by design; no seasonal claim is made.
- Power BI Desktop and SQL Server were not available where the project was built, so the PBIP was validated as files and the SQL reviewed but not executed.

*Source page checked 30 December 2026. If a line above says the source is not recorded, that is the honest
state of the repository: it is not a gap to fill with a guess.*
