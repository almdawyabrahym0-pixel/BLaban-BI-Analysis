# Data Model Documentation

## Shape

Star schema with five facts sharing conformed dimensions.

```
                 Dim Date ──────────────┐
                    │                    │
Dim Product ──── Fact Sales ──── Dim Customer
                    │        └──── Dim Channel
                    │        └──── Dim Payment
Dim Branch ──── Fact Delivery
    │           Fact Inventory
    │           Fact Promotions
    │           Fact Branch Operations ──── Dim Employee
    │
RLS User Access (no relationship; drives RLS only)
```

## Grains

| Table | One row is | Key | Rows |
|---|---|---|---|
| Fact Sales | one product line in an order | Order ID + Line ID | 80,830 |
| Fact Delivery | one delivery order | Order ID | 18,252 |
| Fact Inventory | one branch, product and month | 3 columns | 14,400 |
| Fact Promotions | one promotion, branch, product and month | 4 columns | 5,760 |
| Fact Branch Operations | one employee on one day | 3 columns | 1,800 |

Getting the grain wrong is the most common source of double counting in this project: an order can
hold up to five lines, so order counts must be `DISTINCTCOUNT(Order ID)`, never `COUNTROWS`.

## Relationships

21 relationships, all single-direction, all one-to-many from dimension to fact:

- `Fact Sales` → Date, Product, Branch, Customer, Channel, Payment
- `Fact Delivery` → Date, Branch, Customer, Channel
- `Fact Inventory` → Date (via month start), Branch, Product
- `Fact Promotions` → Date (via month start), Promotion, Branch, Product
- `Fact Branch Operations` → Date, Branch, Employee
- `Dim Employee` → Branch

No fact-to-fact relationship exists. `Fact Delivery` and `Fact Sales` both carry `Order ID`, but
joining them would create ambiguity and double counting; they are related only through shared
dimensions.

## Why snapshot facts join the month start

Inventory and promotions are monthly. Storing the first day of the month as their date key lets a
single `Dim Date` serve both daily and monthly grains without a second calendar table.

## Hierarchies

| Hierarchy | Levels |
|---|---|
| Calendar | Year → Quarter → Month → Date |
| Product | Category → Subcategory → Product |
| Branch | Region → Governorate → Branch |
| Promotion | Type → Promotion |
| Employee | Role → Shift → Employee |

## Two decisions worth defending

1. **Two delivery facts are kept.** `Fact Delivery` is the delivery record; `Fact Sales` carries a
   copy of prep, transit and rating that disagrees on 16,580 orders. Keeping both, and documenting
   which measure reads which, is more honest than deleting one.
2. **Inventory is not derived from sales.** Its `sold_qty` does not reconcile to sales quantity
   (r = −0.03), so the model presents stock as its own snapshot rather than pretending it ties.
