# DAX Measure Library

Every measure in the B.Laban model, with what it calculates, its unit and the assumption behind it. Generated from the same definitions that produce the `.dax` files in `power_bi/dax/`, so the catalog cannot drift from the model.

**80 measures** in 11 folders.

| # | Measure | Table | Folder | Format | Unit | What it calculates |
|---:|---|---|---|---|---|---|
| 1 | **Net Sales** | Fact Sales | 01 Sales | `#,##0` | EGP | Revenue actually earned: quantity x price minus discount, on completed orders only. |
| 2 | **Gross Sales** | Fact Sales | 01 Sales | `#,##0` | EGP | Value before discount: quantity x unit price on completed orders. |
| 3 | **Discount Amount** | Fact Sales | 01 Sales | `#,##0` | EGP | Money given away as discount on completed orders. |
| 4 | **Discount % of Gross** | Fact Sales | 01 Sales | `0.00%` | % | Share of gross value lost to discounting. |
| 5 | **Total Sales (All Lines)** | Fact Sales | 01 Sales | `#,##0` | EGP | Every line, including cancelled and refunded ones. Used only to quantify the exclusion, never as a headline figure. |
| 6 | **Sales MTD** | Fact Sales | 01 Sales | `#,##0` | EGP | Net Sales from the first day of the visible month to the last visible date. |
| 7 | **Sales YTD** | Fact Sales | 01 Sales | `#,##0` | EGP | Net Sales from 1 January of the visible year to the last visible date. |
| 8 | **Sales Previous Month** | Fact Sales | 01 Sales | `#,##0` | EGP | Net Sales for the same day range one month earlier. |
| 9 | **Sales Growth %** | Fact Sales | 01 Sales | `0.00%` | % | Month-on-month change in Net Sales. |
| 10 | **Sales per Completed Order** | Fact Sales | 01 Sales | `#,##0.00` | EGP | Net Sales divided by completed orders; identical to Average Order Value and kept as a named alias for slicer labels. |
| 11 | **Sales Lines** | Fact Sales | 01 Sales | `#,##0` | lines | Count of revenue-bearing sales lines. |
| 12 | **Average Lines per Order** | Fact Sales | 01 Sales | `0.00` | lines/order | Basket size in product lines. |
| 13 | **Gross Profit** | Fact Sales | 02 Profit | `#,##0` | EGP | Net Sales minus cost of goods sold on completed orders. |
| 14 | **Gross Margin %** | Fact Sales | 02 Profit | `0.00%` | % | Gross Profit as a share of Net Sales. |
| 15 | **COGS** | Fact Sales | 02 Profit | `#,##0` | EGP | Cost of goods sold on completed orders. |
| 16 | **Profit Growth %** | Fact Sales | 02 Profit | `0.00%` | % | Month-on-month change in Gross Profit. |
| 17 | **Margin Points vs Company** | Fact Sales | 02 Profit | `0.00` | pp | How far the current selection's margin sits from the company margin, in points. |
| 18 | **Total Orders** | Fact Sales | 03 Orders | `#,##0` | orders | Distinct orders on any status, including cancelled and refunded. |
| 19 | **Completed Orders** | Fact Sales | 03 Orders | `#,##0` | orders | Orders whose every line is Completed. |
| 20 | **Cancelled Orders** | Fact Sales | 03 Orders | `#,##0` | orders | Orders cancelled at order level. |
| 21 | **Refunded Orders** | Fact Sales | 03 Orders | `#,##0` | orders | Orders refunded at order level. |
| 22 | **Cancellation Rate %** | Fact Sales | 03 Orders | `0.00%` | % | Share of orders that never became revenue. |
| 23 | **Average Order Value** | Fact Sales | 03 Orders | `#,##0.00` | EGP | Net Sales per completed order. |
| 24 | **Units Sold** | Fact Sales | 03 Orders | `#,##0` | units | Total product units sold on completed orders. |
| 25 | **Average Units per Order** | Fact Sales | 03 Orders | `0.00` | units/order | Units per completed order. |
| 26 | **Product Contribution %** | Dim Product | 04 Products | `0.00%` | % | This product's share of Net Sales across all products. |
| 27 | **Product Ranking** | Dim Product | 04 Products | `#,##0` | rank | Revenue rank of the product among all products (1 = highest). |
| 28 | **Top Product** | Dim Product | 04 Products | `text` | text | Name of the highest-revenue product in the current filter context. |
| 29 | **Bottom Product** | Dim Product | 04 Products | `text` | text | Name of the lowest-revenue product in the current filter context. |
| 30 | **Products Sold** | Dim Product | 04 Products | `#,##0` | products | Distinct products with at least one completed sale. |
| 31 | **Top 10 Products Share %** | Dim Product | 04 Products | `0.00%` | % | Share of Net Sales earned by the ten strongest products. |
| 32 | **Product Margin %** | Dim Product | 04 Products | `0.00%` | % | Gross margin of the product in the current context. |
| 33 | **Branch Sales** | Dim Branch | 05 Branches | `#,##0` | EGP | Net Sales for the branch in the current filter context. |
| 34 | **Branch Profit** | Dim Branch | 05 Branches | `#,##0` | EGP | Gross Profit for the branch in the current filter context. |
| 35 | **Branch Ranking** | Dim Branch | 05 Branches | `#,##0` | rank | Revenue rank of the branch among all 30 branches. |
| 36 | **Branch Share %** | Dim Branch | 05 Branches | `0.00%` | % | Branch share of total Net Sales. |
| 37 | **Branch Revenue per Customer** | Dim Branch | 05 Branches | `#,##0.00` | EGP | Net Sales per distinct buying customer at the branch. |
| 38 | **Branches Above Median Sales** | Dim Branch | 05 Branches | `#,##0` | branches | How many branches trade above the median branch. |
| 39 | **Branch Margin Spread (pp)** | Dim Branch | 05 Branches | `0.00` | pp | Gap in margin points between the best and worst branch. |
| 40 | **Total Customers** | Dim Customer | 06 Customers | `#,##0` | customers | Customers in the dimension, active or not. |
| 41 | **Active Customers** | Dim Customer | 06 Customers | `#,##0` | customers | Customers with at least one completed order. |
| 42 | **Average Orders per Customer** | Dim Customer | 06 Customers | `0.00` | orders/customer | Orders per buying customer. |
| 43 | **Revenue per Customer** | Dim Customer | 06 Customers | `#,##0.00` | EGP | Average Net Sales per buying customer. |
| 44 | **Repeat Customer %** | Dim Customer | 06 Customers | `0.00%` | % | Share of buying customers with two or more completed orders. |
| 45 | **One-Order Customer %** | Dim Customer | 06 Customers | `0.00%` | % | Share of buying customers with exactly one completed order. |
| 46 | **Customers Buying** | Dim Customer | 06 Customers | `#,##0` | customers | Distinct customers in the current filter context. |
| 47 | **Total Deliveries** | Fact Delivery | 07 Delivery | `#,##0` | orders | Delivery orders in the period. |
| 48 | **On-Time Deliveries** | Fact Delivery | 07 Delivery | `#,##0` | orders | Deliveries whose status is Delivered (not Late, Failed or Cancelled). |
| 49 | **On-Time Delivery Rate** | Fact Delivery | 07 Delivery | `0.00%` | % | Delivered as a share of all deliveries that were actually attempted. |
| 50 | **Late Deliveries** | Fact Delivery | 07 Delivery | `#,##0` | orders | Deliveries that arrived late. |
| 51 | **Failed Deliveries** | Fact Delivery | 07 Delivery | `#,##0` | orders | Deliveries that failed outright. |
| 52 | **Average Delivery Time** | Fact Delivery | 07 Delivery | `#,##0.0` | minutes | Mean minutes from order to door (prep + transit). |
| 53 | **Average Prep Time** | Fact Delivery | 07 Delivery | `#,##0.0` | minutes | Mean kitchen minutes before handover. |
| 54 | **Average Transit Time** | Fact Delivery | 07 Delivery | `#,##0.0` | minutes | Mean minutes in transit, excluding kitchen time. |
| 55 | **Within 45-Minute SLA %** | Fact Delivery | 07 Delivery | `0.00%` | % | Share of deliveries completed inside a 45-minute target. |
| 56 | **Average Delivery Rating** | Fact Delivery | 07 Delivery | `0.00` | stars (1-5) | Mean customer rating on delivery orders. |
| 57 | **Total Stock** | Fact Inventory | 08 Inventory | `#,##0` | units | Closing stock units across the visible branches and products. |
| 58 | **Stock Value** | Fact Inventory | 08 Inventory | `#,##0` | EGP | Closing stock valued at dimension unit cost. |
| 59 | **Low Stock Items** | Fact Inventory | 08 Inventory | `#,##0` | snapshots | Branch-product-months below 50 units at month end. |
| 60 | **Inventory Risk %** | Fact Inventory | 08 Inventory | `0.00%` | % | Share of stock snapshots that are low. |
| 61 | **Waste Rate %** | Fact Inventory | 08 Inventory | `0.00%` | % | Waste as a share of everything available to sell. |
| 62 | **Stock Turnover** | Fact Inventory | 08 Inventory | `0.00` | ratio | Units sold per unit left in stock in the period. |
| 63 | **Months of Stock Cover** | Fact Inventory | 08 Inventory | `0.0` | months | How many months the current closing stock would last at the period's selling rate. |
| 64 | **Promotion Impressions** | Fact Promotions | 09 Promotions | `#,##0` | impressions | Times promoted products were shown to a customer. |
| 65 | **Promotion Redemptions** | Fact Promotions | 09 Promotions | `#,##0` | redemptions | Times a promotion was used. |
| 66 | **Redemption Rate %** | Fact Promotions | 09 Promotions | `0.00%` | % | Redemptions per impression. |
| 67 | **Average Promotion Discount** | Fact Promotions | 09 Promotions | `0.00%` | % | Mean discount rate carried by the visible promotions. |
| 68 | **Expected Uplift %** | Fact Promotions | 09 Promotions | `0.00%` | % | Modelled sales uplift attached to the promotion rows. |
| 69 | **Promotion Discount Cost** | Fact Sales | 09 Promotions | `#,##0` | EGP | Discount actually given on completed lines that carried a discount. |
| 70 | **Orders Handled (Ops)** | Fact Branch Operations | 10 Workforce | `#,##0` | orders | Orders handled as recorded by the operations dataset. |
| 71 | **Orders per Staff Hour** | Fact Branch Operations | 10 Workforce | `0.00` | orders/hour | Weighted productivity: orders handled per hour worked. |
| 72 | **Average Prep Time (Ops)** | Fact Branch Operations | 10 Workforce | `0.00` | minutes | Mean kitchen prep minutes recorded by operations. |
| 73 | **Waste Rate (Ops)** | Fact Branch Operations | 10 Workforce | `0.00%` | % | Mean waste rate recorded per employee-day. |
| 74 | **Stockout Rate (Ops)** | Fact Branch Operations | 10 Workforce | `0.00%` | % | Mean stockout rate recorded per employee-day. |
| 75 | **Complaints** | Fact Branch Operations | 10 Workforce | `#,##0` | complaints | Complaints logged in the period. |
| 76 | **Complaints per 100 Orders** | Fact Branch Operations | 10 Workforce | `0.00` | per 100 orders | Complaint intensity, normalised for volume. |
| 77 | **Employees** | Dim Employee | 10 Workforce | `#,##0` | employees | Employees in the dimension. |
| 78 | **Excluded Revenue (Cancelled + Refunded)** | Fact Sales | 11 Data Quality | `#,##0` | EGP | Value on cancelled and refunded lines that is deliberately kept out of revenue. |
| 79 | **Data Quality Warnings** | Fact Sales | 11 Data Quality | `#,##0` | warnings | Number of documented source-data warnings handled by an explicit rule. |
| 80 | **Price Drift Lines** | Fact Sales | 11 Data Quality | `#,##0` | lines | Sales lines transacted at a price different from the product's list price. |

