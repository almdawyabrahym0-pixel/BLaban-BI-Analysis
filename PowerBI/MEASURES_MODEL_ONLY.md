# Measures that live only in the model

The semantic model in `BLaban.SemanticModel/model.bim` holds **112** measures. `PowerBI/DAX/` declares **80** of them and `MEASURES.md` documents **80**. The 32 below exist only inside the model; they are listed here from the model itself, with their expressions.

| Table | Measure | Expression |
|---|---|---|
| Dim Customer | Card Active Customers | `VAR v = [Active Customers] RETURN "✅ " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT (` |
| Fact Delivery | Card Average Delivery Rating | `VAR v = [Average Delivery Rating] RETURN "⭐ " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", F` |
| Fact Delivery | Card Average Delivery Time | `VAR v = [Average Delivery Time] RETURN "🚚 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FOR` |
| Fact Sales | Card Average Order Value | `VAR v = [Average Order Value] RETURN "🛒 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMA` |
| Dim Customer | Card Average Orders per Customer | `VAR v = [Average Orders per Customer] RETURN "🔁 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K` |
| Fact Branch Operations | Card Average Prep Time (Ops) | `VAR v = [Average Prep Time (Ops)] RETURN "⏱️ " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", ` |
| Fact Sales | Card Average Units per Order | `VAR v = [Average Units per Order] RETURN "🧮 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", F` |
| Dim Branch | Card Branch Margin Spread (pp) | `VAR v = [Branch Margin Spread (pp)] RETURN "📐 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K",` |
| Dim Branch | Card Branch Profit | `VAR v = [Branch Profit] RETURN "📈 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( v,` |
| Dim Branch | Card Branch Revenue per Customer | `VAR v = [Branch Revenue per Customer] RETURN "👥 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K` |
| Dim Branch | Card Branch Sales | `VAR v = [Branch Sales] RETURN "💰 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( v, ` |
| Dim Branch | Card Branches Above Median Sales | `VAR v = [Branches Above Median Sales] RETURN "📌 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K` |
| Fact Branch Operations | Card Complaints | `VAR v = [Complaints] RETURN "😠 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( v, "#` |
| Fact Branch Operations | Card Complaints per 100 Orders | `VAR v = [Complaints per 100 Orders] RETURN "📉 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K",` |
| Fact Sales | Card Completed Orders | `VAR v = [Completed Orders] RETURN "🧾 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT (` |
| Fact Sales | Card Discount % of Gross | `VAR v = [Discount % of Gross] RETURN "🔻 " & FORMAT ( v, "0.00%" )` |
| Dim Employee | Card Employees | `VAR v = [Employees] RETURN "👤 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( v, "#,` |
| Fact Sales | Card Gross Margin % | `VAR v = [Gross Margin %] RETURN "📊 " & FORMAT ( v, "0.00%" )` |
| Fact Sales | Card Gross Profit | `VAR v = [Gross Profit] RETURN "📈 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( v, ` |
| Fact Inventory | Card Inventory Risk % | `VAR v = [Inventory Risk %] RETURN "🚨 " & FORMAT ( v, "0.00%" )` |
| Fact Inventory | Card Low Stock Items | `VAR v = [Low Stock Items] RETURN "⚠️ " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT (` |
| Fact Sales | Card Net Sales | `VAR v = [Net Sales] RETURN "💰 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( v, "#,` |
| Fact Delivery | Card On-Time Delivery Rate | `VAR v = [On-Time Delivery Rate] RETURN "⏱️ " & FORMAT ( v, "0.00%" )` |
| Fact Branch Operations | Card Orders Handled (Ops) | `VAR v = [Orders Handled (Ops)] RETURN "🧾 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORM` |
| Fact Branch Operations | Card Orders per Staff Hour | `VAR v = [Orders per Staff Hour] RETURN "⚡ " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FOR` |
| Dim Product | Card Products Sold | `VAR v = [Products Sold] RETURN "🏷️ " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( v` |
| Fact Promotions | Card Redemption Rate % | `VAR v = [Redemption Rate %] RETURN "🎯 " & FORMAT ( v, "0.00%" )` |
| Fact Inventory | Card Stock Value | `VAR v = [Stock Value] RETURN "💰 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( v, "` |
| Dim Customer | Card Total Customers | `VAR v = [Total Customers] RETURN "👥 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( ` |
| Fact Inventory | Card Total Stock | `VAR v = [Total Stock] RETURN "📦 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( v, "` |
| Fact Sales | Card Units Sold | `VAR v = [Units Sold] RETURN "📦 " & IF ( ABS ( v ) >= 1000000, FORMAT ( v / 1000000, "#,##0.##" ) & "M", IF ( ABS ( v ) >= 1000, FORMAT ( v / 1000, "#,##0.#" ) & "K", FORMAT ( v, "#` |
| Fact Inventory | Card Waste Rate % | `VAR v = [Waste Rate %] RETURN "🗑️ " & FORMAT ( v, "0.00%" )` |
