# Measures documentation - 80 measures

These 80 are the analytical measures, and every one of them is declared in `PowerBI/DAX/`. The semantic model
holds 112 measures: the other 32 are the `Card ...` wrappers that format a KPI for a visual, and they are listed
with their expressions in [`MEASURES_MODEL_ONLY.md`](MEASURES_MODEL_ONLY.md).

Every measure below exists in the model exactly as written. Nothing was renamed or rewritten.

## Dim Product

### Product Contribution %
Format: `0.00%`
```dax
DIVIDE( [Net Sales], CALCULATE( [Net Sales], REMOVEFILTERS( 'Dim Product' ) ) )
```

### Product Ranking
Format: `#,##0`
```dax
RANKX( ALL( 'Dim Product'[Product Name] ), [Net Sales], , DESC, DENSE )
```

### Top Product
```dax
VAR TopRow =
    TOPN( 1, ALL( 'Dim Product'[Product Name] ), [Net Sales], DESC )
RETURN CONCATENATEX( TopRow, 'Dim Product'[Product Name], " / " )
```

### Bottom Product
```dax
VAR BottomRow =
    TOPN( 1, ALL( 'Dim Product'[Product Name] ), [Net Sales], ASC )
RETURN CONCATENATEX( BottomRow, 'Dim Product'[Product Name], " / " )
```

### Products Sold
Format: `#,##0`
```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Product ID] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### Top 10 Products Share %
Format: `0.00%`
```dax
VAR Top10 = TOPN( 10, ALL( 'Dim Product'[Product Name] ), [Net Sales], DESC )
RETURN DIVIDE( CALCULATE( [Net Sales], KEEPFILTERS( Top10 ) ), CALCULATE( [Net Sales], ALL( 'Dim Product' ) ) )
```

### Product Margin %
Format: `0.00%`
```dax
DIVIDE( [Gross Profit], [Net Sales] )
```

## Dim Branch

### Branch Sales
Format: `#,##0`
```dax
[Net Sales]
```

### Branch Profit
Format: `#,##0`
```dax
[Gross Profit]
```

### Branch Ranking
Format: `#,##0`
```dax
RANKX( ALL( 'Dim Branch'[Branch Name] ), [Net Sales], , DESC, DENSE )
```

### Branch Share %
Format: `0.00%`
```dax
DIVIDE( [Net Sales], CALCULATE( [Net Sales], REMOVEFILTERS( 'Dim Branch' ) ) )
```

### Branch Revenue per Customer
Format: `#,##0.00`
```dax
DIVIDE( [Net Sales], CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Customer ID] ), 'Fact Sales'[Is Revenue Line] = 1 ) )
```

### Branches Above Median Sales
Format: `#,##0`
```dax
VAR MedianSales = MEDIANX( ALL( 'Dim Branch'[Branch Name] ), [Net Sales] )
RETURN COUNTROWS( FILTER( ALL( 'Dim Branch'[Branch Name] ), [Net Sales] > MedianSales ) )
```

### Branch Margin Spread (pp)
Format: `0.00`
```dax
VAR AllMargins = ADDCOLUMNS( ALL( 'Dim Branch'[Branch Name] ), "M", [Gross Margin %] )
RETURN ( MAXX( AllMargins, [M] ) - MINX( AllMargins, [M] ) ) * 100
```

## Dim Customer

### Total Customers
Format: `#,##0`
```dax
COUNTROWS( 'Dim Customer' )
```

### Active Customers
Format: `#,##0`
```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Customer ID] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### Average Orders per Customer
Format: `0.00`
```dax
DIVIDE( [Completed Orders], [Active Customers] )
```

### Revenue per Customer
Format: `#,##0.00`
```dax
DIVIDE( [Net Sales], [Active Customers] )
```

### Repeat Customer %
Format: `0.00%`
```dax
VAR PerCustomer = ADDCOLUMNS( VALUES( 'Dim Customer'[Customer ID] ), "O", CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Order ID] ), 'Fact Sales'[Is Revenue Line] = 1 ) )
VAR Repeat = COUNTROWS( FILTER( PerCustomer, [O] >= 2 ) )
RETURN DIVIDE( Repeat, COUNTROWS( PerCustomer ) )
```

### One-Order Customer %
Format: `0.00%`
```dax
VAR PerCustomer = ADDCOLUMNS( VALUES( 'Dim Customer'[Customer ID] ), "O", CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Order ID] ), 'Fact Sales'[Is Revenue Line] = 1 ) )
VAR Single = COUNTROWS( FILTER( PerCustomer, [O] = 1 ) )
RETURN DIVIDE( Single, COUNTROWS( PerCustomer ) )
```

### Customers Buying
Format: `#,##0`
```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Customer ID] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

## Dim Employee

### Employees
Format: `#,##0`
```dax
COUNTROWS( 'Dim Employee' )
```

## Fact Sales