## Definitions and assumptions

### 1. Net Sales

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Revenue actually earned: quantity x price minus discount, on completed orders only.
- **Assumption:** Cancelled and refunded orders are excluded. Using the line status instead of the order status overstates revenue by 992,428 EGP (9.55%).

```dax
CALCULATE( SUM( 'Fact Sales'[Net Sales] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 2. Gross Sales

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Value before discount: quantity x unit price on completed orders.
- **Assumption:** Gross Sales - Discount Amount = Net Sales.

```dax
CALCULATE( SUM( 'Fact Sales'[Gross Sales] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 3. Discount Amount

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Money given away as discount on completed orders.
- **Assumption:** Discount is stored per line as an absolute amount, not a percentage.

```dax
CALCULATE( SUM( 'Fact Sales'[Discount Amount] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 4. Discount % of Gross

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Share of gross value lost to discounting.
- **Assumption:** A blend of promotion discounts and manual line discounts.

```dax
DIVIDE( [Discount Amount], [Gross Sales] )
```

### 5. Total Sales (All Lines)

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Every line, including cancelled and refunded ones. Used only to quantify the exclusion, never as a headline figure.
- **Assumption:** Higher than Net Sales by the excluded amount; kept for reconciliation.

```dax
SUM( 'Fact Sales'[Net Sales] )
```

### 6. Sales MTD

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Net Sales from the first day of the visible month to the last visible date.
- **Assumption:** Needs Dim Date marked as a date table with a continuous date column.

```dax
TOTALMTD( [Net Sales], 'Dim Date'[Date] )
```

### 7. Sales YTD

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Net Sales from 1 January of the visible year to the last visible date.
- **Assumption:** The dataset covers one calendar year, so YTD and annual totals coincide at 31 Dec.

```dax
TOTALYTD( [Net Sales], 'Dim Date'[Date] )
```

### 8. Sales Previous Month

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Net Sales for the same day range one month earlier.
- **Assumption:** Returns blank for January because there is no December 2024 in the dataset.

```dax
CALCULATE( [Net Sales], DATEADD( 'Dim Date'[Date], -1, MONTH ) )
```

### 9. Sales Growth %

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Month-on-month change in Net Sales.
- **Assumption:** Blank in January. The data is synthetic and deliberately flat, so growth stays inside a narrow band all year.

```dax
VAR Current = [Net Sales]
VAR Previous = [Sales Previous Month]
RETURN DIVIDE( Current - Previous, Previous )
```

### 10. Sales per Completed Order

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** EGP  ·  **Format:** `#,##0.00`
- **What it does:** Net Sales divided by completed orders; identical to Average Order Value and kept as a named alias for slicer labels.
- **Assumption:** Order level, not line level.

```dax
DIVIDE( [Net Sales], [Completed Orders] )
```

### 11. Sales Lines

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** lines  ·  **Format:** `#,##0`
- **What it does:** Count of revenue-bearing sales lines.
- **Assumption:** Line grain: one product in one order.

```dax
CALCULATE( COUNTROWS( 'Fact Sales' ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 12. Average Lines per Order

- **Table:** Fact Sales  ·  **Folder:** 01 Sales  ·  **Unit:** lines/order  ·  **Format:** `0.00`
- **What it does:** Basket size in product lines.
- **Assumption:** Uses completed orders only.

```dax
DIVIDE( [Sales Lines], [Completed Orders] )
```

### 13. Gross Profit

- **Table:** Fact Sales  ·  **Folder:** 02 Profit  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Net Sales minus cost of goods sold on completed orders.
- **Assumption:** COGS is quantity x Dim Product[Unit Cost] and is validated line by line.

```dax
CALCULATE( SUM( 'Fact Sales'[Gross Profit] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 14. Gross Margin %

- **Table:** Fact Sales  ·  **Folder:** 02 Profit  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Gross Profit as a share of Net Sales.
- **Assumption:** Blank when Net Sales is zero; never returns an error.

```dax
DIVIDE( [Gross Profit], [Net Sales] )
```

### 15. COGS

- **Table:** Fact Sales  ·  **Folder:** 02 Profit  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Cost of goods sold on completed orders.
- **Assumption:** Uses the dimension unit cost, which does not change during the year.

```dax
CALCULATE( SUM( 'Fact Sales'[COGS] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 16. Profit Growth %

- **Table:** Fact Sales  ·  **Folder:** 02 Profit  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Month-on-month change in Gross Profit.
- **Assumption:** Blank in January.

```dax
VAR Current = [Gross Profit]
VAR Previous = CALCULATE( [Gross Profit], DATEADD( 'Dim Date'[Date], -1, MONTH ) )
RETURN DIVIDE( Current - Previous, Previous )
```

### 17. Margin Points vs Company

- **Table:** Fact Sales  ·  **Folder:** 02 Profit  ·  **Unit:** pp  ·  **Format:** `0.00`
- **What it does:** How far the current selection's margin sits from the company margin, in points.
- **Assumption:** Positive means the selection is more profitable than the company average.

```dax
( [Gross Margin %] - CALCULATE( [Gross Margin %], ALL( 'Dim Product' ), ALL( 'Dim Branch' ) ) ) * 100
```

### 18. Total Orders

- **Table:** Fact Sales  ·  **Folder:** 03 Orders  ·  **Unit:** orders  ·  **Format:** `#,##0`
- **What it does:** Distinct orders on any status, including cancelled and refunded.
- **Assumption:** The denominator for cancellation and refund rates.

```dax
DISTINCTCOUNT( 'Fact Sales'[Order ID] )
```

### 19. Completed Orders

- **Table:** Fact Sales  ·  **Folder:** 03 Orders  ·  **Unit:** orders  ·  **Format:** `#,##0`
- **What it does:** Orders whose every line is Completed.
- **Assumption:** 2,489 orders carry mixed line statuses; the order is completed only when all its lines are completed.

```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Order ID] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 20. Cancelled Orders

- **Table:** Fact Sales  ·  **Folder:** 03 Orders  ·  **Unit:** orders  ·  **Format:** `#,##0`
- **What it does:** Orders cancelled at order level.
- **Assumption:** Derived from the line statuses.

```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Order ID] ), 'Fact Sales'[Order Status Final] = "Cancelled" )
```

### 21. Refunded Orders

- **Table:** Fact Sales  ·  **Folder:** 03 Orders  ·  **Unit:** orders  ·  **Format:** `#,##0`
- **What it does:** Orders refunded at order level.
- **Assumption:** Derived from the line statuses.

```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Order ID] ), 'Fact Sales'[Order Status Final] = "Refunded" )
```

### 22. Cancellation Rate %

- **Table:** Fact Sales  ·  **Folder:** 03 Orders  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Share of orders that never became revenue.
- **Assumption:** Cancelled plus refunded over all orders.

```dax
DIVIDE( [Cancelled Orders] + [Refunded Orders], [Total Orders] )
```

### 23. Average Order Value

- **Table:** Fact Sales  ·  **Folder:** 03 Orders  ·  **Unit:** EGP  ·  **Format:** `#,##0.00`
- **What it does:** Net Sales per completed order.
- **Assumption:** Sensitive to the completed-only rule; using all orders would understate it.

```dax
DIVIDE( [Net Sales], [Completed Orders] )
```

### 24. Units Sold

- **Table:** Fact Sales  ·  **Folder:** 03 Orders  ·  **Unit:** units  ·  **Format:** `#,##0`
- **What it does:** Total product units sold on completed orders.
- **Assumption:** Quantity is per line, from 1 to 4 in this dataset.

```dax
CALCULATE( SUM( 'Fact Sales'[Quantity] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 25. Average Units per Order

- **Table:** Fact Sales  ·  **Folder:** 03 Orders  ·  **Unit:** units/order  ·  **Format:** `0.00`
- **What it does:** Units per completed order.
- **Assumption:** Order level.

```dax
DIVIDE( [Units Sold], [Completed Orders] )
```

### 26. Product Contribution %

- **Table:** Dim Product  ·  **Folder:** 04 Products  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** This product's share of Net Sales across all products.
- **Assumption:** Removes the product filter but keeps date, branch and channel filters.

```dax
DIVIDE( [Net Sales], CALCULATE( [Net Sales], REMOVEFILTERS( 'Dim Product' ) ) )
```

### 27. Product Ranking

- **Table:** Dim Product  ·  **Folder:** 04 Products  ·  **Unit:** rank  ·  **Format:** `#,##0`
- **What it does:** Revenue rank of the product among all products (1 = highest).
- **Assumption:** Dense ranking, so ties share a rank.

```dax
RANKX( ALL( 'Dim Product'[Product Name] ), [Net Sales], , DESC, DENSE )
```

### 28. Top Product

- **Table:** Dim Product  ·  **Folder:** 04 Products  ·  **Unit:** text  ·  **Format:** `text`
- **What it does:** Name of the highest-revenue product in the current filter context.
- **Assumption:** Returns text, so it belongs in a card, not a chart.

```dax
VAR TopRow =
    TOPN( 1, ALL( 'Dim Product'[Product Name] ), [Net Sales], DESC )
RETURN CONCATENATEX( TopRow, 'Dim Product'[Product Name], " / " )
```

### 29. Bottom Product

- **Table:** Dim Product  ·  **Folder:** 04 Products  ·  **Unit:** text  ·  **Format:** `text`
- **What it does:** Name of the lowest-revenue product in the current filter context.
- **Assumption:** Text measure.

```dax
VAR BottomRow =
    TOPN( 1, ALL( 'Dim Product'[Product Name] ), [Net Sales], ASC )
RETURN CONCATENATEX( BottomRow, 'Dim Product'[Product Name], " / " )
```

### 30. Products Sold

- **Table:** Dim Product  ·  **Folder:** 04 Products  ·  **Unit:** products  ·  **Format:** `#,##0`
- **What it does:** Distinct products with at least one completed sale.
- **Assumption:** All 40 products sell in the year.

```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Product ID] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 31. Top 10 Products Share %

- **Table:** Dim Product  ·  **Folder:** 04 Products  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Share of Net Sales earned by the ten strongest products.
- **Assumption:** Measures concentration risk in the assortment.

```dax
VAR Top10 = TOPN( 10, ALL( 'Dim Product'[Product Name] ), [Net Sales], DESC )
RETURN DIVIDE( CALCULATE( [Net Sales], KEEPFILTERS( Top10 ) ), CALCULATE( [Net Sales], ALL( 'Dim Product' ) ) )
```

### 32. Product Margin %

- **Table:** Dim Product  ·  **Folder:** 04 Products  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Gross margin of the product in the current context.
- **Assumption:** Because unit cost is constant per product, this moves only with the selling price.

```dax
DIVIDE( [Gross Profit], [Net Sales] )
```

### 33. Branch Sales

- **Table:** Dim Branch  ·  **Folder:** 05 Branches  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Net Sales for the branch in the current filter context.
- **Assumption:** Named alias so the branch page reads naturally in slicers.

```dax
[Net Sales]
```

### 34. Branch Profit

- **Table:** Dim Branch  ·  **Folder:** 05 Branches  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Gross Profit for the branch in the current filter context.
- **Assumption:** Alias of Gross Profit.

```dax
[Gross Profit]
```

### 35. Branch Ranking

- **Table:** Dim Branch  ·  **Folder:** 05 Branches  ·  **Unit:** rank  ·  **Format:** `#,##0`
- **What it does:** Revenue rank of the branch among all 30 branches.
- **Assumption:** Dense ranking.

```dax
RANKX( ALL( 'Dim Branch'[Branch Name] ), [Net Sales], , DESC, DENSE )
```

### 36. Branch Share %

- **Table:** Dim Branch  ·  **Folder:** 05 Branches  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Branch share of total Net Sales.
- **Assumption:** Removes only the branch filter.

```dax
DIVIDE( [Net Sales], CALCULATE( [Net Sales], REMOVEFILTERS( 'Dim Branch' ) ) )
```

### 37. Branch Revenue per Customer

- **Table:** Dim Branch  ·  **Folder:** 05 Branches  ·  **Unit:** EGP  ·  **Format:** `#,##0.00`
- **What it does:** Net Sales per distinct buying customer at the branch.
- **Assumption:** Uses buying customers, not the whole customer dimension.

```dax
DIVIDE( [Net Sales], CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Customer ID] ), 'Fact Sales'[Is Revenue Line] = 1 ) )
```

### 38. Branches Above Median Sales

- **Table:** Dim Branch  ·  **Folder:** 05 Branches  ·  **Unit:** branches  ·  **Format:** `#,##0`
- **What it does:** How many branches trade above the median branch.
- **Assumption:** A quick read on how evenly revenue is spread.

```dax
VAR MedianSales = MEDIANX( ALL( 'Dim Branch'[Branch Name] ), [Net Sales] )
RETURN COUNTROWS( FILTER( ALL( 'Dim Branch'[Branch Name] ), [Net Sales] > MedianSales ) )
```

### 39. Branch Margin Spread (pp)

- **Table:** Dim Branch  ·  **Folder:** 05 Branches  ·  **Unit:** pp  ·  **Format:** `0.00`
- **What it does:** Gap in margin points between the best and worst branch.
- **Assumption:** A small spread means margin is driven by product mix, not by branch efficiency.

```dax
VAR AllMargins = ADDCOLUMNS( ALL( 'Dim Branch'[Branch Name] ), "M", [Gross Margin %] )
RETURN ( MAXX( AllMargins, [M] ) - MINX( AllMargins, [M] ) ) * 100
```

### 40. Total Customers

- **Table:** Dim Customer  ·  **Folder:** 06 Customers  ·  **Unit:** customers  ·  **Format:** `#,##0`
- **What it does:** Customers in the dimension, active or not.
- **Assumption:** The dimension holds 10,000 customers, 243 of whom never order.

```dax
COUNTROWS( 'Dim Customer' )
```

### 41. Active Customers

- **Table:** Dim Customer  ·  **Folder:** 06 Customers  ·  **Unit:** customers  ·  **Format:** `#,##0`
- **What it does:** Customers with at least one completed order.
- **Assumption:** The correct denominator for orders per customer.

```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Customer ID] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 42. Average Orders per Customer

- **Table:** Dim Customer  ·  **Folder:** 06 Customers  ·  **Unit:** orders/customer  ·  **Format:** `0.00`
- **What it does:** Orders per buying customer.
- **Assumption:** Dividing by Total Customers instead gives a lower, misleading figure.

```dax
DIVIDE( [Completed Orders], [Active Customers] )
```

### 43. Revenue per Customer

- **Table:** Dim Customer  ·  **Folder:** 06 Customers  ·  **Unit:** EGP  ·  **Format:** `#,##0.00`
- **What it does:** Average Net Sales per buying customer.
- **Assumption:** Mean, not median; the deck shows both.

```dax
DIVIDE( [Net Sales], [Active Customers] )
```

### 44. Repeat Customer %

- **Table:** Dim Customer  ·  **Folder:** 06 Customers  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Share of buying customers with two or more completed orders.
- **Assumption:** Uses completed orders only.

```dax
VAR PerCustomer = ADDCOLUMNS( VALUES( 'Dim Customer'[Customer ID] ), "O", CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Order ID] ), 'Fact Sales'[Is Revenue Line] = 1 ) )
VAR Repeat = COUNTROWS( FILTER( PerCustomer, [O] >= 2 ) )
RETURN DIVIDE( Repeat, COUNTROWS( PerCustomer ) )
```

### 45. One-Order Customer %

- **Table:** Dim Customer  ·  **Folder:** 06 Customers  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Share of buying customers with exactly one completed order.
- **Assumption:** The acquisition-quality counterweight to Repeat Customer %.

```dax
VAR PerCustomer = ADDCOLUMNS( VALUES( 'Dim Customer'[Customer ID] ), "O", CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Order ID] ), 'Fact Sales'[Is Revenue Line] = 1 ) )
VAR Single = COUNTROWS( FILTER( PerCustomer, [O] = 1 ) )
RETURN DIVIDE( Single, COUNTROWS( PerCustomer ) )
```

### 46. Customers Buying

- **Table:** Dim Customer  ·  **Folder:** 06 Customers  ·  **Unit:** customers  ·  **Format:** `#,##0`
- **What it does:** Distinct customers in the current filter context.
- **Assumption:** Context-aware.

```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Customer ID] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### 47. Total Deliveries

- **Table:** Fact Delivery  ·  **Folder:** 07 Delivery  ·  **Unit:** orders  ·  **Format:** `#,##0`
- **What it does:** Delivery orders in the period.
- **Assumption:** One row per delivery order; 45.6% of all orders need a delivery.

```dax
COUNTROWS( 'Fact Delivery' )
```

### 48. On-Time Deliveries

- **Table:** Fact Delivery  ·  **Folder:** 07 Delivery  ·  **Unit:** orders  ·  **Format:** `#,##0`
- **What it does:** Deliveries whose status is Delivered (not Late, Failed or Cancelled).
- **Assumption:** Status-based on-time, the operational definition.

```dax
CALCULATE( COUNTROWS( 'Fact Delivery' ), 'Fact Delivery'[Is On Time Status] = 1 )
```

### 49. On-Time Delivery Rate

- **Table:** Fact Delivery  ·  **Folder:** 07 Delivery  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Delivered as a share of all deliveries that were actually attempted.
- **Assumption:** Cancelled deliveries are excluded from the denominator; including them lowers the rate to 87.75%.

```dax
DIVIDE( [On-Time Deliveries], CALCULATE( COUNTROWS( 'Fact Delivery' ), 'Fact Delivery'[Delivery Status] <> "Cancelled" ) )
```

### 50. Late Deliveries

- **Table:** Fact Delivery  ·  **Folder:** 07 Delivery  ·  **Unit:** orders  ·  **Format:** `#,##0`
- **What it does:** Deliveries that arrived late.
- **Assumption:** Status = Late.

```dax
CALCULATE( COUNTROWS( 'Fact Delivery' ), 'Fact Delivery'[Delivery Status] = "Late" )
```

### 51. Failed Deliveries

- **Table:** Fact Delivery  ·  **Folder:** 07 Delivery  ·  **Unit:** orders  ·  **Format:** `#,##0`
- **What it does:** Deliveries that failed outright.
- **Assumption:** Status = Failed.

```dax
CALCULATE( COUNTROWS( 'Fact Delivery' ), 'Fact Delivery'[Delivery Status] = "Failed" )
```

### 52. Average Delivery Time

- **Table:** Fact Delivery  ·  **Folder:** 07 Delivery  ·  **Unit:** minutes  ·  **Format:** `#,##0.0`
- **What it does:** Mean minutes from order to door (prep + transit).
- **Assumption:** Only meaningful on the delivery fact; Fact Sales holds 0 for walk-in and pickup.

```dax
AVERAGE( 'Fact Delivery'[Total Delivery Min] )
```

### 53. Average Prep Time

- **Table:** Fact Delivery  ·  **Folder:** 07 Delivery  ·  **Unit:** minutes  ·  **Format:** `#,##0.0`
- **What it does:** Mean kitchen minutes before handover.
- **Assumption:** Delivery fact only.

```dax
AVERAGE( 'Fact Delivery'[Prep Time Min] )
```

### 54. Average Transit Time

- **Table:** Fact Delivery  ·  **Folder:** 07 Delivery  ·  **Unit:** minutes  ·  **Format:** `#,##0.0`
- **What it does:** Mean minutes in transit, excluding kitchen time.
- **Assumption:** Delivery fact only.

```dax
AVERAGE( 'Fact Delivery'[Delivery Time Min] )
```

### 55. Within 45-Minute SLA %

- **Table:** Fact Delivery  ·  **Folder:** 07 Delivery  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Share of deliveries completed inside a 45-minute target.
- **Assumption:** 45 minutes is an assumed internal target, not a published promise; it is the median of this dataset.

```dax
AVERAGEX( 'Fact Delivery', 'Fact Delivery'[Is Within SLA] )
```

### 56. Average Delivery Rating

- **Table:** Fact Delivery  ·  **Folder:** 07 Delivery  ·  **Unit:** stars (1-5)  ·  **Format:** `0.00`
- **What it does:** Mean customer rating on delivery orders.
- **Assumption:** The delivery fact's own rating, which differs from the sales fact's copy on 16,580 orders.

```dax
AVERAGE( 'Fact Delivery'[Customer Rating] )
```

### 57. Total Stock

- **Table:** Fact Inventory  ·  **Folder:** 08 Inventory  ·  **Unit:** units  ·  **Format:** `#,##0`
- **What it does:** Closing stock units across the visible branches and products.
- **Assumption:** Month-end snapshot, not a running balance.

```dax
SUM( 'Fact Inventory'[Closing Stock] )
```

### 58. Stock Value

- **Table:** Fact Inventory  ·  **Folder:** 08 Inventory  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Closing stock valued at dimension unit cost.
- **Assumption:** Cost basis, not retail value.

```dax
SUM( 'Fact Inventory'[Closing Stock Value] )
```

### 59. Low Stock Items

- **Table:** Fact Inventory  ·  **Folder:** 08 Inventory  ·  **Unit:** snapshots  ·  **Format:** `#,##0`
- **What it does:** Branch-product-months below 50 units at month end.
- **Assumption:** 50 units is an assumed reorder point; 30 units is treated as critical.

```dax
CALCULATE( COUNTROWS( 'Fact Inventory' ), 'Fact Inventory'[Is Low Stock] = 1 )
```

### 60. Inventory Risk %

- **Table:** Fact Inventory  ·  **Folder:** 08 Inventory  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Share of stock snapshots that are low.
- **Assumption:** Low stock rows over all snapshots.

```dax
DIVIDE( [Low Stock Items], COUNTROWS( 'Fact Inventory' ) )
```

### 61. Waste Rate %

- **Table:** Fact Inventory  ·  **Folder:** 08 Inventory  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Waste as a share of everything available to sell.
- **Assumption:** Available = opening stock + received.

```dax
DIVIDE( SUM( 'Fact Inventory'[Waste Qty] ), SUM( 'Fact Inventory'[Available Qty] ) )
```

### 62. Stock Turnover

- **Table:** Fact Inventory  ·  **Folder:** 08 Inventory  ·  **Unit:** ratio  ·  **Format:** `0.00`
- **What it does:** Units sold per unit left in stock in the period.
- **Assumption:** Below 1 means more is held than sold.

```dax
DIVIDE( SUM( 'Fact Inventory'[Sold Qty] ), SUM( 'Fact Inventory'[Closing Stock] ) )
```

### 63. Months of Stock Cover

- **Table:** Fact Inventory  ·  **Folder:** 08 Inventory  ·  **Unit:** months  ·  **Format:** `0.0`
- **What it does:** How many months the current closing stock would last at the period's selling rate.
- **Assumption:** A planning estimate; the inventory snapshot is not reconciled to sales quantities.

```dax
DIVIDE( SUM( 'Fact Inventory'[Closing Stock] ), DIVIDE( SUM( 'Fact Inventory'[Sold Qty] ), DISTINCTCOUNT( 'Fact Inventory'[Snapshot Month] ) ) )
```

### 64. Promotion Impressions

- **Table:** Fact Promotions  ·  **Folder:** 09 Promotions  ·  **Unit:** impressions  ·  **Format:** `#,##0`
- **What it does:** Times promoted products were shown to a customer.
- **Assumption:** Synthetic reach data.

```dax
SUM( 'Fact Promotions'[Impressions] )
```

### 65. Promotion Redemptions

- **Table:** Fact Promotions  ·  **Folder:** 09 Promotions  ·  **Unit:** redemptions  ·  **Format:** `#,##0`
- **What it does:** Times a promotion was used.
- **Assumption:** Synthetic redemption data.

```dax
SUM( 'Fact Promotions'[Redemptions] )
```

### 66. Redemption Rate %

- **Table:** Fact Promotions  ·  **Folder:** 09 Promotions  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Redemptions per impression.
- **Assumption:** Company-wide average is 6.95%.

```dax
DIVIDE( [Promotion Redemptions], [Promotion Impressions] )
```

### 67. Average Promotion Discount

- **Table:** Fact Promotions  ·  **Folder:** 09 Promotions  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Mean discount rate carried by the visible promotions.
- **Assumption:** Simple average across rows, not weighted by impressions.

```dax
AVERAGE( 'Fact Promotions'[Discount Rate] )
```

### 68. Expected Uplift %

- **Table:** Fact Promotions  ·  **Folder:** 09 Promotions  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Modelled sales uplift attached to the promotion rows.
- **Assumption:** A dataset column, not a measured outcome.

```dax
AVERAGE( 'Fact Promotions'[Expected Sales Uplift] )
```

### 69. Promotion Discount Cost

- **Table:** Fact Sales  ·  **Folder:** 09 Promotions  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Discount actually given on completed lines that carried a discount.
- **Assumption:** Not attributable to a specific promotion: the sales fact records the amount, not the promotion ID.

```dax
CALCULATE( SUM( 'Fact Sales'[Discount Amount] ), 'Fact Sales'[Is Revenue Line] = 1, 'Fact Sales'[Discount Amount] > 0 )
```

### 70. Orders Handled (Ops)

- **Table:** Fact Branch Operations  ·  **Folder:** 10 Workforce  ·  **Unit:** orders  ·  **Format:** `#,##0`
- **What it does:** Orders handled as recorded by the operations dataset.
- **Assumption:** This figure is roughly 26x the order volume in Fact Sales and cannot be reconciled to it; it is an independent operational count.

```dax
SUM( 'Fact Branch Operations'[Orders Handled] )
```

### 71. Orders per Staff Hour

- **Table:** Fact Branch Operations  ·  **Folder:** 10 Workforce  ·  **Unit:** orders/hour  ·  **Format:** `0.00`
- **What it does:** Weighted productivity: orders handled per hour worked.
- **Assumption:** Weighted by hours, unlike the row-level average.

```dax
DIVIDE( SUM( 'Fact Branch Operations'[Orders Handled] ), SUM( 'Fact Branch Operations'[Staff Hours] ) )
```

### 72. Average Prep Time (Ops)

- **Table:** Fact Branch Operations  ·  **Folder:** 10 Workforce  ·  **Unit:** minutes  ·  **Format:** `0.00`
- **What it does:** Mean kitchen prep minutes recorded by operations.
- **Assumption:** Employee-day grain.

```dax
AVERAGE( 'Fact Branch Operations'[Avg Prep Time Min] )
```

### 73. Waste Rate (Ops)

- **Table:** Fact Branch Operations  ·  **Folder:** 10 Workforce  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Mean waste rate recorded per employee-day.
- **Assumption:** Simple average across rows.

```dax
AVERAGE( 'Fact Branch Operations'[Waste Rate] )
```

### 74. Stockout Rate (Ops)

- **Table:** Fact Branch Operations  ·  **Folder:** 10 Workforce  ·  **Unit:** %  ·  **Format:** `0.00%`
- **What it does:** Mean stockout rate recorded per employee-day.
- **Assumption:** Simple average across rows.

```dax
AVERAGE( 'Fact Branch Operations'[Stockout Rate] )
```

### 75. Complaints

- **Table:** Fact Branch Operations  ·  **Folder:** 10 Workforce  ·  **Unit:** complaints  ·  **Format:** `#,##0`
- **What it does:** Complaints logged in the period.
- **Assumption:** Integer count per employee-day.

```dax
SUM( 'Fact Branch Operations'[Complaints] )
```

### 76. Complaints per 100 Orders

- **Table:** Fact Branch Operations  ·  **Folder:** 10 Workforce  ·  **Unit:** per 100 orders  ·  **Format:** `0.00`
- **What it does:** Complaint intensity, normalised for volume.
- **Assumption:** Uses the operations order count as the denominator.

```dax
DIVIDE( [Complaints], [Orders Handled (Ops)] ) * 100
```

### 77. Employees

- **Table:** Dim Employee  ·  **Folder:** 10 Workforce  ·  **Unit:** employees  ·  **Format:** `#,##0`
- **What it does:** Employees in the dimension.
- **Assumption:** 8 per branch across 30 branches.

```dax
COUNTROWS( 'Dim Employee' )
```

### 78. Excluded Revenue (Cancelled + Refunded)

- **Table:** Fact Sales  ·  **Folder:** 11 Data Quality  ·  **Unit:** EGP  ·  **Format:** `#,##0`
- **What it does:** Value on cancelled and refunded lines that is deliberately kept out of revenue.
- **Assumption:** 992,428 EGP, 9.55% of the value on all lines. Shown once on the executive page as a quality note.

```dax
SUM( 'Fact Sales'[Net Sales] ) - [Net Sales]
```

### 79. Data Quality Warnings

- **Table:** Fact Sales  ·  **Folder:** 11 Data Quality  ·  **Unit:** warnings  ·  **Format:** `#,##0`
- **What it does:** Number of documented source-data warnings handled by an explicit rule.
- **Assumption:** Constant measure for the documentation footer; see DATA_QUALITY_REPORT.md.

```dax
11
```

### 80. Price Drift Lines

- **Table:** Fact Sales  ·  **Folder:** 11 Data Quality  ·  **Unit:** lines  ·  **Format:** `#,##0`
- **What it does:** Sales lines transacted at a price different from the product's list price.
- **Assumption:** 4,457 lines across 7 products; revenue uses the transacted price.

```dax
CALCULATE( COUNTROWS( 'Fact Sales' ), 'Fact Sales'[Price Source] = "Revised Price" )
```
