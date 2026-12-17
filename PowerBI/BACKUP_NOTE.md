# Backup

- The semantic model was never modified, so `BLaban.SemanticModel/` in your project folder is itself the original.
- Every earlier report build stays in your Drive as a versioned ZIP (v9, v10, v11, v12, v13). Any of them can be restored by the same three steps: close Power BI, delete `BLaban.Report`, extract that ZIP, open `BLaban.pbip`.
- This ZIP carries the report as `BLaban.Report/`, so extracting it over the old folder is the restore point for build v29.