### Net Sales
Format: `#,##0`
```dax
CALCULATE( SUM( 'Fact Sales'[Net Sales (Line)] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### Gross Sales
Format: `#,##0`
```dax
CALCULATE( SUM( 'Fact Sales'[Gross Sales (Line)] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### Discount Amount
Format: `#,##0`
```dax
CALCULATE( SUM( 'Fact Sales'[Discount Amount (Line)] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### Discount % of Gross
Format: `0.00%`
```dax
DIVIDE( [Discount Amount], [Gross Sales] )
```

### Total Sales (All Lines)
Format: `#,##0`
```dax
SUM( 'Fact Sales'[Net Sales (Line)] )
```

### Sales MTD
Format: `#,##0`
```dax
TOTALMTD( [Net Sales], 'Dim Date'[Date] )
```

### Sales YTD
Format: `#,##0`
```dax
TOTALYTD( [Net Sales], 'Dim Date'[Date] )
```

### Sales Previous Month
Format: `#,##0`
```dax
CALCULATE( [Net Sales], DATEADD( 'Dim Date'[Date], -1, MONTH ) )
```

### Sales Growth %
Format: `0.00%`
```dax
VAR Current = [Net Sales]
VAR Previous = [Sales Previous Month]
RETURN DIVIDE( Current - Previous, Previous )
```

### Sales per Completed Order
Format: `#,##0.00`
```dax
DIVIDE( [Net Sales], [Completed Orders] )
```

### Sales Lines
Format: `#,##0`
```dax
CALCULATE( COUNTROWS( 'Fact Sales' ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### Average Lines per Order
Format: `0.00`
```dax
DIVIDE( [Sales Lines], [Completed Orders] )
```

### Gross Profit
Format: `#,##0`
```dax
CALCULATE( SUM( 'Fact Sales'[Gross Profit (Line)] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### Gross Margin %
Format: `0.00%`
```dax
DIVIDE( [Gross Profit], [Net Sales] )
```

### COGS
Format: `#,##0`
```dax
CALCULATE( SUM( 'Fact Sales'[COGS (Line)] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### Profit Growth %
Format: `0.00%`
```dax
VAR Current = [Gross Profit]
VAR Previous = CALCULATE( [Gross Profit], DATEADD( 'Dim Date'[Date], -1, MONTH ) )
RETURN DIVIDE( Current - Previous, Previous )
```

### Margin Points vs Company
Format: `0.00`
```dax
( [Gross Margin %] - CALCULATE( [Gross Margin %], ALL( 'Dim Product' ), ALL( 'Dim Branch' ) ) ) * 100
```

### Total Orders
Format: `#,##0`
```dax
DISTINCTCOUNT( 'Fact Sales'[Order ID] )
```

### Completed Orders
Format: `#,##0`
```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Order ID] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### Cancelled Orders
Format: `#,##0`
```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Order ID] ), 'Fact Sales'[Order Status Final] = "Cancelled" )
```

### Refunded Orders
Format: `#,##0`
```dax
CALCULATE( DISTINCTCOUNT( 'Fact Sales'[Order ID] ), 'Fact Sales'[Order Status Final] = "Refunded" )
```

### Cancellation Rate %
Format: `0.00%`
```dax
DIVIDE( [Cancelled Orders] + [Refunded Orders], [Total Orders] )
```

### Average Order Value
Format: `#,##0.00`
```dax
DIVIDE( [Net Sales], [Completed Orders] )
```

### Units Sold
Format: `#,##0`
```dax
CALCULATE( SUM( 'Fact Sales'[Quantity] ), 'Fact Sales'[Is Revenue Line] = 1 )
```

### Average Units per Order
Format: `0.00`
```dax
DIVIDE( [Units Sold], [Completed Orders] )
```

### Promotion Discount Cost
Format: `#,##0`
```dax
CALCULATE( SUM( 'Fact Sales'[Discount Amount (Line)] ), 'Fact Sales'[Is Revenue Line] = 1, 'Fact Sales'[Discount Amount (Line)] > 0 )
```

### Excluded Revenue (Cancelled + Refunded)
Format: `#,##0`
```dax
SUM( 'Fact Sales'[Net Sales (Line)] ) - [Net Sales]
```

### Data Quality Warnings
Format: `#,##0`
```dax
11
```

### Price Drift Lines
Format: `#,##0`
```dax
CALCULATE( COUNTROWS( 'Fact Sales' ), 'Fact Sales'[Price Source] = "Revised Price" )
```

## Fact Delivery

### Total Deliveries
Format: `#,##0`
```dax
COUNTROWS( 'Fact Delivery' )
```

### On-Time Deliveries
Format: `#,##0`
```dax
CALCULATE( COUNTROWS( 'Fact Delivery' ), 'Fact Delivery'[Is On Time Status] = 1 )
```

