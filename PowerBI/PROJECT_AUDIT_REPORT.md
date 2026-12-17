# Project Audit Report - B.Laban Analytics Power BI project

Audit of the report as delivered in build v29. Generated from the actual project files, not from memory.

## Model inventory

| Item | Count |
|---|---|
| Tables | 14 |
| Columns | 160 |
| Measures | 80 |
| Relationships | 21 |
| RLS roles defined in the model | 0 |

Tables: Dim Date, Dim Product, Dim Branch, Dim Customer, Dim Channel, Dim Payment, Dim Promotion, Dim Employee, RLS User Access, Fact Sales, Fact Delivery, Fact Inventory, Fact Promotions, Fact Branch Operations

Relationships (from -> to, column pairs):

- Fact Sales[Date Key] -> Dim Date[Date Key]
- Fact Sales[Product ID] -> Dim Product[Product ID]
- Fact Sales[Branch ID] -> Dim Branch[Branch ID]
- Fact Sales[Customer ID] -> Dim Customer[Customer ID]
- Fact Sales[Channel] -> Dim Channel[Channel Name]
- Fact Sales[Payment Method] -> Dim Payment[Payment Method]
- Fact Delivery[Date Key] -> Dim Date[Date Key]
- Fact Delivery[Branch ID] -> Dim Branch[Branch ID]
- Fact Delivery[Customer ID] -> Dim Customer[Customer ID]
- Fact Delivery[Channel] -> Dim Channel[Channel Name]
- Fact Inventory[Snapshot Date Key] -> Dim Date[Date Key]
- Fact Inventory[Branch ID] -> Dim Branch[Branch ID]
- Fact Inventory[Product ID] -> Dim Product[Product ID]
- Fact Promotions[Snapshot Date Key] -> Dim Date[Date Key]
- Fact Promotions[Promotion ID] -> Dim Promotion[Promotion ID]
- Fact Promotions[Branch ID] -> Dim Branch[Branch ID]
- Fact Promotions[Product ID] -> Dim Product[Product ID]
- Fact Branch Operations[Date Key] -> Dim Date[Date Key]
- Fact Branch Operations[Branch ID] -> Dim Branch[Branch ID]
- Fact Branch Operations[Employee ID] -> Dim Employee[Employee ID]
- Dim Employee[Branch ID] -> Dim Branch[Branch ID] (inactive)

> RLS note: the model contains an `RLS User Access` table (User Email, Role, Access Value, Access Scope) but no roles are defined in the model. RLS was never configured in this PBIP, so nothing was removed. If the diploma requires RLS, roles have to be added - that is a model change and needs your approval.

## Report inventory

| Page | Visuals |
|---|---|
| Executive Overview | 64 |
| Sales & Products | 64 |
| Branch Performance | 64 |
| Customer & Delivery | 64 |
| Inventory & Promotions | 64 |
| Workforce Operations | 64 |

Visual types across the report: textbox 168, shape 96, actionButton 36, cardVisual 36, slicer 18, clusteredBarChart 16, tableEx 7, donutChart 3, lineChart 2, clusteredColumnChart 2

## Filters on each page

- **Executive Overview**: Quarter, Region, Channel
- **Sales & Products**: Category, Subcategory, Channel
- **Branch Performance**: Region, Quarter, Branch
- **Customer & Delivery**: Segment, Channel, Delivery status
- **Inventory & Promotions**: Category, Stock status, Promotion type
- **Workforce Operations**: Role, Shift, Branch

## Navigation
- Six page buttons in the sidebar (PageNavigation actions) plus the native page tabs.
- Bookmarks and drill-through: none existed in the project, so none were removed.

## Baseline KPI values (verified against the data, revenue lines only)

| KPI | Value |
|---|---|
| Net Sales | 9,395,719 EGP |
| Gross Profit | 5,231,685 EGP |
| Gross Margin | 55.68% |
| Completed Orders | ~37K |
| Average Order Value | 254.37 EGP |
| Units Sold | ~104K |
