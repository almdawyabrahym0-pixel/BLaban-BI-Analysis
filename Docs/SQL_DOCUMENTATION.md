# SQL Documentation

Target: **SQL Server 2019 or later** (compatibility level 150+). Run the scripts in order.

**Not in this repository.** The pipeline modules under `src/` and the seven SQL Server scripts (`01_database.sql` … `07_rls.sql`) are described in this document but are not committed. What the repository does contain: the 14 model-ready CSVs with their manifest in `Data/`, the Power BI project in `PowerBI/`, the Streamlit app in `App/`, and this documentation.

| Script | Purpose |
|---|---|
| `01_database.sql` | Creates `BLabanAnalytics`, schemas `staging` and `dw`, and a logging procedure |
| `02_staging.sql` | 14 staging tables (all `NVARCHAR`) plus `BULK INSERT` for the CSVs |
| `03_dimensions.sql` | 8 dimension tables + `RLS_UserAccess`, typed, keyed and loaded |
| `04_facts.sql` | 5 fact tables with foreign keys and unique constraints, loaded |
| `05_views.sql` | 11 analytical views |
| `06_indexes.sql` | Columnstore on every fact, narrow rowstore indexes, statistics |
| `07_rls.sql` | Filter predicate, security policy, users, verification |

## Why two schemas

`staging` holds exactly what the CSV contains, every column `NVARCHAR`. If a value cannot be cast,
the load does not fail: `TRY_CAST` turns it into `NULL` in `dw` where it is visible. Nothing is lost
and nothing is silently repaired.

## Load order

Dimensions before facts, because facts carry foreign keys. `Dim_Employee` depends on `Dim_Branch`,
so it loads after it.

## Views

| View | Answers |
|---|---|
| `vw_Executive_KPI` | monthly revenue, profit, margin, orders, AOV |
| `vw_Sales_Performance` | sales by month, region, branch, category, channel, payment |
| `vw_Product_Performance` | product revenue, rank, contribution, margin |
| `vw_Branch_Performance` | branch rank, share, margin, revenue per customer |
| `vw_Customer_Insights` | one row per customer with orders, revenue, repeat flag |
| `vw_Delivery_Performance` | on-time rate, prep, transit, rating |
| `vw_Inventory_Health` | stock, waste, turnover, low-stock flag |
| `vw_Promotion_Analysis` | impressions, redemptions, redemption rate |
| `vw_Workforce_Operations` | orders, hours, complaints by employee, role, shift |
| `vw_RLS_BranchMap` | which branches each user resolves to |
| `vw_KPI_Snapshot` | one row of headline totals, used by the QA script |

Every revenue view filters `Is_Revenue_Line = 1`. The definition of revenue exists once.

## Indexing

Clustered columnstore on `Fact_Sales`, `Fact_Delivery`, `Fact_Inventory` and `Fact_Promotions`
(analytical scans), with narrow nonclustered indexes on the columns the report filters by
(`Date_Key`, `Product_ID`, `Branch_ID`, `Customer_ID`, `Channel`).

## Row-level security

One predicate function, `dw.fn_BranchFilter`, driven by `dw.RLS_UserAccess`:

- `All Branches` → every branch
- `Region` → branches in that region
- `Branch` → that branch only

The policy covers all five facts and `Dim_Branch`. Adding a user is an `INSERT`, not a new role.

## Verification queries

```sql
SELECT * FROM dw.vw_KPI_Snapshot;              -- must equal the Python totals
SELECT * FROM dw.vw_RLS_BranchMap;             -- one row per user per visible branch
SELECT COUNT(*) FROM dw.Fact_Sales WHERE Is_Revenue_Line = 1;   -- 73,147
```

Expected snapshot: net sales **9,395,719.10**, gross profit **5,231,685.10**,
margin **55.68%**, completed orders **36,937**.

## Not executed here

No SQL Server instance was available in the build environment, so these scripts were reviewed and
their identifiers checked against the exported CSV headers rather than executed. `QA_REPORT.md`
records this honestly. Run `01`–`07` in order and compare the verification queries above.