### On-Time Delivery Rate
Format: `0.00%`
```dax
DIVIDE( [On-Time Deliveries], CALCULATE( COUNTROWS( 'Fact Delivery' ), 'Fact Delivery'[Delivery Status] <> "Cancelled" ) )
```

### Late Deliveries
Format: `#,##0`
```dax
CALCULATE( COUNTROWS( 'Fact Delivery' ), 'Fact Delivery'[Delivery Status] = "Late" )
```

### Failed Deliveries
Format: `#,##0`
```dax
CALCULATE( COUNTROWS( 'Fact Delivery' ), 'Fact Delivery'[Delivery Status] = "Failed" )
```

### Average Delivery Time
Format: `#,##0.0`
```dax
AVERAGE( 'Fact Delivery'[Total Delivery Time Min] )
```

### Average Prep Time
Format: `#,##0.0`
```dax
AVERAGE( 'Fact Delivery'[Prep Time Min] )
```

### Average Transit Time
Format: `#,##0.0`
```dax
AVERAGE( 'Fact Delivery'[Delivery Time Min] )
```

### Within 45-Minute SLA %
Format: `0.00%`
```dax
AVERAGEX( 'Fact Delivery', 'Fact Delivery'[Is Within SLA] )
```

### Average Delivery Rating
Format: `0.00`
```dax
AVERAGE( 'Fact Delivery'[Customer Rating] )
```

## Fact Inventory

### Total Stock
Format: `#,##0`
```dax
SUM( 'Fact Inventory'[Closing Stock] )
```

### Stock Value
Format: `#,##0`
```dax
SUM( 'Fact Inventory'[Closing Stock Value] )
```

### Low Stock Items
Format: `#,##0`
```dax
CALCULATE( COUNTROWS( 'Fact Inventory' ), 'Fact Inventory'[Is Low Stock] = 1 )
```

### Inventory Risk %
Format: `0.00%`
```dax
DIVIDE( [Low Stock Items], COUNTROWS( 'Fact Inventory' ) )
```

### Waste Rate %
Format: `0.00%`
```dax
DIVIDE( SUM( 'Fact Inventory'[Waste Qty] ), SUM( 'Fact Inventory'[Available Qty] ) )
```

### Stock Turnover
Format: `0.00`
```dax
DIVIDE( SUM( 'Fact Inventory'[Sold Qty] ), SUM( 'Fact Inventory'[Closing Stock] ) )
```

### Months of Stock Cover
Format: `0.0`
```dax
DIVIDE( SUM( 'Fact Inventory'[Closing Stock] ), DIVIDE( SUM( 'Fact Inventory'[Sold Qty] ), DISTINCTCOUNT( 'Fact Inventory'[Snapshot Month] ) ) )
```

## Fact Promotions

### Promotion Impressions
Format: `#,##0`
```dax
SUM( 'Fact Promotions'[Impressions] )
```

### Promotion Redemptions
Format: `#,##0`
```dax
SUM( 'Fact Promotions'[Redemptions] )
```

### Redemption Rate %
Format: `0.00%`
```dax
DIVIDE( [Promotion Redemptions], [Promotion Impressions] )
```

### Average Promotion Discount
Format: `0.00%`
```dax
AVERAGE( 'Fact Promotions'[Discount Rate] )
```

### Expected Uplift %
Format: `0.00%`
```dax
AVERAGE( 'Fact Promotions'[Expected Sales Uplift] )
```

## Fact Branch Operations

### Orders Handled (Ops)
Format: `#,##0`
```dax
SUM( 'Fact Branch Operations'[Orders Handled] )
```

### Orders per Staff Hour
Format: `0.00`
```dax
DIVIDE( SUM( 'Fact Branch Operations'[Orders Handled] ), SUM( 'Fact Branch Operations'[Staff Hours] ) )
```

### Average Prep Time (Ops)
Format: `0.00`
```dax
AVERAGE( 'Fact Branch Operations'[Avg Prep Time Min] )
```

### Waste Rate (Ops)
Format: `0.00%`
```dax
AVERAGE( 'Fact Branch Operations'[Waste Rate] )
```

### Stockout Rate (Ops)
Format: `0.00%`
```dax
AVERAGE( 'Fact Branch Operations'[Stockout Rate] )
```

### Complaints
Format: `#,##0`
```dax
SUM( 'Fact Branch Operations'[Complaints (Line)] )
```

### Complaints per 100 Orders
Format: `0.00`
```dax
DIVIDE( [Complaints], [Orders Handled (Ops)] ) * 100
```

## KPI card display measures (v23)

Each KPI card reads a text measure in the display folder `99 KPI cards`, named `Card <measure>`. It returns the card emoji plus the formatted value of the base measure, so the icon and the number stay together and centred on the card.

- Percent measures: `FORMAT ( v, "0.00%" )`.
- Everything else: thousands (K) and millions (M) above 1,000 and 1,000,000, otherwise up to two decimals.
- No base measure, relationship or table was changed; the cards are the only visuals that use them.
