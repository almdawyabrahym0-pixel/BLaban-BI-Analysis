<div align="center">

<img src="assets/hero.svg" alt="B.Laban business intelligence banner: EGP 9.40m net sales, 55.7% gross margin, 40,000 orders, 30 branches" width="100%">

# B.Laban · Business Intelligence & Data Analytics

**One year of dessert-retail data, taken from a raw workbook to a star schema, a Power BI report and a running app.**

[![Rows](https://img.shields.io/badge/rows-131%2C742-f59e0b?style=flat-square)](Data/_manifest.csv)
[![Tables](https://img.shields.io/badge/tables-14-0f172a?style=flat-square)](Data/)
[![Net sales](https://img.shields.io/badge/net%20sales-EGP%209.40m-f59e0b?style=flat-square)](#sales-where-the-money-is)
[![Gross margin](https://img.shields.io/badge/gross%20margin-55.68%25-0f172a?style=flat-square)](#sales-where-the-money-is)
[![Pages](https://img.shields.io/badge/report%20pages-4-f59e0b?style=flat-square)](PowerBI/)
[![App](https://img.shields.io/badge/app-Streamlit-0f172a?style=flat-square)](App/app.py)

[The short version](#the-short-version) · [The data](#the-data) · [Sales](#sales-where-the-money-is) · [Channels](#channels-and-branches) · [Delivery](#delivery-on-time-is-not-the-same-as-on-target) · [Inventory](#inventory-where-food-goes-missing) · [Promotions](#promotions-that-do-not-move) · [The report](#the-report-and-the-app) · [What this does not claim](#what-this-does-not-claim)

</div>

---

## The short version

- **EGP 9,395,719** of net sales across **73,147 revenue lines** on **40,000 orders**, at a **55.68%** gross margin. A further **EGP 992,428 (9.55%)** sits on cancelled and refunded lines and is excluded from every headline figure by rule.
- **Qashtota is 36.5% of revenue** and Koshari another 26.1%. Rice Pudding is the margin winner at **61.71%** on 8.3% of revenue; the whole six-category spread is only **9.8 points**.
- **87.75% of delivery orders arrive on time, but just 39.23% land inside a 45-minute target.** On-time barely moves with distance (87% → 88%); the SLA flag collapses from **63% to 10%**. Two different questions, two different answers.
- **Discounting does not buy redemption.** Across 15.2 million impressions the rate sits at **6.90%–7.07%** whether the discount is 7% or 15%.
- **Waste is 7.71% of units moved** and almost identical in every category (7.33%–7.89%), which points at process, not at one product.

> Every figure on this page was recomputed from `Data/*.csv` before it was written down. Nothing here is copied from a slide.

---

## The data

Fourteen CSVs, one grain each, plus a manifest that records the row count, column count, byte size and SHA-256 of every export. The manifest is the contract: if a table changes, its hash changes.

| Table | Rows | Grain |
|---|---:|---|
| `Fact_Sales` | 80,830 | one order line |
| `Fact_Delivery` | 18,252 | one delivery order |
| `Fact_Inventory` | 14,400 | branch × product × day |
| `Fact_Promotions` | 5,760 | campaign × branch × day |
| `Fact_Branch_Operations` | 1,800 | branch × day |
| `Dim_Customer` | 10,000 | one customer |
| `Dim_Date` | 365 | one day |
| `Dim_Employee` | 240 | one employee |
| `Dim_Product` | 40 | one product |
| `Dim_Branch` | 30 | one branch |
| `Dim_Promotion` | 8 | one campaign |
| `Dim_Channel` | 5 | one sales channel |
| `Dim_Payment` | 4 | one payment method |
| `RLS_UserAccess` | 8 | one report user and their scope |

**The dataset is synthetic.** Product and category names follow B.Laban's publicly visible menu; transactions, costs, customers and operational fields were generated for this project. No figure here describes B.Laban's actual trading, and the repo says so in the app, the documents and this README.

---

## Sales: where the money is

<img src="assets/revenue-by-category.png" alt="Bar chart of net sales by product category, Qashtota at EGP 3.43m down to Crepes at EGP 0.35m" width="100%">

Six categories carry **EGP 9.40m**. Two of them, Qashtota and Koshari, carry **62.6%** of it. The other four together are smaller than Qashtota and Koshari combined, and Crepes at **EGP 350,185 (3.7%)** is small enough to be a deliberate loss leader or a menu problem, and the data cannot tell you which.

<img src="assets/margin-by-category.png" alt="Bar chart of gross margin by category from 51.9% to 61.7%" width="100%">

The margin spread is **9.8 points**, from Bambouza at **51.88%** to Rice Pudding at **61.71%**. That is narrower than most menus and it means there is no category to cut and no category to push on margin alone. Rice Pudding is the best-margin line and only 8.3% of revenue, which is the one pricing question worth asking.

<img src="assets/monthly-revenue.png" alt="Line chart of monthly net sales from February to December, flat between EGP 0.74m and 0.82m" width="100%">

Twelve months sit between **EGP 739,449** and **EGP 815,963**, a 10% spread on a zero baseline, with orders holding at 2,916 to 3,183 a month. **This line is flat by construction**: the generator drew demand from one distribution for the whole year. It is not evidence of seasonality, and no seasonal claim is made anywhere in this project.

**Discounting is small.** EGP 234,582 against EGP 9,630,301 of gross value, **2.44%**. Price came from the list on 69,116 lines and from a revised price on 4,031.

---

## Channels and branches

<img src="assets/channel-mix.png" alt="Horizontal bar chart of net sales by channel: walk-in 42.7%, delivery 27.4%, pickup 12.0%, website and app 9.9%, call centre 7.9%" width="100%">

Walk-in is **42.7%** of revenue at **EGP 4,014,725**. Delivery is **27.4%** at **EGP 2,577,775**, and the two digital channels together, website/app plus call centre, are **17.8%**. So this is still a counter business with a delivery arm, not a delivery business with a counter.

<img src="assets/branch-spread.png" alt="Chart of net sales across 30 branches, Nasr City at EGP 394,521 down to Aswan at EGP 238,449" width="100%">

Thirty branches, top to bottom **1.65×** apart: **Nasr City at EGP 394,521**, **Aswan at EGP 238,449**. Region margin is **55.7% everywhere**, Cairo the largest region at **EGP 2,163,368** and Red Sea the smallest at **EGP 678,301**. Revenue moves with the branch; margin does not.

---

## Delivery: on time is not the same as on target

<img src="assets/delivery-reliability.png" alt="Grouped bar chart by distance band showing on-time flat near 88% while within-SLA falls from 63% to 10%" width="100%">

18,252 delivery orders, mean total time **48.1 minutes**. **87.75%** arrive on time by status. Only **39.23%** land inside a 45-minute target. Those two numbers are both true and they answer different questions, which is why the report shows them side by side instead of choosing one.

| Distance | Orders | On time | Within SLA | Mean total time |
|---|---:|---:|---:|---:|
| 0–2 km | 1,973 | 87.5% | 63.3% | 42 min |
| 2–4 km | 5,573 | 88.0% | 49.3% | 46 min |
| 4–6 km | 6,745 | 87.7% | 35.0% | 49 min |
| 6–8 km | 3,260 | 87.7% | 22.0% | 52 min |
| 8–10 km | 651 | 87.9% | 12.3% | 55 min |
| 10 km + | 50 | 88.0% | 10.0% | 58 min |

On-time is flat at 87–88% across every distance band while the SLA flag falls from 63% to 10%. The 10 km + band is thin, 50 orders, so read its 10% as a direction and not a rate; the fall from 63% to 22% across the first four bands rests on 17,551 orders. Distance and time correlate at **r = 0.362**. A flat on-time rate on a rising time curve reads as a per-zone promise rather than one fixed target; the data records the flags, not the promise, so that stays a reading and not a finding.

<img src="assets/rating-vs-speed.png" alt="Bar chart of mean customer rating by delivery speed band, 4.33 for fast down to 4.07 for very slow" width="100%">

Ratings barely notice. Fast **4.33**, normal **4.32**, slow **4.21**, very slow **4.07**, and the correlation between rating and total time is **−0.131**. Waiting longer costs a little satisfaction, not much, and ratings are a weak instrument for delivery quality.

Partner split is even: **B.Laban 87.7%** on 6,041 orders, **Partner A 87.9%** on 6,136, **Partner B 87.6%** on 6,075. 1,325 orders were late, 722 cancelled and 188 failed.

---

## Inventory: where food goes missing

<img src="assets/waste-by-category.png" alt="Bar chart of waste as a share of units moved by category, all between 7.3% and 7.9%" width="100%">

**65,716 units wasted** against 787,002 units sold, **7.71%** of the 852,718 units that moved. Every category sits between **7.33%** and **7.89%**. When a rate is that even across products with very different shelf lives, the cause is a process that applies to all of them: prep quantity, closing routines, or how waste gets recorded. It is not a Bambouza problem.

Closing stock is valued at **EGP 67,831,665**. Stock status is Healthy on 14,167 rows, Low on 229 and Critical on 4, so the stock signal is quiet while the waste signal is loud. That is worth noticing: a healthy stock file can hide a wasteful kitchen.

---

## Promotions that do not move

<img src="assets/promo-redemption.png" alt="Line chart of redemption rate against discount depth, flat between 6.90% and 7.07%" width="100%">

**15,183,495 impressions, 1,055,581 redemptions, 6.95%.** By discount depth: 7% → **6.95%**, 8% → **6.93%**, 10% → **7.07%**, 12% → **6.97%**, 15% → **6.90%**. Doubling the discount from 7% to 15% moves redemption by **−0.05 points**, and the expected uplift sits at a flat 0.17–0.18 across every campaign.

In this dataset deeper discounts cost margin and buy no extra redemption. That is a property of the generated data, and it is reported as a finding about the data, not as advice about B.Laban's real promotions.

---

## The report and the app

<div align="center">
<img src="Images/dashboard_overview.png" alt="Power BI dashboard overview: KPI cards and a monthly revenue line" width="100%">
</div>

The Power BI project is committed as a **PBIP report definition**: four pages (**Sales & Products**, **Customer & Delivery**, **Inventory & Promotions**, **Workforce Operations**) and 131 visual objects, navigation and layout shapes included. The semantic model is not in the repository; the PBIP note in `PowerBI/BACKUP_NOTE.md` says where it lives.

<div align="center">
<img src="Images/web_overview.png" alt="Streamlit app overview page with KPI tiles and charts" width="100%">
</div>

`App/app.py` is a **608-line Streamlit app** with seven sections: Sales analysis, Product analysis, Branch performance, Customer analysis, Delivery performance, Inventory & promotions, and Workforce operations. It reads the same CSVs, so the app and the report cannot disagree.

<div align="center">
<img src="Images/web_detail.png" alt="Streamlit app detail view with filters and a breakdown table" width="100%">
</div>

---

## What this does not claim

Being explicit about this is part of the work, not a disclaimer bolted on.

- **The data is synthetic.** No figure here is a statement about B.Laban's real revenue, costs, customers or operations. It is a dataset built to exercise a full analytics stack.
- **No profit, ROI or payback claim.** Gross profit is sales minus cost of goods sold. It excludes rent, labour, delivery fees, marketing and everything else that turns gross into net.
- **No seasonality.** The monthly line is flat by construction, as the generator drew it. Any month-over-month movement here is noise, and no holiday, Ramadan or summer effect is claimed.
- **The promotions finding is about the dataset.** A flat 6.95% redemption at every discount depth is how this data was generated. It is not evidence that discounts do not work in real retail.
- **Power BI was validated as files, not in Desktop.** Power BI Desktop and SQL Server were not available where this was built, so the PBIP was checked structurally and the SQL was reviewed but not executed against a server. Nothing here claims a successful server run.
- **The SQL scripts, the `.dax` measure files and the ETL pipeline are documented, not committed.** `Docs/SQL_DOCUMENTATION.md` and `Docs/KPI_CATALOG.md` describe 7 scripts and 80 measures in full, and `Docs/ETL_DOCUMENTATION.md` describes the `src/` pipeline module by module; none of those files are in this repository. What is here: the 14 model-ready CSVs with their manifest, the PBIP, the Streamlit app and the documentation.
- **On-time and within-SLA are different rules.** Neither is "the" delivery performance. Both are shown, with their denominators stated.
- **`Fact_Sales` includes non-revenue lines.** Headline figures use `is_revenue_line == 1` only. The all-lines total (EGP 10,388,147) appears once, to size the exclusion, and never as revenue.

---

## How the numbers were checked

- **109 automated checks** run over the exported tables and are logged in `Docs/DATA_QUALITY_CHECKS.md`: key uniqueness, referential integrity, sign rules, date ranges, status codes, revenue-line reconciliation.
- **`Data/_manifest.csv`** records rows, columns, bytes and SHA-256 for all 14 tables. 131,742 rows in total.
- **Every chart in this README is generated from the committed CSVs**, not drawn by hand, and every number in the prose was recomputed from those files before it was written.
- **One reconciliation runs through the whole project:** all-lines net value minus cancelled and refunded value equals the revenue figure, to the pound. EGP 10,388,147 − EGP 992,428 = **EGP 9,395,719**.

---

## Repository layout

```
Data/         14 model-ready CSVs + _manifest.csv (rows, columns, bytes, SHA-256)
App/          app.py, the Streamlit application, plus wordmark assets
PowerBI/      BLaban.Report, the PBIP report definition (4 pages, 131 visuals)
Docs/         16 documents + ARCHITECTURE.svg
Images/       dashboard and app renders used above
assets/       hero.svg and the nine charts in this README
```

| Document | What it covers |
|---|---|
| [`Docs/PROJECT_OVERVIEW.md`](Docs/PROJECT_OVERVIEW.md) | The project in one page |
| [`Docs/ARCHITECTURE.svg`](Docs/ARCHITECTURE.svg) | Source → ETL → model → report → app |
| [`Docs/DATA_SOURCE.md`](Docs/DATA_SOURCE.md) | Where the data came from and what it cannot support |
| [`Docs/DATA_DICTIONARY.md`](Docs/DATA_DICTIONARY.md) | Every table and column |
| [`Docs/DATA_MODEL_DOCUMENTATION.md`](Docs/DATA_MODEL_DOCUMENTATION.md) | Star schema, keys, relationships |
| [`Docs/ETL_DOCUMENTATION.md`](Docs/ETL_DOCUMENTATION.md) | Cleaning rules, typed casting, exclusions |
| [`Docs/DATA_QUALITY_CHECKS.md`](Docs/DATA_QUALITY_CHECKS.md) | The 109 checks and their results |
| [`Docs/KPI_CATALOG.md`](Docs/KPI_CATALOG.md) | 80 measures, their unit and their assumption |
| [`Docs/SQL_DOCUMENTATION.md`](Docs/SQL_DOCUMENTATION.md) | The 7-script SQL Server layer |
| [`Docs/POWER_BI_DOCUMENTATION.md`](Docs/POWER_BI_DOCUMENTATION.md) | Model, pages, theme, RLS |
| [`Docs/QA_REPORT.md`](Docs/QA_REPORT.md) | What was tested and what was found |
| [`Docs/RUNBOOK.md`](Docs/RUNBOOK.md) | How to run it, in order |
| [`Docs/INSTALLATION_GUIDE.md`](Docs/INSTALLATION_GUIDE.md) | Environment and versions |
| [`Docs/TROUBLESHOOTING.md`](Docs/TROUBLESHOOTING.md) | Known failure modes |
| [`Docs/CODE_REVIEW.md`](Docs/CODE_REVIEW.md) | Review notes on the code |
| [`Docs/README.md`](Docs/README.md) | The document set as a package |

---

<div align="center">

**Ibrahim Al-Maadawi** · DA.HEMA

[Portfolio](https://almdawyabrahym0-pixel.github.io/Portfolio/) · [GitHub](https://github.com/almdawyabrahym0-pixel)

<sub>Synthetic data. Real pipeline, real checks, real numbers about the data itself.</sub>

</div>
