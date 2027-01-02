# Project Overview

## 1. The question

A dessert brand has a year of transactions in a workbook and no way to answer six ordinary
questions: what earns margin, which branches matter, how reliable delivery is, how much stock is
too much, whether promotions pay, and who may see which branch. This project builds the platform
that answers them.

## 2. The data

| Layer | Count |
|---|---|
| Sheets in the workbook | 15 (14 data + README) |
| Rows | 131,742 |
| Model tables | 14 (5 facts, 8 dimensions, 1 RLS map) |
| Sales lines / orders | 80,830 / 40,000 |
| Period | 2025-01-01 → 2025-12-31 |

The structure was clean — every primary key unique, every foreign key resolving, zero null cells.
The problems were numeric and are all documented: see `DATA_QUALITY_REPORT.md`.

## 3. The pipeline

The pipeline (`python src/run_pipeline.py`, not included in this repository) runs five stages in ~39 seconds and writes evidence for each:
inspection report, cleaning log, 109 validation checks, a data profile, and 14 CSVs
with SHA-256 hashes.

## 4. The warehouse

SQL Server, two schemas. `staging` holds text exactly as delivered; `dw` holds typed tables with
primary keys, foreign keys, columnstore indexes and eleven analytical views. Row-level security is
applied through a single predicate function driven by `dw.RLS_UserAccess`.

## 5. The report

A PBIP project targeting Power BI Desktop 2.159.1231.0: a HOME page with six navigation cards,
six analysis pages, 80 documented DAX measures, three hierarchies, a brand theme and three RLS
roles. Every page carries a header, filters, KPI cards, main visuals and a footer signature.

## 6. The app

Streamlit, same palette and same data: eight sections, sidebar filters (date, region, branch,
category, channel), KPI cards, Plotly charts and CSV export of the filtered data.

## 7. What is honest about it

- The dataset is synthetic; conclusions describe the method, not the company.
- There is no Power BI Desktop in the build environment, so the report was validated as files.
  The seven screenshots must be captured on a machine with Desktop; the exact list is in
  `POWER_BI_DOCUMENTATION.md` and `QA_REPORT.md`.
- SQL scripts were reviewed and their identifiers checked against the exported column names, but
  not executed against a live SQL Server instance here. `QA_REPORT.md` says so plainly.

## 8. Headline results

| KPI | Value |
|---|---|
| Net sales | EGP 9,395,719 |
| Gross profit | EGP 5,231,685 |
| Gross margin | 55.68% |
| Completed orders | 36,937 |
| Average order value | EGP 254.37 |
| Units sold | 104,234 |
| Active customers | 9,757 |
| On-time delivery (status) | 91.37% |
| Waste rate | 2.61% |
| Promotion redemption | 6.95% |
