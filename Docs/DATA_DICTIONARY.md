# Data Dictionary

Generated from the exported CSVs, so it matches the files the model actually reads.
All dates are ISO `YYYY-MM-DD`. All money is EGP.


### Dim_Date — 365 rows

| Column | Type | Description |
|---|---|---|
| `date` | text | Calendar date |
| `quarter_label` | text | Quarter label |
| `month_number` | integer | Month number |
| `month_name` | text | Month name |
| `day_name` | text | Day name |
| `season` | text | Season |
| `date_key` | integer | Integer key yyyymmdd used by every relationship to Dim Date |
| `month_start` | text | First day of the month |
| `month_start_key` | integer | Month start key |
| `year_month` | text | YYYY-MM label |
| `month_short` | text | Month short |
| `day_of_week` | integer | Day of week |
| `day_of_month` | integer | Day of month |
| `week_of_year` | integer | Week of year |
| `is_weekend_source` | integer | The workbook's own flag, which marks Friday, Saturday and Sunday |
| `is_weekend_eg` | integer | 1 for Friday and Saturday (Egypt's weekend) |

### Dim_Product — 40 rows

| Column | Type | Description |
|---|---|---|
| `product_id` | text | Business key of the product |
| `product_name` | text | Product name as sold |
| `category` | text | Menu category (6 in total) |
| `subcategory` | text | Flavour or size family |
| `unit_price` | decimal | List price per unit (dimension); the fact holds the price actually charged |
| `unit_cost` | decimal | Cost per unit, constant during the year |
| `unit_margin` | decimal | unit_price - unit_cost |
| `margin_pct` | decimal | unit_margin / unit_price × 100 |
| `price_band` | text | Value / Core / Premium by list price |
| `category_sort` | integer | Category sort |

### Dim_Branch — 30 rows

| Column | Type | Description |
|---|---|---|
| `branch_id` | text | Business key of the branch |
| `branch_name` | text | Branch name |
| `governorate` | text | Governorate |
| `city` | text | City |
| `area` | text | Neighbourhood |
| `region` | text | Reporting region (7) |
| `demand_index` | decimal | Relative demand weight used to generate volume |
| `demand_band` | text | Low / Medium / High by demand index |
| `branch_label` | text | Branch label |

### Dim_Customer — 10,000 rows

| Column | Type | Description |
|---|---|---|
| `customer_id` | text | Business key of the customer |
| `age_group` | text | Age bracket |
| `customer_segment` | text | Behavioural segment |
| `city` | text | City |
| `acquisition_channel` | text | How the customer was acquired |
| `is_active` | integer | 1 when the customer has at least one completed order |

### Dim_Channel — 5 rows

| Column | Type | Description |
|---|---|---|
| `channel_id` | text | Channel id |
| `channel_name` | text | Channel name |
| `base_share` | decimal | Base share |
| `channel_group` | text | Channel group |

### Dim_Payment — 4 rows

| Column | Type | Description |
|---|---|---|
| `payment_id` | text | Payment id |
| `payment_method` | text | Cash, Card, Wallet or Online |
| `payment_group` | text | Payment group |

### Dim_Promotion — 8 rows

| Column | Type | Description |
|---|---|---|
| `promotion_id` | text | Business key of the promotion |
| `promotion_name` | text | Campaign name |
| `promotion_type` | text | Bundle, Weekend, Seasonal, Acquisition, Digital, Time-based, Segment |
| `start_date` | text | Start date |
| `end_date` | text | End date |
| `discount_rate` | decimal | Promotion discount as a fraction |
| `duration_days` | integer | Duration days |
| `is_always_on` | integer | Is always on |
| `discount_pct` | decimal | Discount as a percentage |

### Dim_Employee — 240 rows

| Column | Type | Description |
|---|---|---|
| `employee_id` | text | Business key of the employee |
| `branch_id` | text | Business key of the branch |
| `role` | text | Cashier, Kitchen, Shift Lead, Delivery Coordinator |
| `shift` | text | Morning, Evening or Night |

### Fact_Sales — 80,830 rows

| Column | Type | Description |
|---|---|---|
| `order_id` | text | Order identifier; an order can hold several lines |
| `line_id` | integer | Line number inside the order |
| `order_date` | text | Date of the order |
| `order_time` | text | HH:MM as delivered |
| `branch_id` | text | Business key of the branch |
| `product_id` | text | Business key of the product |
| `customer_id` | text | Business key of the customer |
| `channel` | text | Order channel (Walk-in, Delivery, Pickup, Website/App, Call Center) |
| `payment_method` | text | Cash, Card, Wallet or Online |
| `quantity` | integer | Units on the line |
| `unit_price` | decimal | List price per unit (dimension); the fact holds the price actually charged |
| `discount` | decimal | Discount amount on the line (absolute, not %) |
| `net_sales` | decimal | quantity × unit_price - discount |
| `cogs` | decimal | quantity × Dim_Product[unit_cost] |
| `gross_profit` | decimal | net_sales - cogs |
| `prep_time_min` | integer | Kitchen minutes |
| `delivery_time_min` | integer | Transit minutes; 0 on walk-in and pickup |
| `customer_rating` | decimal | Rating out of 5 |
| `order_status` | text | Status of this line (Completed, Cancelled, Refunded) |
| `date_key` | integer | Integer key yyyymmdd used by every relationship to Dim Date |
| `order_hour` | integer | Hour extracted from order_time |
| `order_minute` | integer | Order minute |
| `order_ts` | text | Order ts |
| `gross_sales` | decimal | quantity × unit_price before discount |
| `discount_amount` | decimal | Discount amount (same value as discount, renamed for clarity) |
| `order_status_final` | text | Status of the whole order, derived from its lines |
| `is_completed_line` | integer | 1 when the line itself is Completed |
| `is_revenue_line` | integer | 1 when the order completed, so the line counts as revenue |
| `is_delivery_channel` | integer | 1 for Delivery, Website/App and Call Center |
| `list_price` | decimal | Dim_Product unit price, kept for comparison |
| `price_source` | text | List Price or Revised Price |
| `lines_in_order` | integer | Number of lines in the order |

### Fact_Delivery — 18,252 rows

| Column | Type | Description |
|---|---|---|
| `order_id` | text | Order identifier; an order can hold several lines |
| `order_date` | text | Date of the order |
| `order_time` | text | HH:MM as delivered |
| `branch_id` | text | Business key of the branch |
| `customer_id` | text | Business key of the customer |
| `channel` | text | Order channel (Walk-in, Delivery, Pickup, Website/App, Call Center) |
| `delivery_partner` | text | Partner A, Partner B or B.Laban Delivery |
| `distance_km` | decimal | Delivery distance |
| `prep_time_min` | integer | Kitchen minutes |
| `delivery_time_min` | integer | Transit minutes; 0 on walk-in and pickup |
| `total_delivery_time_min` | integer | prep + transit |
| `delivery_status` | text | Delivered, Late, Failed or Cancelled |
| `customer_rating` | decimal | Rating out of 5 |
| `date_key` | integer | Integer key yyyymmdd used by every relationship to Dim Date |
| `order_hour` | integer | Hour extracted from order_time |
| `is_delivered` | integer | 1 for Delivered and Late |
| `is_on_time_status` | integer | 1 when status is Delivered |
| `is_within_sla` | integer | 1 when total time ≤ 45 minutes |
| `is_failure` | integer | 1 for Failed and Cancelled |
| `delivery_speed_band` | text | Fast / Normal / Slow / Very Slow |

### Fact_Inventory — 14,400 rows

| Column | Type | Description |
|---|---|---|
| `snapshot_month` | text | Month of the snapshot, stored as its first day |
| `branch_id` | text | Business key of the branch |
| `product_id` | text | Business key of the product |
| `opening_stock` | integer | Units at the start of the month |
| `received_qty` | integer | Units received |
| `sold_qty` | integer | Units sold in the month |
| `waste_qty` | integer | Units wasted |
| `closing_stock` | integer | opening + received - sold - waste |
| `snapshot_date_key` | integer | Snapshot date key |
| `available_qty` | integer | opening + received |
| `waste_rate` | decimal | waste / available |
| `stock_turnover` | decimal | sold / closing |
| `stock_status` | text | Critical (<30), Low (<50) or Healthy |
| `is_low_stock` | integer | 1 when closing stock < 50 units |
| `closing_stock_value` | decimal | closing_stock × unit_cost |

### Fact_Promotions — 5,760 rows

| Column | Type | Description |
|---|---|---|
| `snapshot_month` | text | Month of the snapshot, stored as its first day |
| `promotion_id` | text | Business key of the promotion |
| `branch_id` | text | Business key of the branch |
| `product_id` | text | Business key of the product |
| `discount_rate` | decimal | Promotion discount as a fraction |
| `impressions` | integer | Times the promoted product was shown |
| `redemptions` | integer | Times the promotion was used |
| `expected_sales_uplift` | decimal | Modelled uplift attached to the row |
| `snapshot_date_key` | integer | Snapshot date key |
| `redemption_rate` | decimal | redemptions / impressions |
| `discount_pct` | decimal | Discount as a percentage |
| `promo_start_date` | text | Promo start date |
| `promo_end_date` | text | Promo end date |
| `is_in_window` | integer | Is in window |

### Fact_Branch_Operations — 1,800 rows

| Column | Type | Description |
|---|---|---|
| `date` | text | Calendar date |
| `branch_id` | text | Business key of the branch |
| `employee_id` | text | Business key of the employee |
| `orders_handled` | integer | Orders handled on that employee-day |
| `avg_prep_time_min` | decimal | Mean prep minutes that day |
| `waste_rate` | decimal | waste / available |
| `stockout_rate` | decimal | Share of items out of stock that day |
| `complaints` | integer | Complaints logged |
| `staff_hours` | decimal | Hours worked |
| `orders_per_staff_hour` | decimal | orders_handled / staff_hours |
| `date_key` | integer | Integer key yyyymmdd used by every relationship to Dim Date |
| `day_name` | text | Day name |
| `is_weekend_eg` | integer | 1 for Friday and Saturday (Egypt's weekend) |
| `complaints_per_100_orders` | decimal | complaints / orders_handled × 100 |

### RLS_UserAccess — 8 rows

| Column | Type | Description |
|---|---|---|
| `user_email` | text | Report user |
| `role` | text | Cashier, Kitchen, Shift Lead, Delivery Coordinator |
| `access_value` | text | ALL, a region name, or a branch ID |
| `access_scope` | text | All Branches / Region / Branch |

## Conventions

- **Keys** are the natural business keys from the workbook (`P001`, `BR001`, `C00001`), not
  surrogate integers, so SQL, Power BI and Python agree on every join.
- **Snapshot facts** (`Fact_Inventory`, `Fact_Promotions`) store the first day of their month and
  join `Dim_Date` through that date.
- **Flags** are `0/1` integers in the CSVs and `True/False` in the model.
- **Revenue** always means `is_revenue_line = 1`.
