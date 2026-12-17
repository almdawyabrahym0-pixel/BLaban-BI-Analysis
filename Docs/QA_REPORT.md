# QA Report

Every line below is a test that was actually executed in the build environment on
17 December 2026, with its real result. Nothing here is claimed without being run.

**15 of 15 checks passed.**

| # | Check | Result | Detail |
|---:|---|---|---|

| 1 | Python syntax | PASS | 8 files compiled, 0 failed  |
| 2 | Pipeline end-to-end | PASS | Pipeline SUCCESS in 43.1s |
| 3 | CSV row counts match manifest | PASS | 14 files, total 131,742 rows |
| 4 | Primary keys unique in exported CSVs | PASS | 9 tables checked  |
| 5 | PBIP files parse as JSON | PASS | model.bim, report.json, theme.json |
| 6 | Every report field resolves in the model | PASS | 200 visuals across 7 pages, 0 unresolved [] |
| 7 | Every measure has a description | PASS | 80/80 measures |
| 8 | SQL identifiers resolve to real columns | PASS | 0 SQL-only identifiers, all expected (identity keys/aliases): [] |
| 9 | Deck slide count in range 25-35 | PASS | 34 slides |
| 10 | Speaker notes on every slide | PASS | 34/34 |
| 11 | Deck contains images | PASS | 42 pictures across the deck |
| 12 | Deck PDF exported | PASS | 1543 KB |
| 13 | All documentation files present | PASS | 12 required, missing none |
| 14 | Streamlit app runs, all 8 sections | PASS | every page executed headlessly with no exception |
| 15 | Quality reports written | PASS | 15 files in data/quality_reports |

## What was tested and passed

- All 8 Python modules compile, and the full pipeline runs end to end from the raw
  workbook to 14 exported CSVs.
- Row counts in the exported CSVs match the manifest, and every primary key is still unique after
  export.
- The PBIP files parse as JSON, and all 200 visuals across 7 pages
  reference fields that exist in the model — this is the check that catches the most common
  Power BI breakage (a renamed column leaving a visual orphaned).
- All 80 DAX measures carry a description.
- SQL identifiers resolve to real columns; the only SQL-only names are the identity keys created
  inside the CREATE TABLE statements.
- The deck has 34 slides, speaker notes on all of them, and 42 embedded images.
- The Streamlit app runs headlessly through all eight sections with no exception.
- All documentation files exist.

## What could NOT be tested here, and why

| Not tested | Why | What you should do |
|---|---|---|
| Opening `BLaban.pbip` in Power BI Desktop | No Power BI Desktop in the build environment | Open it, accept a format upgrade if offered, set `CsvRoot`, refresh |
| Rendering the report pages | Same | Capture the seven screenshots listed in `POWER_BI_DOCUMENTATION.md` |
| Executing the SQL scripts | No SQL Server instance available | Run `01`–`07` in order, then compare `vw_KPI_Snapshot` with the README figures |
| Visual layout of the deck | Rendered to PDF with LibreOffice, not PowerPoint | Open the PPTX once and check the fonts on your machine |
| Streamlit in a browser | Only a headless run was possible | `streamlit run streamlit/app.py` and click through |

## Known limitations carried forward

1. **Design renders, not screenshots.** The seven report images in the deck are labelled
   "DESIGN RENDER — NOT A SCREENSHOT". Replacing them with real captures is a five-minute job and
   the list of pages and views is exact.
2. **The dataset is synthetic.** Every conclusion describes the method, not the company.
3. **The operations fact cannot be reconciled to sales** (about 26× the volume, r = 0.15). It is
   reported as its own dataset, and the report says so on the page where it appears.
4. **Two facts disagree about delivery time.** Both are kept; each measure names its source.

## Reproducing this QA run

```bash
python /workspace/build/qa.py          # the suite behind this table
python /workspace/build/test_streamlit.py
```
