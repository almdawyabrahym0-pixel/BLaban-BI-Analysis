"""
generate_data_profile.py — Stage 4: profile the cleaned data that the model uses.

The raw inspection says what arrived. This profile describes what the project
actually builds on: column types, completeness, cardinality, distribution and
the categorical breakdowns that drive the dashboard slicers.

Outputs
-------
data/quality_reports/column_profile.csv
data/quality_reports/data_profile.md
data/quality_reports/data_profile.json
"""
from __future__ import annotations

import json
from typing import Any, Dict

import pandas as pd

import clean_data
from common import QUALITY_DIR, setup_logger, stamp

log = setup_logger("blaban.profile", QUALITY_DIR / "pipeline.log")

TABLES = [
    "Dim_Date", "Dim_Product", "Dim_Branch", "Dim_Customer", "Dim_Channel",
    "Dim_Payment", "Dim_Promotion", "Dim_Employee", "Fact_Sales",
    "Fact_Delivery", "Fact_Inventory", "Fact_Promotions",
    "Fact_Branch_Operations", "RLS_UserAccess",
]

#: Columns worth a value-count table in the profile.
CATEGORICAL_FOCUS = {
    "Dim_Product": ["category", "subcategory", "price_band"],
    "Dim_Branch": ["region", "governorate", "demand_band"],
    "Dim_Customer": ["age_group", "customer_segment", "acquisition_channel", "is_active"],
    "Dim_Channel": ["channel_name", "channel_group"],
    "Dim_Payment": ["payment_method", "payment_group"],
    "Dim_Promotion": ["promotion_type", "is_always_on"],
    "Dim_Employee": ["role", "shift"],
    "Fact_Sales": ["order_status", "order_status_final", "channel", "payment_method", "price_source"],
    "Fact_Delivery": ["delivery_partner", "delivery_status", "delivery_speed_band"],
    "Fact_Inventory": ["stock_status"],
    "Fact_Branch_Operations": ["role", "shift"],
    "RLS_UserAccess": ["role", "access_scope"],
}


def profile_tables(frames: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for table in TABLES:
        df = frames[table]
        for col in df.columns:
            s = df[col]
            numeric = pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s)
            rows.append({
                "table": table,
                "column": col,
                "dtype": str(s.dtype),
                "rows": int(len(s)),
                "nulls": int(s.isna().sum()),
                "null_pct": round(float(s.isna().mean() * 100), 2),
                "distinct": int(s.nunique(dropna=True)),
                "min": round(float(s.min()), 3) if numeric and len(s) else "",
                "median": round(float(s.median()), 3) if numeric and len(s) else "",
                "mean": round(float(s.mean()), 3) if numeric and len(s) else "",
                "max": round(float(s.max()), 3) if numeric and len(s) else "",
                "sample": " | ".join(map(str, s.dropna().unique()[:3]))[:90],
            })
    return pd.DataFrame(rows)


def build_profile(frames: Dict[str, pd.DataFrame] | None = None):
    if frames is None:
        frames, _ = clean_data.clean_all()

    prof = profile_tables(frames)
    prof.to_csv(QUALITY_DIR / "column_profile.csv", index=False)

    tables_json: Dict[str, Any] = {}
    lines = [
        "# Data Profile — Processed Model",
        "",
        f"Generated: {stamp()}  ",
        "Produced by: `src/generate_data_profile.py`",
        "",
        "This profile describes the cleaned tables that feed SQL Server, the "
        "Power BI model and the Streamlit app — not the raw workbook.",
        "",
        "## Table summary",
        "",
        "| Table | Rows | Columns | Numeric | Text | Date | Null cells |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for table in TABLES:
        df = frames[table]
        dtypes = df.dtypes
        n_num = int(sum(pd.api.types.is_numeric_dtype(t) for t in dtypes))
        n_date = int(sum(pd.api.types.is_datetime64_any_dtype(t) for t in dtypes))
        n_txt = int(df.shape[1] - n_num - n_date)
        lines.append(f"| {table} | {len(df):,} | {df.shape[1]} | {n_num} | {n_txt} | "
                     f"{n_date} | {int(df.isna().sum().sum()):,} |")
        tables_json[table] = {
            "rows": int(len(df)),
            "columns": int(df.shape[1]),
            "null_cells": int(df.isna().sum().sum()),
            "column_names": list(df.columns),
        }

    lines += ["", "## Categorical distributions", ""]
    for table, cols in CATEGORICAL_FOCUS.items():
        if table not in frames:
            continue
        df = frames[table]
        for col in cols:
            if col not in df.columns:
                continue
            vc = df[col].value_counts(dropna=False)
            top = vc.head(10)
            lines.append(f"**{table}.{col}** — {df[col].nunique()} distinct")
            lines.append("")
            lines.append("| Value | Rows | Share |")
            lines.append("|---|---:|---:|")
            for value, count in top.items():
                lines.append(f"| {value} | {count:,} | {count/len(df)*100:.1f}% |")
            if len(vc) > 10:
                lines.append(f"| _(+{len(vc)-10} more)_ | | |")
            lines.append("")

    lines += ["", "## Numeric ranges of the measures that matter", "",
              "| Table | Column | Min | Median | Mean | Max |", "|---|---|---:|---:|---:|---:|"]
    for table, cols in {
        "Fact_Sales": ["net_sales", "gross_profit", "quantity", "discount", "customer_rating"],
        "Fact_Delivery": ["total_delivery_time_min", "distance_km", "customer_rating"],
        "Fact_Inventory": ["closing_stock", "sold_qty", "waste_rate", "closing_stock_value"],
        "Fact_Promotions": ["impressions", "redemptions", "redemption_rate"],
        "Fact_Branch_Operations": ["orders_handled", "orders_per_staff_hour", "waste_rate", "complaints"],
    }.items():
        df = frames[table]
        for col in cols:
            s = df[col].astype("float64")
            lines.append(f"| {table} | {col} | {s.min():,.2f} | {s.median():,.2f} | "
                         f"{s.mean():,.2f} | {s.max():,.2f} |")

    (QUALITY_DIR / "data_profile.md").write_text("\n".join(lines), encoding="utf-8")
    (QUALITY_DIR / "data_profile.json").write_text(
        json.dumps({"generated": stamp(), "tables": tables_json}, indent=2), encoding="utf-8")

    log.info("Profile written for %d tables, %d columns", len(TABLES), len(prof))
    return prof


if __name__ == "__main__":
    p = build_profile()
    print(p.groupby("table").size().to_string())
