"""
export_processed_data.py — Stage 5: write the model-ready CSV files.

Outputs land in data/processed/ with ISO dates, UTF-8 encoding and no index
column, so they can be loaded by SQL Server (BULK INSERT / Import Wizard),
by Power BI, or by the Streamlit app without a second transformation step.

A manifest records row counts, column counts, byte sizes and SHA-256 hashes so
any later copy can be verified.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

import pandas as pd

import clean_data
from common import PROCESSED_DIR, QUALITY_DIR, setup_logger, stamp

log = setup_logger("blaban.export", QUALITY_DIR / "pipeline.log")

EXPORT_ORDER = [
    "Dim_Date", "Dim_Product", "Dim_Branch", "Dim_Customer", "Dim_Channel",
    "Dim_Payment", "Dim_Promotion", "Dim_Employee", "Fact_Sales",
    "Fact_Delivery", "Fact_Inventory", "Fact_Promotions",
    "Fact_Branch_Operations", "RLS_UserAccess",
]


def _write(df: pd.DataFrame, path: Path) -> None:
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_datetime64_any_dtype(out[col]):
            out[col] = out[col].dt.strftime("%Y-%m-%d")
        elif pd.api.types.is_bool_dtype(out[col]):
            out[col] = out[col].astype(int)
    out.to_csv(path, index=False, encoding="utf-8")


def export(frames: Dict[str, pd.DataFrame] | None = None) -> pd.DataFrame:
    if frames is None:
        frames, _ = clean_data.clean_all()

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    manifest = []
    for table in EXPORT_ORDER:
        df = frames[table]
        path = PROCESSED_DIR / f"{table.lower()}.csv"
        _write(df, path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        manifest.append({
            "table": table,
            "file": path.name,
            "rows": int(len(df)),
            "columns": int(df.shape[1]),
            "bytes": path.stat().st_size,
            "sha256": digest,
        })
        log.info("  exported %-26s %7d rows  %8.1f KB", path.name, len(df), path.stat().st_size / 1024)

    man_df = pd.DataFrame(manifest)
    man_df.to_csv(PROCESSED_DIR / "_manifest.csv", index=False)
    (PROCESSED_DIR / "_manifest.json").write_text(
        json.dumps({"generated": stamp(), "files": manifest,
                    "total_rows": int(man_df["rows"].sum()),
                    "total_bytes": int(man_df["bytes"].sum())}, indent=2), encoding="utf-8")
    log.info("Exported %d tables, %s rows, %.1f MB",
             len(manifest), f"{man_df['rows'].sum():,}", man_df["bytes"].sum() / 1_048_576)
    return man_df


if __name__ == "__main__":
    m = export()
    print(m.to_string(index=False))
