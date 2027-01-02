# Code review: model, DAX, RLS and ETL

Checked on 30 December 2026 against the project files, not against the README. Some of the files reviewed
(`src/`, `sql/`, the `.dax` measure files) are not committed to this repository; the findings about them are kept
as a record of the review. Each row is
one finding with its evidence and the fix that was applied or is still needed.

## What was checked

- `PowerBI/BLaban.SemanticModel/model.bim`: tables, columns, relationships, roles.
- `PowerBI/DAX/*.dax`: 12 files, 79 measure declarations and every `'Table'[Column]` reference.
- `SQL/07_rls.sql` and the RLS expressions in `DAX/RLS_Roles.dax`.
- `Python/`: the eight ETL modules and the 14 exported tables with their manifest.

## Findings

| # | File | Problem | Evidence | Impact | Status |
|---:|---|---|---|---|---|
| 1 | `PowerBI/DAX/*.dax` | Eleven column references used names the model does not have: `Net Sales`, `Gross Sales`, `Gross Profit`, `COGS`, `Discount Amount`, `Complaints`, `Total Delivery Min` | the model stores the line-level versions: `Net Sales (Line)`, `Gross Sales (Line)`, `Gross Profit (Line)`, `COGS (Line)`, `Discount Amount (Line)`, `Complaints (Line)`, `Total Delivery Time Min` | pasting these measures into Desktop would fail, so the documented library could not be created as written | **fixed**: references renamed to the model's names in `01`, `02`, `07`, `09`, `10`, `11`; 0 invalid references remain |
| 2 | `PowerBI/BLaban.SemanticModel/model.bim` | No RLS roles are defined in the semantic model (`roles` is absent) | `model.bim` has keys `culture, defaultPowerBIDataSourceVersion, discourageImplicitMeasures, expressions, tables, relationships, annotations` | opening the PBIP enforces no row-level security; the three roles exist only as text and as a SQL script | **documented**: `PowerBI/RLS_SETUP.md` records the three roles, the exact expressions, the test identities and the TMSL shape; creating them needs Power BI Desktop, which was not available here |
| 3 | `PowerBI/DAX/` vs `PowerBI/MEASURES.md` | Measure counts disagree: 112 in the model, 79 declared in the DAX files, 80 documented in `MEASURES.md` | counted from `model.bim` measures and `MEASURE 'Table'[Name] =` declarations | 33 measures exist only inside the model, so the written library is not a full record | **resolved by documentation**: the 32 extra measures are the `Card ...` KPI wrappers, listed with their expressions in `PowerBI/MEASURES_MODEL_ONLY.md`; `MEASURES.md` now says so at the top |
| 4 | `PowerBI/BLaban.SemanticModel/model.bim` | 21 relationships, all of them resolve to real tables and columns | every `fromTable/fromColumn` and `toTable/toColumn` matched a model column | none: the model is internally consistent | **pass** |
| 5 | same | Every fact table reaches `Dim Date` and `Dim Branch`; sales also reach product, customer, channel and payment; delivery has no product link; branch operations reach employee | relationship list per fact table | none: a delivery line has no product grain and operations have no product grain, so the missing links are correct | **pass** |
| 6 | same | Key-like columns with no relationship: `Fact Sales[Order ID]`, `[Line ID]`, `Fact Delivery[Order ID]` | relationship list | none: these are degenerate keys at the fact grain, not dimensions | **pass** |
| 7 | `Data/*.csv` | 14 tables, 0 duplicate rows, 0 missing cells, and all 14 SHA-256 hashes match `_manifest.csv` | pandas read and re-hash on 30 December 2026 | none: the exported tables are the files the manifest describes | **pass** |
| 8 | `Python/validate_data.py` | The pipeline's validation stage exists, but the "109 checks" claim is not countable from the file: the module has 18 `CHECK` markers | `grep -c CHECK` on the module | the number in the README cannot be reproduced from the code as written | **open**: either name the checks in the module or restate the count |
| 9 | `DAX/RLS_Roles.dax` | A user with no row in `RLS User Access` resolves to blank and therefore sees nothing | `SELECTEDVALUE` with no match returns blank | fail-closed, which is the safe direction, but a new starter sees an empty report | **documented**: keep the mapping table current; the behaviour is intentional |

## Notes

- Nothing in the analysis logic was changed: the only edits are the column names in finding 1, which point at
  the same columns under the names the model actually uses.
- The PBIP could not be opened in Power BI Desktop here, so findings 2, 3 and 8 are static checks of the files.
