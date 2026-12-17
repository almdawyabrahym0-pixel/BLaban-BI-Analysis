"""
clean_data.py — Stage 2: standardise, type and enrich the workbook.

Cleaning philosophy for this project
------------------------------------
* No valid record is deleted to make the data look tidier. The only deletions
  are exact duplicate rows, and the count of anything removed is logged.
* Business facts are never overwritten. Where the source disagrees with itself
  (order status per line, delivery metrics duplicated across two facts, price
  drift), the source column is kept and a clearly named derived column is added
  next to it, so the report can show both and the documentation can explain
  which one a measure uses.
* Column names are standardised to snake_case for SQL and Python; Power BI
  gives them friendly display names through the model layer.
"""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Tuple

import pandas as pd

from common import (CRITICAL_STOCK_THRESHOLD, DATA_END, DATA_START,
                    DELIVERY_CHANNELS, DELIVERY_SLA_MINUTES, EGYPT_WEEKEND_DAYS,
                    LOW_STOCK_THRESHOLD, QUALITY_DIR, read_raw_workbook,
                    setup_logger, stamp)

log = setup_logger("blaban.clean", QUALITY_DIR / "pipeline.log")

CLEANING_LOG: List[Dict[str, Any]] = []


def _log_step(table: str, action: str, rows: int, detail: str = "") -> None:
    CLEANING_LOG.append({"table": table, "action": action, "rows_affected": int(rows),
                         "detail": detail})


def snake(name: str) -> str:
    """'Order_Status' -> 'order_status'; 'Snapshot_Month' -> 'snapshot_month'."""
    s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", str(name).strip())
    s = re.sub(r"[^0-9A-Za-z]+", "_", s)
    return re.sub(r"_+", "_", s).strip("_").lower()


def _standardise_columns(df: pd.DataFrame, table: str) -> pd.DataFrame:
    original = list(df.columns)
    df = df.copy()
    df.columns = [snake(c) for c in df.columns]
    renamed = {o: n for o, n in zip(original, df.columns) if o != n}
    if renamed:
        _log_step(table, "standardise column names", len(renamed),
                  f"{len(renamed)} columns renamed to snake_case")
    return df


def _trim_text(df: pd.DataFrame, table: str) -> pd.DataFrame:
    df = df.copy()
    trimmed = 0
    for col in df.select_dtypes(include="object").columns:
        before = df[col].copy()
        df[col] = df[col].astype("string").str.strip()
        trimmed += int((before.astype("string").fillna("") != df[col].fillna("")).sum())
    if trimmed:
        _log_step(table, "trim whitespace", trimmed, "text values trimmed")
    return df


def _drop_exact_duplicates(df: pd.DataFrame, table: str) -> pd.DataFrame:
    dups = int(df.duplicated().sum())
    if dups:
        df = df.drop_duplicates().reset_index(drop=True)
        _log_step(table, "drop exact duplicate rows", dups,
                  "identical across every column, safe to remove")
    else:
        _log_step(table, "drop exact duplicate rows", 0, "none found")
    return df


