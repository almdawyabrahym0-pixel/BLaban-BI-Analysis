"""
inspect_data.py — Stage 1: inspect the raw workbook exactly as delivered.

Nothing is modified here. The output is evidence: what sheets exist, what the
columns really are, which keys hold, where the data is weak. Everything the
later stages assume about the source is established in this file.

Outputs
-------
data/quality_reports/raw_sheet_inventory.csv   one row per sheet
data/quality_reports/raw_column_profile.csv    one row per column
data/quality_reports/raw_inspection.md         human-readable inspection report
"""
from __future__ import annotations

import json
from typing import Any, Dict, List

import pandas as pd

from common import (FOREIGN_KEYS, PRIMARY_KEYS, QUALITY_DIR, find_workbook,
                    read_raw_workbook, setup_logger, stamp)

log = setup_logger("blaban.inspect", QUALITY_DIR / "pipeline.log")


def _column_profile(sheet: str, df: pd.DataFrame) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for col in df.columns:
        s = df[col]
        numeric = pd.api.types.is_numeric_dtype(s)
        rows.append({
            "sheet": sheet,
            "column": col,
            "pandas_dtype": str(s.dtype),
            "rows": int(len(s)),
            "nulls": int(s.isna().sum()),
            "null_pct": round(float(s.isna().mean() * 100), 2),
            "distinct": int(s.nunique(dropna=True)),
            "min": s.min() if numeric and len(s) else "",
            "max": s.max() if numeric and len(s) else "",
            "mean": round(float(s.mean()), 4) if numeric and len(s) else "",
            "sample_values": " | ".join(map(str, s.dropna().unique()[:3])),
        })
    return rows


def inspect_workbook(path: str | None = None) -> Dict[str, Any]:
    workbook = find_workbook(path)
    log.info("Inspecting workbook: %s", workbook.name)
    frames = read_raw_workbook(workbook)

    inventory: List[Dict[str, Any]] = []
    profile: List[Dict[str, Any]] = []
    findings: List[str] = []

    for sheet, df in frames.items():
        profile.extend(_column_profile(sheet, df))
        inventory.append({
            "sheet": sheet,
            "rows": int(len(df)),
            "columns": int(df.shape[1]),
            "column_names": ", ".join(df.columns),
            "duplicate_rows": int(df.duplicated().sum()),
            "null_cells": int(df.isna().sum().sum()),
        })

    inv_df = pd.DataFrame(inventory)
    prof_df = pd.DataFrame(profile)
    inv_df.to_csv(QUALITY_DIR / "raw_sheet_inventory.csv", index=False)
    prof_df.to_csv(QUALITY_DIR / "raw_column_profile.csv", index=False)

    # ---- key and relationship evidence -----------------------------------
    key_results = []
    for sheet, keys in PRIMARY_KEYS.items():
        df = frames[sheet]
        missing = [k for k in keys if k not in df.columns]
        if missing:
            key_results.append({"check": f"PK {sheet}", "status": "FAIL",
                                "detail": f"missing key columns {missing}"})
            continue
        dups = int(df.duplicated(subset=keys).sum())
        key_results.append({
            "check": f"PK {sheet} ({', '.join(keys)})",
            "status": "PASS" if dups == 0 else "FAIL",
            "detail": f"{len(df):,} rows, {dups} duplicate key rows",
        })

    fk_results = []
    for fact, fcol, dim, dcol in FOREIGN_KEYS:
        f = frames[fact][fcol]
        d = frames[dim][dcol]
        orphans = f[~f.isin(set(d)) & f.notna()]
        fk_results.append({
            "check": f"FK {fact}.{fcol} -> {dim}.{dcol}",
            "status": "PASS" if len(orphans) == 0 else "FAIL",
            "detail": f"{len(orphans)} orphan rows"
                      + (f", values: {list(pd.unique(orphans))[:5]}" if len(orphans) else ""),
        })

    total_rows = int(inv_df["rows"].sum())
    findings.append(
        f"{len(frames)} data sheets inspected, {total_rows:,} rows in total, "
        f"{int(inv_df['columns'].sum())} columns."
    )
    fails = [k for k in key_results + fk_results if k["status"] == "FAIL"]
    findings.append(
        "All primary keys are unique and all foreign keys resolve."
        if not fails else f"{len(fails)} key/relationship problems found."
    )
    findings.append(
        f"No null cells in the data sheets." if int(inv_df["null_cells"].sum()) == 0
        else f"{int(inv_df['null_cells'].sum())} null cells found."
    )

    # ---- write the markdown report ---------------------------------------
    lines = [
        "# Raw Data Inspection Report",
        "",
        f"Source workbook: `{workbook.name}`  ",
        f"Generated: {stamp()}  ",
        "Produced by: `src/inspect_data.py`",
        "",
        "## Sheet inventory",
        "",
        "| Sheet | Rows | Columns | Duplicate rows | Null cells |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in inventory:
        lines.append(f"| {r['sheet']} | {r['rows']:,} | {r['columns']} | "
                     f"{r['duplicate_rows']} | {r['null_cells']} |")
    lines += ["", "## Primary keys", "", "| Check | Status | Detail |", "|---|---|---|"]
    for r in key_results:
        lines.append(f"| {r['check']} | {r['status']} | {r['detail']} |")
    lines += ["", "## Foreign keys", "", "| Check | Status | Detail |", "|---|---|---|"]
    for r in fk_results:
        lines.append(f"| {r['check']} | {r['status']} | {r['detail']} |")
    lines += ["", "## Headline findings", ""] + [f"- {f}" for f in findings]
    lines += ["", "## Column-level profile", "",
              "See `raw_column_profile.csv` for all columns. "
              "Columns whose declared type is not what the values need:", ""]
    suspicious = prof_df[(prof_df["pandas_dtype"] == "object") &
                         (prof_df["sample_values"].str.match(r"^\d{4}-\d{2}-\d{2}"))]
    if len(suspicious):
        for _, r in suspicious.iterrows():
            lines.append(f"- `{r['sheet']}.{r['column']}` is stored as text but holds dates.")
    else:
        lines.append("- None.")
    (QUALITY_DIR / "raw_inspection.md").write_text("\n".join(lines), encoding="utf-8")

    summary = {
        "workbook": workbook.name,
        "sheets": {r["sheet"]: {"rows": r["rows"], "columns": r["columns"]} for r in inventory},
        "total_rows": total_rows,
        "key_checks": key_results,
        "fk_checks": fk_results,
        "findings": findings,
    }
    (QUALITY_DIR / "raw_inspection.json").write_text(
        json.dumps(summary, indent=2, default=str), encoding="utf-8")

    for f in findings:
        log.info("  %s", f)
    log.info("Raw inspection written to %s", QUALITY_DIR / "raw_inspection.md")
    return summary


if __name__ == "__main__":
    result = inspect_workbook()
    print(json.dumps(result["findings"], indent=2))
