# Data Quality Report

Produced by `src/validate_data.py` (the validation script is not included in this repository). **109 checks**, of which
100 passed, 7 returned warnings,
2 are recorded notes and **0 failed**.
A warning is a real inconsistency in the source that the analysis handles by an explicit rule.
Nothing was deleted to make the data look cleaner: the only rows removed anywhere were exact
duplicates, and there were none.

Full check-by-check output: `data/quality_reports/data_quality_checks.md` and
`data_quality_checks.csv`.

## 1. Structure — all clean

- 14 primary keys unique across 131,742 rows.
- 22 foreign-key relationships resolve with zero orphans.
- Zero null cells in every data sheet.
- Every arithmetic identity holds line by line: `net_sales = quantity × unit_price − discount`,
  `gross_profit = net_sales − cogs`, `cogs = quantity × unit_cost`,
  `closing_stock = opening + received − sold − waste`,
  `total_delivery_time = prep + delivery`.

## 2. Warnings, and what each one means

### W1 — Order status is stored per line
**2,489 orders** mix `Completed` with `Cancelled` or `Refunded` lines.
*Handled:* `order_status_final` derived — an order is completed only when every line is.
The line status is preserved beside it, so nothing is overwritten.

### W2 — Cancelled and refunded value is not revenue
**992,428 EGP (9.55%)** of the value on all lines belongs to
orders that never completed (2,311 cancelled, 752 refunded).
*Handled:* `is_revenue_line`; every revenue measure filters on it. Without the rule, net sales would
read 10,388,147 instead of 9,395,719.

### W3 — Two fact tables hold the same delivery measures
`Fact_Delivery` carries its own prep time, transit time and rating, and they disagree with
`Fact_Sales` on **16,580 of 18,252 orders**.
*Handled:* both kept; delivery KPIs read `Fact_Delivery`, line-level rating reads `Fact_Sales`,
and no visual mixes them.

### W4 — Delivery status disagrees with order status
**2,156** delivery rows contradict the order's sales status (for example 677 orders marked
`Delivered` whose sales lines are `Cancelled`).
*Handled:* documented; the delivery page reports delivery status, the sales page reports order
status, and the QA report records the discrepancy.

### W5 — Inventory does not reconcile to sales
`Fact_Inventory.sold_qty` correlates with sales quantity at **−0.03**, with a mean gap of 47 units
per branch-product-month (13,747 of 14,400 rows off by more than 10 units).
*Handled:* inventory is treated as an independent monthly snapshot. Stock and sell-through are
reported side by side, never as one derived from the other.

### W6 — Operations volume is not sales volume
`Fact_Branch_Operations` averages **97 orders handled per employee-day** against 3.69 recorded
orders per branch-day in sales — about **26×** — with a correlation of 0.15.
*Handled:* reported as its own dataset; never joined to sales as a driver.

### W7 — Price drift
**4,457 lines across 7 products** were transacted at a price different from `Dim_Product.unit_price`.
*Handled:* revenue uses the fact price (`price_source` flags the lines); the dimension keeps list
price for comparison.

### W8 — Weekend flag does not match Egypt
The workbook marks Friday, Saturday **and Sunday** as weekend; Egypt's weekend is Friday and
Saturday (**52 days differ**).
*Handled:* `is_weekend_source` kept as delivered, `is_weekend_eg` added and used in analysis.

### W9 — Delivery time of zero on non-delivery channels
**43,972 walk-in and pickup lines** carry `delivery_time_min = 0`. That is "not applicable", not
"instant".
*Handled:* delivery measures filter to delivery channels or read `Fact_Delivery`.

## 3. Notes (not problems)

- **182 customers** in the dimension never order; `is_active` flags them so the denominator of
  "average orders per customer" is explicit.
- **Promotion windows are correct**: all 5,760 rows fall inside their promotion's dates. An early
  probe suggested otherwise; that was a date-comparison bug in the probe, corrected and re-tested.

## 4. Assumptions this project had to make

| Assumption | Value | Where it is used |
|---|---|---|
| On-time delivery target | 45 minutes | `is_within_sla`, "Within 45-Minute SLA %" |
| Low-stock reorder point | 50 units | `is_low_stock`, `stock_status` |
| Critical stock level | 30 units | `stock_status = 'Critical'` |
| Egyptian weekend | Friday + Saturday | `is_weekend_eg` |
| Revenue definition | completed orders only | every revenue measure and view |