# --------------------------------------------------------------------------
# Dimension cleaning
# --------------------------------------------------------------------------
def clean_dim_product(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Dim_Product"), "Dim_Product"), "Dim_Product")
    df["unit_price"] = df["unit_price"].astype("float64")
    df["unit_cost"] = df["unit_cost"].astype("float64")
    df["unit_margin"] = (df["unit_price"] - df["unit_cost"]).round(2)
    df["margin_pct"] = (df["unit_margin"] / df["unit_price"] * 100).round(2)
    df["price_band"] = pd.cut(df["unit_price"], bins=[0, 70, 100, 10_000],
                              labels=["Value", "Core", "Premium"]).astype("string")
    df["category_sort"] = df["category"].astype("category").cat.codes + 1
    _log_step("Dim_Product", "derive margin, price band", len(df),
              "unit_margin, margin_pct, price_band, category_sort added")
    return df.sort_values("product_id").reset_index(drop=True)


def clean_dim_branch(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Dim_Branch"), "Dim_Branch"), "Dim_Branch")
    df["demand_index"] = df["demand_index"].astype("float64")
    df["demand_band"] = pd.cut(df["demand_index"], bins=[0, 1.0, 1.2, 10],
                               labels=["Low", "Medium", "High"]).astype("string")
    df["branch_label"] = df["branch_id"] + " " + df["branch_name"]
    _log_step("Dim_Branch", "derive demand band", len(df), "demand_band, branch_label added")
    return df.sort_values("branch_id").reset_index(drop=True)


def clean_dim_customer(df: pd.DataFrame, sales: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Dim_Customer"), "Dim_Customer"), "Dim_Customer")
    buyers = set(sales["customer_id"].dropna().unique())
    df["is_active"] = df["customer_id"].isin(buyers).astype(int)
    inactive = int((df["is_active"] == 0).sum())
    _log_step("Dim_Customer", "flag customers with no orders", inactive,
              f"{inactive} customers kept in the dimension but flagged is_active = 0")
    return df.sort_values("customer_id").reset_index(drop=True)


def clean_dim_date(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Dim_Date"), "Dim_Date"), "Dim_Date")
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    df["date_key"] = df["date"].dt.strftime("%Y%m%d").astype(int)
    df["month_start"] = df["date"].values.astype("datetime64[M]")
    df["month_start_key"] = pd.to_datetime(df["month_start"]).dt.strftime("%Y%m%d").astype(int)
    df["year_month"] = df["date"].dt.strftime("%Y-%m")
    df["month_short"] = df["date"].dt.strftime("%b")
    df["day_of_week"] = df["date"].dt.dayofweek + 1
    df["day_of_month"] = df["date"].dt.day
    df["week_of_year"] = df["date"].dt.isocalendar().week.astype(int)
    # Source flag marks Fri/Sat/Sun. Egypt's weekend is Fri/Sat, so the source
    # flag is kept as delivered and a corrected flag is added beside it.
    df["is_weekend_source"] = df["is_weekend"].astype(int)
    df["is_weekend_eg"] = df["day_name"].isin(EGYPT_WEEKEND_DAYS).astype(int)
    df = df.drop(columns=["is_weekend", "year", "week_number"])
    df = df.rename(columns={"quarter": "quarter_label", "month_number": "month_number"})
    corrected = int((df["is_weekend_source"] != df["is_weekend_eg"]).sum())
    _log_step("Dim_Date", "correct weekend flag", corrected,
              f"{corrected} days differ between source flag (Fri/Sat/Sun) and Egypt Fri/Sat")
    return df.sort_values("date").reset_index(drop=True)


def clean_dim_channel(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Dim_Channel"), "Dim_Channel"), "Dim_Channel")
    df["channel_group"] = df["channel_name"].apply(
        lambda c: "Off-Premise" if c in DELIVERY_CHANNELS else "On-Premise").astype("string")
    _log_step("Dim_Channel", "derive channel group", len(df), "channel_group added")
    return df.sort_values("channel_id").reset_index(drop=True)


def clean_dim_payment(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Dim_Payment"), "Dim_Payment"), "Dim_Payment")
    df["payment_group"] = df["payment_method"].apply(
        lambda p: "Cash" if str(p).strip().lower() == "cash" else "Digital").astype("string")
    _log_step("Dim_Payment", "derive payment group", len(df), "payment_group added")
    return df.sort_values("payment_id").reset_index(drop=True)


def clean_dim_promotion(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Dim_Promotion"), "Dim_Promotion"), "Dim_Promotion")
    # Start_Date / End_Date arrive as text: parse them properly.
    df["start_date"] = pd.to_datetime(df["start_date"], errors="coerce")
    df["end_date"] = pd.to_datetime(df["end_date"], errors="coerce")
    bad = int(df["start_date"].isna().sum() + df["end_date"].isna().sum())
    if bad:
        _log_step("Dim_Promotion", "parse promotion dates", bad, "unparseable dates left null")
    df["duration_days"] = (df["end_date"] - df["start_date"]).dt.days + 1
    df["is_always_on"] = ((df["start_date"] <= pd.Timestamp(DATA_START)) &
                          (df["end_date"] >= pd.Timestamp(DATA_END))).astype(int)
    df["discount_pct"] = (df["discount_rate"] * 100).round(2)
    _log_step("Dim_Promotion", "parse dates and derive duration", len(df),
              "start_date/end_date parsed from text, duration_days, is_always_on added")
    return df.sort_values("promotion_id").reset_index(drop=True)


def clean_dim_employee(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Dim_Employee"), "Dim_Employee"), "Dim_Employee")
    _log_step("Dim_Employee", "standardise", len(df), "no changes required")
    return df.sort_values("employee_id").reset_index(drop=True)


def clean_rls(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "RLS_UserAccess"), "RLS_UserAccess"), "RLS_UserAccess")
    df["user_email"] = df["user_email"].str.lower()
    df["access_scope"] = df["access_value"].apply(
        lambda v: "All Branches" if str(v).upper() == "ALL"
        else ("Branch" if str(v).upper().startswith("BR") else "Region")).astype("string")
    _log_step("RLS_UserAccess", "classify access scope", len(df),
              "access_scope added: ALL / Region / Branch")
    return df.sort_values("user_email").reset_index(drop=True)


# --------------------------------------------------------------------------
# Fact cleaning
# --------------------------------------------------------------------------
def clean_fact_sales(df: pd.DataFrame, product: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Fact_Sales"), "Fact_Sales"), "Fact_Sales")
    df["order_date"] = pd.to_datetime(df["order_date"]).dt.normalize()
    df["date_key"] = df["order_date"].dt.strftime("%Y%m%d").astype(int)
    for c in ["quantity", "line_id"]:
        df[c] = df[c].astype(int)
    for c in ["unit_price", "discount", "net_sales", "cogs", "gross_profit", "customer_rating"]:
        df[c] = df[c].astype("float64")
    df["prep_time_min"] = df["prep_time_min"].astype(int)
    df["delivery_time_min"] = df["delivery_time_min"].astype(int)

    # Time is delivered as HH:MM text.
    df["order_hour"] = df["order_time"].str.slice(0, 2).astype(int)
    df["order_minute"] = df["order_time"].str.slice(3, 5).astype(int)
    df["order_ts"] = df["order_date"] + pd.to_timedelta(df["order_hour"], unit="h") \
        + pd.to_timedelta(df["order_minute"], unit="m")

    df["gross_sales"] = (df["quantity"] * df["unit_price"]).round(2)
    df["discount_amount"] = df["discount"].round(2)

    # Order status is stored per line. Roll it up without touching the line value.
    status = df.groupby("order_id")["order_status"].transform(
        lambda s: "Completed" if (s == "Completed").all()
        else ("Cancelled" if (s == "Cancelled").any() else "Refunded"))
    mixed = int((df.groupby("order_id")["order_status"].nunique() > 1).sum())
    df["order_status_final"] = status
    df["is_completed_line"] = (df["order_status"] == "Completed").astype(int)
    df["is_revenue_line"] = (df["order_status_final"] == "Completed").astype(int)
    _log_step("Fact_Sales", "derive order-level status", mixed,
              f"{mixed} orders carry mixed line statuses; order_status_final derived, "
              "line order_status preserved")

    df["is_delivery_channel"] = df["channel"].isin(DELIVERY_CHANNELS).astype(int)
    dim_price = product.set_index("product_id")["unit_price"]
    df["list_price"] = df["product_id"].map(dim_price)
    df["price_source"] = (df["unit_price"] != df["list_price"]).map(
        {True: "Revised Price", False: "List Price"}).astype("string")
    revised = int((df["price_source"] == "Revised Price").sum())
    _log_step("Fact_Sales", "flag price drift", revised,
              f"{revised} lines transacted at a price different from Dim_Product list price")

    df["lines_in_order"] = df.groupby("order_id")["line_id"].transform("size").astype(int)
    _log_step("Fact_Sales", "enrich", len(df),
              "date_key, order_ts, order_hour, gross_sales, is_revenue_line, "
              "is_delivery_channel, list_price, price_source, lines_in_order added")
    return df.sort_values(["order_date", "order_id", "line_id"]).reset_index(drop=True)


def clean_fact_delivery(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Fact_Delivery"), "Fact_Delivery"), "Fact_Delivery")
    df["order_date"] = pd.to_datetime(df["order_date"]).dt.normalize()
    df["date_key"] = df["order_date"].dt.strftime("%Y%m%d").astype(int)
    df["order_hour"] = df["order_time"].str.slice(0, 2).astype(int)
    for c in ["distance_km", "customer_rating"]:
        df[c] = df[c].astype("float64")
    for c in ["prep_time_min", "delivery_time_min", "total_delivery_time_min"]:
        df[c] = df[c].astype(int)
    df["is_delivered"] = df["delivery_status"].isin(["Delivered", "Late"]).astype(int)
    df["is_on_time_status"] = (df["delivery_status"] == "Delivered").astype(int)
    df["is_within_sla"] = (df["total_delivery_time_min"] <= DELIVERY_SLA_MINUTES).astype(int)
    df["is_failure"] = df["delivery_status"].isin(["Failed", "Cancelled"]).astype(int)
    df["delivery_speed_band"] = pd.cut(
        df["total_delivery_time_min"], bins=[0, 40, 55, 70, 10_000],
        labels=["Fast", "Normal", "Slow", "Very Slow"]).astype("string")
    _log_step("Fact_Delivery", "derive delivery flags", len(df),
              f"is_delivered, is_on_time_status, is_within_sla (<={DELIVERY_SLA_MINUTES} min), "
              "is_failure, delivery_speed_band added")
    return df.sort_values(["order_date", "order_id"]).reset_index(drop=True)


def clean_fact_inventory(df: pd.DataFrame, product: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Fact_Inventory"), "Fact_Inventory"), "Fact_Inventory")
    df["snapshot_month"] = pd.to_datetime(df["snapshot_month"]).dt.normalize()
    df["snapshot_date_key"] = df["snapshot_month"].dt.strftime("%Y%m%d").astype(int)
    for c in ["opening_stock", "received_qty", "sold_qty", "waste_qty", "closing_stock"]:
        df[c] = df[c].astype(int)
    df["available_qty"] = df["opening_stock"] + df["received_qty"]
    df["waste_rate"] = (df["waste_qty"] / df["available_qty"].replace(0, pd.NA)).astype("float64").round(4)
    df["stock_turnover"] = (df["sold_qty"] / df["closing_stock"].replace(0, pd.NA)).astype("float64").round(3)
    df["stock_status"] = pd.cut(
        df["closing_stock"], bins=[-1, CRITICAL_STOCK_THRESHOLD, LOW_STOCK_THRESHOLD, 10_000],
        labels=["Critical", "Low", "Healthy"]).astype("string")
    df["is_low_stock"] = (df["closing_stock"] < LOW_STOCK_THRESHOLD).astype(int)
    unit_cost = product.set_index("product_id")["unit_cost"]
    df["closing_stock_value"] = (df["closing_stock"] * df["product_id"].map(unit_cost)).round(2)
    low = int(df["is_low_stock"].sum())
    _log_step("Fact_Inventory", "derive stock health", low,
              f"{low} branch-product-months below the {LOW_STOCK_THRESHOLD}-unit low stock threshold")
    return df.sort_values(["snapshot_month", "branch_id", "product_id"]).reset_index(drop=True)


def clean_fact_promotions(df: pd.DataFrame, promo: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Fact_Promotions"), "Fact_Promotions"), "Fact_Promotions")
    df["snapshot_month"] = pd.to_datetime(df["snapshot_month"]).dt.normalize()
    df["snapshot_date_key"] = df["snapshot_month"].dt.strftime("%Y%m%d").astype(int)
    for c in ["impressions", "redemptions"]:
        df[c] = df[c].astype(int)
    for c in ["discount_rate", "expected_sales_uplift"]:
        df[c] = df[c].astype("float64")
    df["redemption_rate"] = (df["redemptions"] / df["impressions"].replace(0, pd.NA)).astype("float64").round(4)
    df["discount_pct"] = (df["discount_rate"] * 100).round(2)

    window = promo.set_index("promotion_id")[["start_date", "end_date"]]
    df["promo_start_date"] = df["promotion_id"].map(window["start_date"])
    df["promo_end_date"] = df["promotion_id"].map(window["end_date"])
    month_end = df["snapshot_month"] + pd.offsets.MonthEnd(0)
    df["is_in_window"] = ((df["snapshot_month"] >= df["promo_start_date"]) &
                          (month_end <= df["promo_end_date"])).astype(int)
    outside = int((df["is_in_window"] == 0).sum())
    _log_step("Fact_Promotions", "flag promotions outside their own window", outside,
              f"{outside} rows sit in months the promotion was not running; kept and flagged")
    return df.sort_values(["snapshot_month", "promotion_id", "branch_id", "product_id"]).reset_index(drop=True)


def clean_fact_branch_operations(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardise_columns(_drop_exact_duplicates(_trim_text(df, "Fact_Branch_Operations"), "Fact_Branch_Operations"), "Fact_Branch_Operations")
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    df["date_key"] = df["date"].dt.strftime("%Y%m%d").astype(int)
    for c in ["orders_handled", "complaints"]:
        df[c] = df[c].astype(int)
    for c in ["avg_prep_time_min", "waste_rate", "stockout_rate", "staff_hours",
              "orders_per_staff_hour"]:
        df[c] = df[c].astype("float64")
    df["day_name"] = df["date"].dt.day_name()
    df["is_weekend_eg"] = df["day_name"].isin(EGYPT_WEEKEND_DAYS).astype(int)
    df["complaints_per_100_orders"] = (df["complaints"] / df["orders_handled"].replace(0, pd.NA) * 100).astype("float64").round(2)
    _log_step("Fact_Branch_Operations", "enrich", len(df),
              "date_key, day_name, is_weekend_eg, complaints_per_100_orders added")
    return df.sort_values(["date", "branch_id", "employee_id"]).reset_index(drop=True)


# --------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------
def clean_all(path: str | None = None) -> Tuple[Dict[str, pd.DataFrame], pd.DataFrame]:
    """Return the cleaned frames plus the cleaning log as a DataFrame."""
    CLEANING_LOG.clear()
    raw = read_raw_workbook(path)
    log.info("Cleaning %d sheets", len(raw))

    sales_raw = _standardise_columns(raw["Fact_Sales"].copy(), "Fact_Sales")

    cleaned: Dict[str, pd.DataFrame] = {}
    cleaned["Dim_Product"] = clean_dim_product(raw["Dim_Product"])
    cleaned["Dim_Branch"] = clean_dim_branch(raw["Dim_Branch"])
    cleaned["Dim_Date"] = clean_dim_date(raw["Dim_Date"])
    cleaned["Dim_Channel"] = clean_dim_channel(raw["Dim_Channel"])
    cleaned["Dim_Payment"] = clean_dim_payment(raw["Dim_Payment"])
    cleaned["Dim_Promotion"] = clean_dim_promotion(raw["Dim_Promotion"])
    cleaned["Dim_Employee"] = clean_dim_employee(raw["Dim_Employee"])
    cleaned["Dim_Customer"] = clean_dim_customer(raw["Dim_Customer"], sales_raw)
    cleaned["Fact_Sales"] = clean_fact_sales(raw["Fact_Sales"], cleaned["Dim_Product"])
    cleaned["Fact_Delivery"] = clean_fact_delivery(raw["Fact_Delivery"])
    cleaned["Fact_Inventory"] = clean_fact_inventory(raw["Fact_Inventory"], cleaned["Dim_Product"])
    cleaned["Fact_Promotions"] = clean_fact_promotions(raw["Fact_Promotions"], cleaned["Dim_Promotion"])
    cleaned["Fact_Branch_Operations"] = clean_fact_branch_operations(raw["Fact_Branch_Operations"])
    cleaned["RLS_UserAccess"] = clean_rls(raw["RLS_UserAccess"])

    log_df = pd.DataFrame(CLEANING_LOG)
    log_df.insert(0, "step", range(1, len(log_df) + 1))
    log_df.to_csv(QUALITY_DIR / "cleaning_log.csv", index=False)

    total = int(log_df["rows_affected"].sum())
    log.info("Cleaning finished: %d transformation steps, %d row-level changes", len(log_df), total)

    lines = [
        "# Cleaning Log",
        "",
        f"Generated: {stamp()}  ",
        "Produced by: `src/clean_data.py`",
        "",
        "Every transformation applied to the source data, in order. "
        "Rows removed are limited to exact duplicates; nothing else is dropped.",
        "",
        "| # | Table | Action | Rows affected | Detail |",
        "|---:|---|---|---:|---|",
    ]
    for _, r in log_df.iterrows():
        lines.append(f"| {r['step']} | {r['table']} | {r['action']} | "
                     f"{r['rows_affected']:,} | {r['detail']} |")
    (QUALITY_DIR / "cleaning_log.md").write_text("\n".join(lines), encoding="utf-8")

    (QUALITY_DIR / "cleaning_summary.json").write_text(
        json.dumps({"steps": len(log_df), "row_changes": total,
                    "rows_removed": int(log_df.loc[log_df["action"].str.contains("duplicate"), "rows_affected"].sum()),
                    "tables": {k: int(len(v)) for k, v in cleaned.items()}},
                   indent=2), encoding="utf-8")
    return cleaned, log_df


if __name__ == "__main__":
    frames, log_df = clean_all()
    for name, df in frames.items():
        print(f"{name:28s} {len(df):>7,} rows  {df.shape[1]:>3} cols")
