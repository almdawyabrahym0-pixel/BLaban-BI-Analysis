# ETL Documentation

**Not in this repository.** The pipeline modules under `src/` and the seven SQL Server scripts (`01_database.sql` … `07_rls.sql`) are described in this document but are not committed. What the repository does contain: the 14 model-ready CSVs with their manifest in `Data/`, the Power BI project in `PowerBI/`, the Streamlit app in `App/`, and this documentation.

## Entry point

```bash
python src/run_pipeline.py
```

The workbook is read once and passed between stages in memory; a full run takes about 39 seconds
on a single-core machine. Any stage that raises stops the run with a non-zero exit code, and so
does a validation failure.

## Stage 1 — `inspect_data.py`

Reads every sheet and produces evidence, not opinions: shapes, dtypes, nulls, distinct counts,
primary-key uniqueness, foreign-key orphans, and a column profile.
**Outputs:** `raw_sheet_inventory.csv`, `raw_column_profile.csv`, `raw_inspection.md`, `.json`.

## Stage 2 — `clean_data.py`

45 transformation steps, every one logged with the table, the action, the rows affected and the
reason:

1. Column names standardised to `snake_case`.
2. Text trimmed; exact duplicate rows removed (none existed).
3. Dates parsed — including `Dim_Promotion.Start_Date`/`End_Date`, which arrive as text.
4. Derived columns added beside the source, never over it: `order_status_final`, `is_revenue_line`,
   `price_source`, `is_weekend_eg`, `stock_status`, `is_within_sla`, `redemption_rate`.
5. Fact enrichment: `gross_sales`, `discount_amount`, `order_hour`, `lines_in_order`.

**Outputs:** `cleaning_log.md`, `cleaning_log.csv`, `cleaning_summary.json`.

## Stage 3 — `validate_data.py`

109 checks in five families: keys, completeness, arithmetic, ranges, and
cross-table reconciliation. Severity decides the consequence: `CRITICAL` stops the pipeline,
`WARN` and `INFO` are recorded and explained in `DATA_QUALITY_REPORT.md`.
**Outputs:** `data_quality_checks.csv/.md`, `validation_summary.json`.

## Stage 4 — `generate_data_profile.py`

Profiles the cleaned tables: per-column type, completeness, cardinality, min/median/mean/max, plus
value distributions for the columns that drive slicers.
**Outputs:** `column_profile.csv`, `data_profile.md`, `data_profile.json`.

## Stage 5 — `export_processed_data.py`

Writes 14 CSVs (ISO dates, UTF-8, no index), then a manifest with row counts, byte sizes and
SHA-256 hashes.
**Outputs:** `data/processed/*.csv`, `_manifest.csv`, `_manifest.json`.

## Design decisions

| Decision | Why |
|---|---|
| Five modules, not one script | each stage can be run and debugged alone, and each leaves a document |
| Derive instead of overwrite | the source disagreement stays visible; a reviewer can see both |
| No imputation | the data had no nulls, so imputing would have invented values |
| Hashes in the manifest | any copy of the CSVs can be verified |
| Logging to file and console | the run log is evidence in the QA report |
