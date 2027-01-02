# B.Laban Business Intelligence & Data Analytics

End-to-end analytics project on a full-year 2025 dessert-retail dataset.
Prepared by **Ibrahim Al-Maadawi** — **DA.HEMA**.

| | |
|---|---|
| Project | B.Laban Business Intelligence & Data Analytics |
| Domain | Food & Beverage / Retail analytics |
| Period | 1 January – 31 December 2025 |
| Source | `data/raw/BLaban_Analytics_Synthetic_Dataset.xlsx` (15 sheets, 131,742 rows) |
| Stack | Python (pandas) · SQL Server · Power BI (PBIP) · Streamlit |
| Deliverables | 14 clean tables · 7 SQL scripts · 7 report pages · 80 DAX measures · 34-slide deck · 11 documents |

**Not in this repository.** The pipeline modules under `src/` and the seven SQL Server scripts (`01_database.sql` … `07_rls.sql`) are described in this document but are not committed. What the repository does contain: the 14 model-ready CSVs with their manifest in `Data/`, the Power BI project in `PowerBI/`, the Streamlit app in `App/`, and this documentation.

## Start here

```bash
pip install -r requirements.txt
streamlit run App/app.py            # the interactive app (reads Data/*.csv)
```

Open `power_bi/BLaban.pbip` in Power BI Desktop 2.159.1231.0 or later.

## What the project found

- Net sales **EGP 9,395,719** on **36,937** completed orders,
  gross margin **55.68%**.
- **992,428 EGP (9.6%)** of line value sits on cancelled or
  refunded orders and is excluded from revenue by rule.
- Qashtota is **36.5%** of revenue; Rice Pudding earns the highest
  margin (**61.71%**) on 8.26% of revenue.
- Delivery: **91.4%** on time by status, but only
  **39.2%** inside a 45-minute target; transit is 72% of the time.
- Branch revenue follows the demand index at **r = 0.985**; margin varies by only 0.3 points.

## Data honesty

The workbook is **synthetic**. Products and categories follow B.Laban's publicly visible menu;
transactions, costs, customers and operational fields are generated. No figure here describes
B.Laban's actual trading. This is stated in the deck, the app and every document.

## Layout

```
data/raw          original workbook, never edited
data/processed    14 model-ready CSVs + manifest with SHA-256 hashes
data/quality_reports  inspection, cleaning log, 109 checks, profile, run log
src/              NOT IN THIS REPOSITORY: 5 pipeline modules + run_pipeline.py (described in ETL_DOCUMENTATION.md)
sql/              NOT IN THIS REPOSITORY: 7 scripts (described in SQL_DOCUMENTATION.md)
power_bi/         BLaban.pbip, semantic model, report, 11 .dax files, theme
streamlit/        app.py + assets
presentation/     PPTX, PDF, charts, page renders
documentation/    this folder
```

## Documents

| File | What it covers |
|---|---|
| `PROJECT_OVERVIEW.md` | The whole project in one page per layer |
| `DATA_DICTIONARY.md` | Every table and column, with types |
| `KPI_CATALOG.md` | All 80 DAX measures with DAX, unit and assumption |
| `DATA_QUALITY_REPORT.md` | Every check, every warning, how each was handled |
| `ETL_DOCUMENTATION.md` | The five pipeline stages |
| `SQL_DOCUMENTATION.md` | Schemas, tables, views, indexes, RLS |
| `POWER_BI_DOCUMENTATION.md` | Model, pages, theme, security, screenshot list |
| `DATA_MODEL_DOCUMENTATION.md` | Star schema, grains, relationships |
| `INSTALLATION_GUIDE.md` | Step-by-step setup on a clean machine |
| `TROUBLESHOOTING.md` | The errors you are likely to hit, and the fix |
| `QA_REPORT.md` | What was tested, what passed, what could not be tested |
| `PROJECT_DEFENSE_GUIDE.docx` | Arabic defence guide with Q&A |
