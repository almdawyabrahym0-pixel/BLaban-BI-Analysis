"""Build index.html for the B.Laban executive dashboard.

Reads the cleaned star-schema CSVs in Data/, aggregates them into small
pre-computed cubes and injects the result into Scripts/template.html. Only
aggregates are embedded, never the 80,830 sales lines, so the page stays a
single static file that GitHub Pages can serve.

    python Scripts/build_dashboard.py
    python Scripts/build_dashboard.py --data Data --out index.html

Every figure is measured on revenue lines only (is_revenue_line = 1), which is
the same rule the Power BI model uses: cancelled and refunded orders are held
out of net sales, gross profit and units.

Four cubes are built, one per block of the page:

  master    quarter x region x channel   KPI cards, and the channel chart
  monthly   month x quarter x region x channel   monthly net sales line
  category  category x quarter x region x channel   category donut
  region    quarter x channel x region   region bars and the region scorecard

The region and channel blocks deliberately keep every region and every channel
so the shape of the whole business stays visible while one of them is filtered:
the selected one is highlighted instead of the others disappearing.
"""
from __future__ import annotations

import argparse
import json
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "index.html"
TEMPLATE = ROOT / "Scripts" / "template.html"

SALES_COLS = ["order_id", "branch_id", "product_id", "channel", "quantity",
              "net_sales", "gross_profit", "is_revenue_line", "date_key"]
QUARTERS = ["Q1", "Q2", "Q3", "Q4"]
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]
MONTH_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep",
               "Oct", "Nov", "Dec"]


def load(data: pathlib.Path) -> pd.DataFrame:
    """Revenue lines joined to the product category, the branch region and the date."""
    f = pd.read_csv(data / "fact_sales.csv", usecols=SALES_COLS)
    f = f[f["is_revenue_line"] == 1].copy()
    prod = pd.read_csv(data / "dim_product.csv", usecols=["product_id", "category"])
    branch = pd.read_csv(data / "dim_branch.csv", usecols=["branch_id", "region"])
    date = pd.read_csv(data / "dim_date.csv",
                       usecols=["date_key", "quarter_label", "month_number", "month_name"])
    f = f.merge(prod, on="product_id", how="left")
    f = f.merge(branch, on="branch_id", how="left")
    f = f.merge(date, on="date_key", how="left")
    if f["category"].isna().any() or f["region"].isna().any():
        raise SystemExit("a sales line did not resolve to a product category or a branch region")
    return f


def order_by_net(df: pd.DataFrame, col: str) -> list[str]:
    return list(df.groupby(col)["net_sales"].sum().sort_values(ascending=False).index)


def code(values: pd.Series, order: list[str]) -> pd.Series:
    pos = {v: i for i, v in enumerate(order)}
    return values.map(pos).astype("int64")


def rows(df: pd.DataFrame, dims: list[str], money: tuple[str, ...]) -> list[list]:
    """Aggregate to a list of [dim codes..., metric values...] rows."""
    agg = {m: (m, "sum") for m in money}
    agg["orders"] = ("order_id", "nunique")
    agg["units"] = ("quantity", "sum")
    g = df.groupby(dims, observed=True, sort=True).agg(**agg).reset_index()
    out = []
    for rec in g.itertuples(index=False):
        head = [int(x) for x in rec[:len(dims)]]
        net, gp = round(float(rec.net_sales), 2), round(float(rec.gross_profit), 2)
        out.append(head + [net, gp, int(rec.units), int(rec.orders)])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "Data"),
                    help="folder holding the cleaned star-schema CSVs")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()

    df = load(pathlib.Path(args.data))

    regions = order_by_net(df, "region")
    channels = order_by_net(df, "channel")
    categories = order_by_net(df, "category")
    months = list(range(1, 13))

    df["q"] = code(df["quarter_label"], QUARTERS)
    df["r"] = code(df["region"], regions)
    df["c"] = code(df["channel"], channels)
    df["k"] = code(df["category"], categories)
    df["m"] = df["month_number"].astype("int64") - 1

    master = rows(df, ["q", "r", "c"], ("net_sales", "gross_profit"))
    monthly = [[int(r[0]), int(r[1]), int(r[2]), int(r[3]), round(float(r[4]), 2)]
               for r in df.groupby(["m", "q", "r", "c"], observed=True)["net_sales"]
               .sum().reset_index().itertuples(index=False)]
    category = [[int(r[0]), int(r[1]), int(r[2]), int(r[3]), round(float(r[4]), 2)]
                for r in df.groupby(["k", "q", "r", "c"], observed=True)["net_sales"]
                .sum().reset_index().itertuples(index=False)]
    region = rows(df, ["q", "c", "r"], ("net_sales", "gross_profit"))

    net = float(df["net_sales"].sum())
    gp = float(df["gross_profit"].sum())
    orders_all = int(pd.read_csv(pathlib.Path(args.data) / "fact_sales.csv",
                                 usecols=["order_id"])["order_id"].nunique())
    meta = {
        "net_sales": round(net, 2),
        "gross_profit": round(gp, 2),
        "gross_margin": round(gp / net * 100, 2),
        "completed_orders": int(df["order_id"].nunique()),
        "units": int(df["quantity"].sum()),
        "aov": round(net / df["order_id"].nunique(), 2),
        "lines": int(len(df)),
        "orders_in_extract": orders_all,
        "branches": int(df["branch_id"].nunique()),
        "products": int(df["product_id"].nunique()),
        "regions": len(regions),
        "channels": len(channels),
        "categories": len(categories),
        "date_first": str(pd.read_csv(pathlib.Path(args.data) / "fact_sales.csv",
                                      usecols=["order_date"])["order_date"].min()),
        "date_last": str(pd.read_csv(pathlib.Path(args.data) / "fact_sales.csv",
                                     usecols=["order_date"])["order_date"].max()),
    }

    payload = {
        "meta": meta,
        "dims": {
            "quarters": QUARTERS,
            "regions": regions,
            "channels": channels,
            "categories": categories,
            "months": [{"m": MONTH_SHORT[i - 1], "label": MONTH_NAMES[i - 1]} for i in months],
        },
        "master": master,
        "monthly": monthly,
        "category": category,
        "region": region,
    }

    blob = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    html = TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", blob)
    out = pathlib.Path(args.out)
    out.write_text(html, encoding="utf-8")

    cells = len(master) + len(monthly) + len(category) + len(region)
    print(f"wrote {out} ({len(html):,} bytes, {cells:,} cube rows, payload {len(blob):,})")
    print(f"  {meta['lines']:,} revenue lines on {meta['completed_orders']:,} completed orders, "
          f"{meta['date_first']} to {meta['date_last']}")
    print(f"  checks: net sales EGP {net:,.2f}  gross profit EGP {gp:,.2f}  "
          f"margin {meta['gross_margin']:.2f}%  AOV EGP {meta['aov']:,.2f}")
    for name, cube, col in (("master", master, 3), ("monthly", monthly, 4),
                            ("category", category, 4), ("region", region, 3)):
        total = sum(r[col] for r in cube)
        flag = "ok" if abs(total - net) < 0.01 else "MISMATCH"
        print(f"  {name} cube sums to {total:,.2f} ({flag} against net sales)")


if __name__ == "__main__":
    main()
