"""
validate_data.py — Stage 3: prove what the cleaned data does and does not satisfy.

Every check below is executed against the cleaned frames and reports the real
number of offending rows. Nothing is asserted that is not measured: a check
that fails stays failed in the report and is explained in
DATA_QUALITY_REPORT.md rather than being silently dropped or "fixed" by
deleting rows.

Severity
--------
CRITICAL  structural break (keys, types, arithmetic) — the pipeline stops.
WARN      real inconsistency in the source that analysis must handle by rule.
INFO      an expected property of the data worth recording.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List

import pandas as pd

import clean_data
from common import (DATA_END, DATA_START, DELIVERY_CHANNELS, FOREIGN_KEYS,
                    LOW_STOCK_THRESHOLD, PRIMARY_KEYS, QUALITY_DIR,
                    REQUIRED_COLUMNS, setup_logger, stamp)

log = setup_logger("blaban.validate", QUALITY_DIR / "pipeline.log")

RESULTS: List[Dict[str, Any]] = []


def _add(check_id: str, area: str, description: str, severity: str,
         failing: int, detail: str, tolerance: int = 0) -> None:
    status = "PASS" if failing <= tolerance else ("FAIL" if severity == "CRITICAL" else severity)
    RESULTS.append({
        "check_id": check_id, "area": area, "check": description,
        "severity": severity, "status": status,
        "failing_rows": int(failing), "detail": detail,
    })


def _snake_cols(df: pd.DataFrame) -> pd.DataFrame:
    return df


def validate(frames: Dict[str, pd.DataFrame] | None = None) -> pd.DataFrame:
    RESULTS.clear()
    if frames is None:
        frames, _ = clean_data.clean_all()
    f = {k: _snake_cols(v) for k, v in frames.items()}

    # ---------------- structure: keys ------------------------------------
    for table, keys in PRIMARY_KEYS.items():
        cols = [clean_data.snake(c) for c in keys]
        df = f[table]
        missing = [c for c in cols if c not in df.columns]
        if missing:
            _add(f"PK-{table}", "Keys", f"Primary key present on {table}", "CRITICAL",
                 len(missing), f"missing columns {missing}")
            continue
        dups = int(df.duplicated(subset=cols).sum())
        _add(f"PK-{table}", "Keys", f"Primary key unique on {table} ({', '.join(cols)})",
             "CRITICAL", dups, f"{len(df):,} rows, {dups} duplicate keys")

    # ---------------- structure: foreign keys ----------------------------
    for fact, fcol, dim, dcol in FOREIGN_KEYS:
        fc, dc = clean_data.snake(fcol), clean_data.snake(dcol)
        fact_df, dim_df = f[fact], f[dim]
        if fc not in fact_df.columns or dc not in dim_df.columns:
            _add(f"FK-{fact}.{fcol}", "Keys", f"{fact}.{fcol} -> {dim}.{dcol}",
                 "CRITICAL", 1, "column missing")
            continue
        orphans = fact_df[~fact_df[fc].isin(set(dim_df[dc]))]
        _add(f"FK-{fact}.{fcol}", "Keys", f"{fact}.{fcol} -> {dim}.{dcol}",
             "CRITICAL", len(orphans),
             f"{len(orphans)} orphan rows" if len(orphans) else "all values resolve")

    # ---------------- structure: required columns ------------------------
    for table, cols in REQUIRED_COLUMNS.items():
        df = f[table]
        for c in cols:
            cc = clean_data.snake(c)
            if cc not in df.columns:
                _add(f"COL-{table}.{c}", "Completeness", f"{table}.{c} exists", "CRITICAL", 1, "column missing")
                continue
            nulls = int(df[cc].isna().sum())
            _add(f"COL-{table}.{c}", "Completeness", f"{table}.{c} is populated",
                 "CRITICAL", nulls, f"{nulls} nulls")

    # ---------------- arithmetic -----------------------------------------
    fs = f["Fact_Sales"]
    prod = f["Dim_Product"].set_index("product_id")
    calc_net = fs["quantity"] * fs["unit_price"] - fs["discount"]
    bad = int((calc_net - fs["net_sales"]).abs().gt(0.01).sum())
    _add("AR-net", "Arithmetic", "net_sales = quantity x unit_price - discount", "CRITICAL", bad,
         f"{bad} lines disagree by more than 0.01")

    bad = int(((fs["net_sales"] - fs["cogs"]) - fs["gross_profit"]).abs().gt(0.01).sum())
    _add("AR-gp", "Arithmetic", "gross_profit = net_sales - cogs", "CRITICAL", bad,
         f"{bad} lines disagree by more than 0.01")

    calc_cogs = fs["quantity"] * fs["product_id"].map(prod["unit_cost"])
    bad = int((calc_cogs - fs["cogs"]).abs().gt(0.01).sum())
    _add("AR-cogs", "Arithmetic", "cogs = quantity x Dim_Product.unit_cost", "CRITICAL", bad,
         f"{bad} lines disagree by more than 0.01")

    fi = f["Fact_Inventory"]
    balance = fi["opening_stock"] + fi["received_qty"] - fi["sold_qty"] - fi["waste_qty"]
    bad = int((balance != fi["closing_stock"]).sum())
    _add("AR-inv", "Arithmetic", "closing_stock = opening + received - sold - waste", "CRITICAL", bad,
         f"{bad} rows do not balance")

    fd = f["Fact_Delivery"]
    bad = int(((fd["prep_time_min"] + fd["delivery_time_min"]) - fd["total_delivery_time_min"]).abs().gt(0).sum())
    _add("AR-del", "Arithmetic", "total_delivery_time_min = prep + delivery", "CRITICAL", bad,
         f"{bad} rows disagree")

    # ---------------- domain ranges --------------------------------------
    bad = int((fs["quantity"] <= 0).sum())
    _add("RG-qty", "Ranges", "quantity > 0", "CRITICAL", bad, f"{bad} lines")
    bad = int((fs["discount"] > fs["quantity"] * fs["unit_price"]).sum())
    _add("RG-disc", "Ranges", "discount never exceeds gross line value", "CRITICAL", bad, f"{bad} lines")
    bad = int(((fs["customer_rating"] < 1) | (fs["customer_rating"] > 5)).sum())
    _add("RG-rating", "Ranges", "customer_rating between 1 and 5", "WARN", bad, f"{bad} lines")
    bad = int(((fi["opening_stock"] < 0) | (fi["closing_stock"] < 0) | (fi["sold_qty"] < 0)).sum())
    _add("RG-stock", "Ranges", "inventory quantities are non-negative", "CRITICAL", bad, f"{bad} rows")
    fp = f["Fact_Promotions"]
    bad = int((fp["redemptions"] > fp["impressions"]).sum())
    _add("RG-promo", "Ranges", "redemptions <= impressions", "WARN", bad, f"{bad} rows")

    # ---------------- date coverage --------------------------------------
    dd = f["Dim_Date"]
    bad = int((~fs["order_date"].between(pd.Timestamp(DATA_START), pd.Timestamp(DATA_END))).sum())
    _add("DT-sales", "Dates", "every sales date exists in Dim_Date for 2025", "CRITICAL", bad, f"{bad} lines")
    bad = int((~dd["date"].between(pd.Timestamp(DATA_START), pd.Timestamp(DATA_END))).sum())
    _add("DT-dim", "Dates", "Dim_Date covers exactly 2025-01-01 to 2025-12-31", "CRITICAL", bad,
         f"{bad} rows outside the period; {len(dd)} day rows")

    # ---------------- consistency: order status --------------------------
    mixed = int((fs.groupby("order_id")["order_status"].nunique() > 1).sum())
    _add("CS-mixed", "Consistency", "each order carries one status across its lines", "WARN", mixed,
         f"{mixed} orders mix Completed with Cancelled/Refunded lines; "
         "order_status_final derived and line status preserved")

    non_rev = fs[fs["order_status"] != "Completed"]
    share = non_rev["net_sales"].sum() / fs["net_sales"].sum() * 100
    _add("CS-revenue", "Consistency", "cancelled/refunded lines are excluded from revenue by rule",
         "INFO", len(non_rev),
         f"{len(non_rev):,} lines carry {non_rev['net_sales'].sum():,.0f} EGP "
         f"({share:.1f}% of net sales); is_revenue_line flags them")

    # ---------------- consistency: delivery vs sales ---------------------
    sales_status = fs.groupby("order_id")["order_status_final"].first()
    joined = fd.set_index("order_id").join(sales_status.rename("sales_status"), how="left")
    disagree = int((((joined["delivery_status"].isin(["Delivered", "Late"])) &
                     (joined["sales_status"] != "Completed")) |
                    ((joined["delivery_status"].isin(["Failed", "Cancelled"])) &
                     (joined["sales_status"] == "Completed"))).sum())
    _add("CS-delstatus", "Consistency", "delivery status agrees with order status", "WARN", disagree,
         f"{disagree} delivery rows disagree with the order's sales status")

    metrics = fd.merge(
        fs.groupby("order_id")[["prep_time_min", "delivery_time_min", "customer_rating"]].mean(),
        on="order_id", suffixes=("_delivery", "_sales"))
    diff_prep = int((metrics["prep_time_min_delivery"] - metrics["prep_time_min_sales"]).abs().gt(0.5).sum())
    _add("CS-dupmetrics", "Consistency", "prep/delivery time and rating are identical in both facts",
         "WARN", diff_prep,
         f"{diff_prep} of {len(metrics):,} orders disagree; Fact_Delivery and Fact_Sales hold "
         "independent copies of the same measures")

    zero = int(((fs["delivery_time_min"] == 0) & (fs["is_delivery_channel"] == 0)).sum())
    other = int(((fs["delivery_time_min"] == 0) & (fs["is_delivery_channel"] == 1)).sum())
    _add("CS-zerotime", "Consistency", "delivery_time_min is 0 only on non-delivery channels",
         "INFO" if other == 0 else "WARN", other,
         f"{zero:,} Walk-in/Pickup lines carry 0 by design; {other} delivery-channel lines are 0")

    # ---------------- consistency: price drift ---------------------------
    revised = int((fs["price_source"] == "Revised Price").sum())
    _add("CS-price", "Consistency", "fact unit_price equals Dim_Product list price", "WARN", revised,
         f"{revised:,} lines ({fs.loc[fs['price_source'] == 'Revised Price', 'product_id'].nunique()} products) "
         "transacted at a revised price; revenue uses the fact price")

    # ---------------- reconciliation: inventory --------------------------
    inv_sales = (fs.groupby([fs["order_date"].dt.to_period("M"), "branch_id", "product_id"])["quantity"]
                 .sum().rename("sales_qty").reset_index()
                 .rename(columns={"order_date": "month"}))
    inv = fi.assign(month=fi["snapshot_month"].dt.to_period("M"))
    recon = inv.merge(inv_sales, on=["month", "branch_id", "product_id"], how="left").fillna({"sales_qty": 0})
    gap = (recon["sold_qty"] - recon["sales_qty"]).abs()
    big = int((gap > 10).sum())
    _add("RC-inv", "Reconciliation", "Fact_Inventory.sold_qty ties to sales quantity", "WARN", big,
         f"correlation {recon['sold_qty'].corr(recon['sales_qty']):.3f}, mean gap {gap.mean():.1f} units, "
         f"{big:,} of {len(recon):,} branch-product-months off by more than 10 units")

    # ---------------- reconciliation: branch operations ------------------
    ops = f["Fact_Branch_Operations"]
    ops_day = ops.groupby(["branch_id", "date"])["orders_handled"].sum().rename("ops_orders").reset_index()
    sales_day = (fs.groupby(["branch_id", "order_date"])["order_id"].nunique()
                 .rename("sales_orders").reset_index().rename(columns={"order_date": "date"}))
    both = ops_day.merge(sales_day, on=["branch_id", "date"], how="left").fillna(0)
    ratio = both["ops_orders"].mean() / max(both["sales_orders"].mean(), 0.01)
    _add("RC-ops", "Reconciliation", "Fact_Branch_Operations.orders_handled matches sales volume",
         "WARN", int(len(both)),
         f"mean {both['ops_orders'].mean():.0f} handled vs {both['sales_orders'].mean():.2f} recorded orders "
         f"per branch-day ({ratio:.0f}x), correlation {both['ops_orders'].corr(both['sales_orders']):.3f}; "
         "the two datasets are independent")

    # ---------------- consistency: promotions window ---------------------
    outside = int((fp["is_in_window"] == 0).sum())
    _add("CS-promo", "Consistency", "promotion rows fall inside the promotion's own dates", "WARN", outside,
         f"{outside:,} of {len(fp):,} rows ({outside/len(fp)*100:.0f}%) are outside their promotion window; "
         "is_in_window flags them for time-aware analysis")

    # ---------------- consistency: customer activity ---------------------
    dc = f["Dim_Customer"]
    inactive = int((dc["is_active"] == 0).sum())
    _add("CS-cust", "Completeness", "every customer in the dimension has at least one order", "INFO", inactive,
         f"{inactive} customers have no sales lines; is_active flags them so the "
         "denominator of average orders per customer is explicit")

    # ---------------- consistency: weekend flag --------------------------
    dday = dd
    diff_weekend = int((dday["is_weekend_source"] != dday["is_weekend_eg"]).sum())
    _add("CS-weekend", "Consistency", "weekend flag matches Egypt's Friday/Saturday weekend", "WARN",
         diff_weekend,
         f"{diff_weekend} days differ: the source flags Fri/Sat/Sun, is_weekend_eg keeps Fri/Sat")

    # ---------------- completeness: delivery coverage --------------------
    delivery_orders = set(fs.loc[fs["is_delivery_channel"] == 1, "order_id"])
    covered = delivery_orders & set(fd["order_id"])
    missing = len(delivery_orders) - len(covered)
    _add("CP-deliv", "Completeness", "every delivery-channel order has a Fact_Delivery row", "WARN", missing,
         f"{len(covered):,} of {len(delivery_orders):,} delivery-channel orders covered")

    # ---------------- write results --------------------------------------
    df = pd.DataFrame(RESULTS)
    df.to_csv(QUALITY_DIR / "data_quality_checks.csv", index=False)

    counts = df["status"].value_counts().to_dict()
    crit = int((df["status"] == "FAIL").sum())
    lines = [
        "# Data Quality Checks",
        "",
        f"Generated: {stamp()}  ",
        "Produced by: `src/validate_data.py`",
        "",
        f"Checks run: **{len(df)}** — PASS {counts.get('PASS', 0)}, "
        f"WARN {counts.get('WARN', 0)}, INFO {counts.get('INFO', 0)}, FAIL {counts.get('FAIL', 0)}.",
        "",
        "A WARN is a real inconsistency in the source that the analysis handles by an "
        "explicit rule. It is not hidden and it is not deleted. A FAIL is a structural "
        "break and stops the pipeline.",
        "",
        "| # | Check | Area | Severity | Status | Failing rows | Detail |",
        "|---:|---|---|---|---|---:|---|",
    ]
    for i, r in df.iterrows():
        lines.append(f"| {i+1} | {r['check']} | {r['area']} | {r['severity']} | {r['status']} | "
                     f"{r['failing_rows']:,} | {r['detail']} |")
    (QUALITY_DIR / "data_quality_checks.md").write_text("\n".join(lines), encoding="utf-8")

    summary = {"total_checks": int(len(df)), "counts": {k: int(v) for k, v in counts.items()},
               "critical_failures": crit,
               "warnings": df.loc[df["status"] == "WARN", "check"].tolist(),
               "info": df.loc[df["status"] == "INFO", "check"].tolist()}
    (QUALITY_DIR / "validation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    log.info("Validation: %d checks | PASS %d | WARN %d | INFO %d | FAIL %d",
             len(df), counts.get("PASS", 0), counts.get("WARN", 0), counts.get("INFO", 0), crit)
    for r in RESULTS:
        if r["status"] in ("WARN", "FAIL"):
            log.warning("  [%s] %s — %s", r["status"], r["check"], r["detail"])
    return df


if __name__ == "__main__":
    result = validate()
    print(result[["check", "status", "failing_rows"]].to_string(index=False))
    raise SystemExit(1 if (result["status"] == "FAIL").any() else 0)
