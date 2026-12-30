# Data quality checks

**Run of record:** a fresh run on 30 December 2026 against the 14 exported tables in this repository, plus the ETL's own 109 checks.

**Method:** pandas read of every `Data/*.csv`, duplicate and missing-value counts per table, and a SHA-256 re-hash of each file against `Data/_manifest.csv`.

| # | Check | What it tests | Result |
|---:|---|---|---|
| 1 | Manifest hashes | every exported file against its recorded SHA-256 | 14 of 14 match |
| 2 | Row counts | each table against the count in the manifest | 131,742 rows in total, as recorded |
| 3 | Duplicate rows | exact duplicate rows in each table | 0 in all 14 tables |
| 4 | Missing cells | nulls in each table | 0 in all 14 tables |
| 5 | Revenue rule | cancelled and refunded lines held out of net sales by rule | EGP 992,428 (9.6% of line value) excluded |
| 6 | Delivery timing | on-time by status against a 45-minute target | 91.37% by status, 39.2% inside 45 minutes |
| 7 | Branch plan | branch revenue against the branch demand index | r = 0.985 |
| 8 | ETL validation | the pipeline's own checks before export | 109 checks in `Python/` |

## What these checks mean

Two layers: the ETL refuses to export a table that fails its checks, and the manifest lets anyone prove afterwards that the file they are reading is the file that was exported.

## What is not checked

- The SQL scripts were reviewed but never executed in the build environment.
- The Power BI report was validated as files, not opened in Desktop; `PowerBI/CAPTURE_THESE_SEVEN.md` lists the screenshots still to capture.
- Nothing here is real trading data.
