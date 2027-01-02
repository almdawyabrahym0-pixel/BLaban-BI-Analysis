# Troubleshooting

**Not in this repository.** The pipeline modules under `src/` and the seven SQL Server scripts (`01_database.sql` … `07_rls.sql`) are described in this document but are not committed. What the repository does contain: the 14 model-ready CSVs with their manifest in `Data/`, the Power BI project in `PowerBI/`, the Streamlit app in `App/`, and this documentation.


### `FileNotFoundError: No .xlsx workbook found in data/raw`
Put `BLaban_Analytics_Synthetic_Dataset.xlsx` in `data/raw/`. The pipeline falls back to the first
`.xlsx` it finds there, so the name does not have to match exactly.

### `ModuleNotFoundError: No module named 'pandas'`
The virtual environment is not active, or dependencies were not installed:
`pip install -r requirements.txt`.

### The pipeline stops with a non-zero exit code
A `CRITICAL` check failed. Open `data/quality_reports/data_quality_checks.md`, find the row with
status `FAIL`, and read the detail column. Structural checks are keys, completeness, arithmetic and
ranges; they only fail if the source changed.

### Power BI says the project format is older
Accept the upgrade prompt. The model, relationships and measures are unchanged; only the file layout
is rewritten.

### Power BI loads tables but every value is blank
`CsvRoot` points at the wrong folder. **Transform data → Edit parameters**, fix it, refresh.

### `DataSource.Error: Could not find file`
The CSVs were never exported. Run `python src/run_pipeline.py` first — the PBIP reads
`data/processed`, not the workbook.

### The report opens but a visual shows an error
A field was renamed after the report was built. Compare the field against `KPI_CATALOG.md`; the
measure name in the model must match exactly, including spaces and the `%` sign.

### Streamlit: `Missing fact_sales.csv`
Same cause: the pipeline has not run. `streamlit run` does not build data.

### Streamlit warns `use_container_width will be removed`
Harmless on current versions. It still works in Streamlit 1.65. If a future version removes it,
replace `use_container_width=True` with `width="stretch"` in `streamlit/app.py`.

### SQL: `BULK INSERT` permission denied
The SQL Server service account cannot read the folder. Grant read access, or use the Import Flat
File wizard into the same staging tables — the schema is in `02_staging.sql`.

### SQL: `The INSERT statement conflicted with the FOREIGN KEY constraint`
A fact was loaded before its dimension. Run `03_dimensions.sql` before `04_facts.sql`.

### RLS: a user sees nothing at all
Their email is not in `dw.RLS_UserAccess` (SQL) or does not match `USERPRINCIPALNAME()` (Power BI).
Emails are compared case-insensitively in SQL and exactly in Power BI — keep them lower-case.

### Excel shows `#N/A` in the raw workbook
The raw file is never written by this project. If you edited it, restore it from the ZIP; the
pipeline's `data/raw` copy is the reference.
