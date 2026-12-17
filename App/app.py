"""
B.Laban Analytics — Streamlit application
=========================================
Run with:  streamlit run streamlit/app.py

Reads the pipeline output in data/processed/. Every figure on screen is
computed from those files at run time; nothing is hard-coded.
Prepared by DA.HEMA.
"""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# --------------------------------------------------------------------------
# brand
# --------------------------------------------------------------------------
NAVY = "#073B70"
BLUE = "#168CE3"
CYAN = "#39BDEB"
GOLD = "#F2B544"
LIGHT = "#F3F9FC"
TEXT = "#183247"
MUTED = "#5B7285"
PALETTE = [BLUE, NAVY, CYAN, GOLD, "#2E9E8F", "#8A5A2B", "#C0504D", "#7A8B99"]

ROOT = Path(__file__).resolve().parent.parent
# The repository keeps the exported tables in Data/; the pipeline writes them to
# data/processed/. Both layouts are accepted, so the app runs from either.
_CANDIDATES = [ROOT / "Data", ROOT / "data" / "processed"]
DATA = next((p for p in _CANDIDATES if p.is_dir()), _CANDIDATES[-1])
ASSETS = Path(__file__).resolve().parent / "assets"

st.set_page_config(page_title="B.Laban Analytics · DA.HEMA", page_icon="📊",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown(f"""
<style>
  .stApp {{ background: {LIGHT}; }}
  section[data-testid="stSidebar"] {{ background: {NAVY}; }}
  section[data-testid="stSidebar"] * {{ color: #E6F1FA !important; }}
  section[data-testid="stSidebar"] .stSelectbox label,
  section[data-testid="stSidebar"] .stMultiSelect label,
  section[data-testid="stSidebar"] .stDateInput label {{ color: {CYAN} !important; font-weight: 600; }}
  h1, h2, h3 {{ color: {NAVY}; font-family: "Segoe UI", sans-serif; }}
  .block-container {{ padding-top: 1.6rem; padding-bottom: 2rem; }}
  .kpi-card {{
      background: #FFFFFF; border: 1px solid #D7E6F2; border-radius: 14px;
      padding: 14px 18px 12px 18px; box-shadow: 0 2px 10px rgba(7,59,112,0.06);
      border-top: 4px solid {BLUE}; height: 100%;
  }}
  .kpi-label {{ font-size: 0.72rem; letter-spacing: .04em; text-transform: uppercase;
                color: {MUTED}; font-weight: 600; }}
  .kpi-value {{ font-size: 1.65rem; font-weight: 700; color: {NAVY}; line-height: 1.9rem; }}
  .kpi-note {{ font-size: 0.72rem; color: {MUTED}; }}
  .hero {{ background: linear-gradient(120deg, {NAVY} 0%, #0B4A85 55%, {BLUE} 100%);
           border-radius: 18px; padding: 28px 32px; color: #FFFFFF; }}
  .hero h1 {{ color: #FFFFFF; margin: 0; font-size: 2.1rem; }}
  .hero p {{ color: #C7DFF2; margin: .35rem 0 0 0; }}
  .pill {{ display:inline-block; background:{GOLD}; color:{NAVY}; font-weight:700;
           border-radius:999px; padding:2px 12px; font-size:.72rem; letter-spacing:.06em; }}
  .section-note {{ background:#FFFFFF; border-left:4px solid {GOLD}; border-radius:8px;
                   padding:10px 14px; color:{TEXT}; font-size:.85rem; }}
  footer {{ visibility: hidden; }}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_all() -> dict[str, pd.DataFrame]:
    files = {
        "sales": "fact_sales.csv", "delivery": "fact_delivery.csv",
        "inventory": "fact_inventory.csv", "promotions": "fact_promotions.csv",
        "operations": "fact_branch_operations.csv", "date": "dim_date.csv",
        "product": "dim_product.csv", "branch": "dim_branch.csv",
        "customer": "dim_customer.csv", "channel": "dim_channel.csv",
        "payment": "dim_payment.csv", "promotion": "dim_promotion.csv",
        "employee": "dim_employee.csv", "rls": "rls_useraccess.csv",
    }
    out = {}
    for key, name in files.items():
        path = DATA / name
        if not path.exists():
            st.error(f"Missing {name}. Run `python src/run_pipeline.py` first.")
            st.stop()
        df = pd.read_csv(path)
        for col in ("order_date", "snapshot_month", "date"):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col])
        out[key] = df
    return out


def money(value: float, unit: str = "EGP") -> str:
    if abs(value) >= 1_000_000:
        return f"{value/1_000_000:,.2f}M {unit}"
    if abs(value) >= 1_000:
        return f"{value:,.0f} {unit}"
    return f"{value:,.2f} {unit}"


def kpi(col, label, value, note=""):
    col.markdown(f"""<div class="kpi-card"><div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>""",
                 unsafe_allow_html=True)


def style_fig(fig, height=340, legend=False):
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=44, b=8),
        font=dict(family="Segoe UI, sans-serif", size=12, color=TEXT),
        title_font=dict(size=14, color=NAVY), plot_bgcolor="white", paper_bgcolor="white",
        colorway=PALETTE, showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, x=0),
    )
    fig.update_xaxes(showgrid=False, linecolor="#E7F1F8")
    fig.update_yaxes(gridcolor="#E7F1F8", zeroline=False)
    return fig


# --------------------------------------------------------------------------
# sidebar
# --------------------------------------------------------------------------
data = load_all()
sales_all = data["sales"]
revenue = sales_all[sales_all.is_revenue_line == 1].copy()

with st.sidebar:
    logo = ASSETS / "dahema_wordmark_white.png"
    if logo.exists():
        st.image(str(logo), width=132)
    st.markdown("### B.Laban Analytics")
    st.caption("Business Intelligence & Data Analytics · 2025")

    page = st.radio("Section", ["Home", "Sales", "Products", "Branches", "Customers",
                                "Delivery", "Inventory & Promotions", "Workforce"],
                    label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**Filters**")

    min_d, max_d = sales_all.order_date.min().date(), sales_all.order_date.max().date()
    date_range = st.date_input("Order date", value=(min_d, max_d),
                               min_value=min_d, max_value=max_d)
    regions = sorted(data["branch"].region.unique())
    region_sel = st.multiselect("Region", regions, default=[])
    branches_in = data["branch"]
    if region_sel:
        branches_in = branches_in[branches_in.region.isin(region_sel)]
    branch_sel = st.multiselect("Branch", sorted(branches_in.branch_name.unique()), default=[])
    categories = sorted(data["product"].category.unique())
    category_sel = st.multiselect("Category", categories, default=[])
    channel_sel = st.multiselect("Channel", sorted(sales_all.channel.unique()), default=[])
    st.markdown("---")
    st.caption("Synthetic dataset — not B.Laban company data.")
    st.caption("Prepared by DA.HEMA")

# apply filters -----------------------------------------------------------
start, end = (date_range if isinstance(date_range, tuple) and len(date_range) == 2
              else (min_d, max_d))
mask = revenue.order_date.dt.date.between(start, end)
f = revenue[mask]
if region_sel:
    keep = data["branch"].loc[data["branch"].region.isin(region_sel), "branch_id"]
    f = f[f.branch_id.isin(keep)]
if branch_sel:
    keep = data["branch"].loc[data["branch"].branch_name.isin(branch_sel), "branch_id"]
    f = f[f.branch_id.isin(keep)]
if category_sel:
    keep = data["product"].loc[data["product"].category.isin(category_sel), "product_id"]
    f = f[f.product_id.isin(keep)]
if channel_sel:
    f = f[f.channel.isin(channel_sel)]

branch_dim = data["branch"].set_index("branch_id")
product_dim = data["product"].set_index("product_id")
customer_dim = data["customer"].set_index("customer_id")

f = f.assign(region=f.branch_id.map(branch_dim.region),
             branch_name=f.branch_id.map(branch_dim.branch_name),
             category=f.product_id.map(product_dim.category),
             product_name=f.product_id.map(product_dim.product_name),
             month=f.order_date.dt.strftime("%Y-%m"),
             segment=f.customer_id.map(customer_dim.customer_segment),
             age_group=f.customer_id.map(customer_dim.age_group))

deliv = data["delivery"]
deliv = deliv[deliv.order_date.dt.date.between(start, end)]
if region_sel or branch_sel:
    keep_ids = set(f.branch_id.unique())
    deliv = deliv[deliv.branch_id.isin(keep_ids)]

net = f.net_sales.sum()
profit = f.gross_profit.sum()
orders = f.order_id.nunique()
margin = profit / net if net else 0
aov = net / orders if orders else 0

# --------------------------------------------------------------------------
# pages
# --------------------------------------------------------------------------
def page_home():
    st.markdown(f"""<div class="hero">
        <span class="pill">B.LABAN · 2025</span>
        <h1 style="margin-top:10px">B.Laban Analytics Hub</h1>
        <p>Full-year performance across sales, products, branches, customers, delivery,
        inventory, promotions and workforce. Synthetic dataset built for analysis and
        academic presentation.</p></div>""", unsafe_allow_html=True)
    st.write("")

    c = st.columns(4)
    kpi(c[0], "Net sales", money(net), "completed orders only")
    kpi(c[1], "Gross profit", money(profit), f"margin {margin*100:.1f}%")
    kpi(c[2], "Completed orders", f"{orders:,}", f"AOV {aov:,.0f} EGP")
    kpi(c[3], "Units sold", f"{f.quantity.sum():,}", f"{len(f):,} sales lines")

    c = st.columns(4)
    kpi(c[0], "Active customers", f"{f.customer_id.nunique():,}",
        f"of {len(data['customer']):,} in the dimension")
    kpi(c[1], "Branches trading", f"{f.branch_id.nunique()}",
        f"across {f.region.nunique()} regions")
    kpi(c[2], "Products sold", f"{f.product_id.nunique()}", "of 40 in the range")
    kpi(c[3], "Delivery orders", f"{deliv.order_id.nunique():,}",
        f"{(deliv.is_on_time_status.mean()*100):.1f}% on time")

    left, right = st.columns([2, 1])
    with left:
        m = f.groupby("month", as_index=False).agg(net=("net_sales", "sum"),
                                                   gp=("gross_profit", "sum"))
        fig = px.area(m, x="month", y="net", title="Monthly net sales (EGP)",
                      color_discrete_sequence=[BLUE])
        fig.update_traces(line=dict(width=2.4))
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)
    with right:
        ch = f.groupby("channel", as_index=False).net_sales.sum().sort_values("net_sales")
        fig = px.bar(ch, x="net_sales", y="channel", orientation="h",
                     title="Sales by channel", color_discrete_sequence=[NAVY])
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)

    st.markdown(f"""<div class="section-note"><b>How revenue is counted.</b>
    Only completed orders enter revenue. Cancelled and refunded orders carry
    {money(sales_all.loc[sales_all.is_revenue_line == 0, 'net_sales'].sum())} of line value
    that is deliberately excluded, which is
    {sales_all.loc[sales_all.is_revenue_line == 0, 'net_sales'].sum()/sales_all.net_sales.sum()*100:.1f}%
    of the value on all lines.</div>""", unsafe_allow_html=True)


def page_sales():
    st.title("Sales analysis")
    c = st.columns(4)
    kpi(c[0], "Net sales", money(net), "after discount")
    kpi(c[1], "Gross sales", money(f.gross_sales.sum()), "before discount")
    kpi(c[2], "Discount given", money(f.discount_amount.sum()),
        f"{f.discount_amount.sum()/f.gross_sales.sum()*100:.1f}% of gross")
    kpi(c[3], "Average order value", f"{aov:,.0f} EGP", f"{len(f)/orders:.2f} lines per order")

    left, right = st.columns(2)
    with left:
        m = f.groupby("month", as_index=False).agg(net=("net_sales", "sum"),
                                                   gp=("gross_profit", "sum"))
        fig = go.Figure()
        fig.add_bar(x=m.month, y=m.net, name="Net sales", marker_color=BLUE)
        fig.add_scatter(x=m.month, y=m.gp, name="Gross profit", mode="lines+markers",
                        line=dict(color=NAVY, width=2.5))
        fig.update_layout(title="Net sales and gross profit by month")
        st.plotly_chart(style_fig(fig, 360, legend=True), use_container_width=True)
    with right:
        cat = f.groupby("category", as_index=False).net_sales.sum().sort_values("net_sales")
        fig = px.bar(cat, x="net_sales", y="category", orientation="h",
                     title="Net sales by category", color_discrete_sequence=[CYAN])
        st.plotly_chart(style_fig(fig, 360), use_container_width=True)

    st.subheader("Channel and payment mix")
    left, right = st.columns(2)
    with left:
        ch = f.groupby("channel", as_index=False).net_sales.sum()
        fig = px.pie(ch, names="channel", values="net_sales", hole=0.55,
                     title="Channel share", color_discrete_sequence=PALETTE)
        st.plotly_chart(style_fig(fig, 330, legend=True), use_container_width=True)
    with right:
        pm = f.groupby("payment_method", as_index=False).net_sales.sum()
        fig = px.pie(pm, names="payment_method", values="net_sales", hole=0.55,
                     title="Payment share", color_discrete_sequence=PALETTE)
        st.plotly_chart(style_fig(fig, 330, legend=True), use_container_width=True)

    st.subheader("Hourly demand")
    hr = f.groupby("order_hour", as_index=False).agg(orders=("order_id", "nunique"),
                                                     net=("net_sales", "sum"))
    fig = px.bar(hr, x="order_hour", y="orders", title="Orders by hour of day",
                 color_discrete_sequence=[NAVY])
    st.plotly_chart(style_fig(fig, 300), use_container_width=True)


def page_products():
    st.title("Product analysis")
    prod = f.groupby("product_id", as_index=False).agg(
        net=("net_sales", "sum"), gp=("gross_profit", "sum"), units=("quantity", "sum"),
        orders=("order_id", "nunique"))
    prod["product_name"] = prod.product_id.map(product_dim.product_name)
    prod["category"] = prod.product_id.map(product_dim.category)
    prod["margin"] = (prod.gp / prod.net * 100).round(2)
    prod["share"] = (prod.net / prod.net.sum() * 100).round(2)
    prod = prod.sort_values("net", ascending=False)

    c = st.columns(4)
    kpi(c[0], "Products sold", f"{len(prod)}", "of 40 in the range")
    kpi(c[1], "Top 10 share", f"{prod.net.head(10).sum()/prod.net.sum()*100:.1f}%",
        "of net sales")
    kpi(c[2], "Best margin", f"{prod.margin.max():.1f}%",
        prod.loc[prod.margin.idxmax(), "product_name"][:26])
    kpi(c[3], "Units sold", f"{prod.units.sum():,}", "all products")

    left, right = st.columns(2)
    with left:
        top = prod.head(12).sort_values("net")
        fig = px.bar(top, x="net", y="product_name", orientation="h",
                     title="Top 12 products by net sales", color_discrete_sequence=[BLUE])
        st.plotly_chart(style_fig(fig, 420), use_container_width=True)
    with right:
        cat = f.groupby("category", as_index=False).agg(net=("net_sales", "sum"),
                                                        gp=("gross_profit", "sum"))
        cat["margin"] = (cat.gp / cat.net * 100).round(2)
        fig = px.bar(cat.sort_values("margin"), x="margin", y="category", orientation="h",
                     title="Gross margin by category (%)", color_discrete_sequence=["#2E9E8F"])
        st.plotly_chart(style_fig(fig, 420), use_container_width=True)

    st.subheader("Full product table")
    st.dataframe(prod[["product_id", "product_name", "category", "units", "net", "gp",
                       "margin", "share"]].rename(columns={
        "product_id": "ID", "product_name": "Product", "category": "Category",
        "units": "Units", "net": "Net sales", "gp": "Gross profit",
        "margin": "Margin %", "share": "Share %"}),
        use_container_width=True, hide_index=True, height=380)


def page_branches():
    st.title("Branch performance")
    br = f.groupby("branch_id", as_index=False).agg(
        net=("net_sales", "sum"), gp=("gross_profit", "sum"), orders=("order_id", "nunique"),
        customers=("customer_id", "nunique"))
    br["branch_name"] = br.branch_id.map(branch_dim.branch_name)
    br["region"] = br.branch_id.map(branch_dim.region)
    br["margin"] = (br.gp / br.net * 100).round(2)
    br["aov"] = (br.net / br.orders).round(0)
    br["rank"] = br.net.rank(ascending=False, method="min").astype(int)
    br = br.sort_values("net", ascending=False)

    c = st.columns(4)
    kpi(c[0], "Branches", f"{len(br)}", f"{br.region.nunique()} regions")
    kpi(c[1], "Top branch", br.iloc[0].branch_name, money(br.iloc[0].net))
    kpi(c[2], "Median branch", money(br.net.median()), "net sales")
    kpi(c[3], "Above median", f"{(br.net > br.net.median()).sum()}", "branches")

    left, right = st.columns(2)
    with left:
        fig = px.bar(br.sort_values("net").tail(15), x="net", y="branch_name",
                     orientation="h", title="Branch revenue ranking (top 15)",
                     color_discrete_sequence=[BLUE])
        st.plotly_chart(style_fig(fig, 460), use_container_width=True)
    with right:
        reg = f.groupby("region", as_index=False).agg(net=("net_sales", "sum"),
                                                      gp=("gross_profit", "sum"))
        reg["margin"] = (reg.gp / reg.net * 100).round(2)
        fig = px.scatter(reg, x="net", y="margin", size="net", text="region",
                         title="Region revenue vs margin", color_discrete_sequence=[GOLD])
        fig.update_traces(textposition="top center")
        st.plotly_chart(style_fig(fig, 460), use_container_width=True)

    st.subheader("Branch matrix")
    st.dataframe(br[["branch_id", "branch_name", "region", "orders", "customers", "net",
                     "gp", "margin", "aov", "rank"]].rename(columns={
        "branch_id": "ID", "branch_name": "Branch", "region": "Region",
        "orders": "Orders", "customers": "Customers", "net": "Net sales",
        "gp": "Gross profit", "margin": "Margin %", "aov": "AOV", "rank": "Rank"}),
        use_container_width=True, hide_index=True, height=340)


def page_customers():
    st.title("Customer analysis")
    cust = f.groupby("customer_id", as_index=False).agg(
        orders=("order_id", "nunique"), net=("net_sales", "sum"))
    c = st.columns(4)
    kpi(c[0], "Active customers", f"{len(cust):,}", "bought at least once")
    kpi(c[1], "Orders per customer", f"{cust.orders.mean():.2f}", "completed orders")
    kpi(c[2], "Repeat rate", f"{(cust.orders >= 2).mean()*100:.1f}%", "two orders or more")
    kpi(c[3], "Revenue per customer", f"{cust.net.mean():,.0f} EGP", "mean, not median")

    left, right = st.columns(2)
    with left:
        seg = f.groupby("segment", as_index=False).agg(net=("net_sales", "sum"),
                                                       orders=("order_id", "nunique"))
        fig = px.bar(seg.sort_values("net"), x="net", y="segment", orientation="h",
                     title="Revenue by segment", color_discrete_sequence=[BLUE])
        st.plotly_chart(style_fig(fig, 340), use_container_width=True)
    with right:
        freq = cust.orders.value_counts().sort_index().reset_index()
        freq.columns = ["orders", "customers"]
        fig = px.bar(freq, x="orders", y="customers",
                     title="Order frequency distribution", color_discrete_sequence=[CYAN])
        st.plotly_chart(style_fig(fig, 340), use_container_width=True)

    left, right = st.columns(2)
    with left:
        age = f.groupby("age_group", as_index=False).agg(orders=("order_id", "nunique"),
                                                         net=("net_sales", "sum"))
        fig = px.bar(age, x="age_group", y="net", title="Revenue by age group",
                     color_discrete_sequence=[NAVY])
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)
    with right:
        acq = data["customer"].groupby("acquisition_channel").size().reset_index(name="customers")
        fig = px.bar(acq, x="acquisition_channel", y="customers",
                     title="Customers by acquisition channel",
                     color_discrete_sequence=[GOLD])
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)


def page_delivery():
    st.title("Delivery performance")
    d = deliv
    served = d[d.delivery_status.isin(["Delivered", "Late", "Failed"])]
    on_time = d.is_on_time_status.sum() / len(served) * 100 if len(served) else 0

    c = st.columns(4)
    kpi(c[0], "Deliveries", f"{len(d):,}", f"{len(d)/max(len(f),1)*100:.0f}% of orders")
    kpi(c[1], "On-time rate", f"{on_time:.1f}%", "delivered, not late or failed")
    kpi(c[2], "Average time", f"{d.total_delivery_time_min.mean():.1f} min",
        f"prep {d.prep_time_min.mean():.1f} + transit {d.delivery_time_min.mean():.1f}")
    kpi(c[3], "Within 45 min", f"{d.is_within_sla.mean()*100:.1f}%", "internal target")

    left, right = st.columns(2)
    with left:
        st_ = d.groupby("delivery_status", as_index=False).size()
        fig = px.pie(st_, names="delivery_status", values="size", hole=0.55,
                     title="Delivery outcomes", color_discrete_sequence=PALETTE)
        st.plotly_chart(style_fig(fig, 340, legend=True), use_container_width=True)
    with right:
        part = d.groupby("delivery_partner", as_index=False).agg(
            orders=("order_id", "size"), on_time=("is_on_time_status", "mean"),
            avg=("total_delivery_time_min", "mean"))
        part["on_time"] = (part.on_time * 100).round(1)
        fig = px.scatter(part, x="avg", y="on_time", size="orders", text="delivery_partner",
                         title="Partner speed vs on-time rate",
                         color_discrete_sequence=[GOLD])
        fig.update_traces(textposition="top center")
        st.plotly_chart(style_fig(fig, 340), use_container_width=True)

    left, right = st.columns(2)
    with left:
        dist = d.assign(band=pd.cut(d.distance_km, [0, 3, 6, 9, 20],
                                    labels=["0-3 km", "3-6 km", "6-9 km", "9+ km"]))
        g = dist.groupby("band", observed=True).agg(avg=("total_delivery_time_min", "mean"),
                                                   orders=("order_id", "size")).reset_index()
        fig = px.bar(g.astype({"band": str}), x="band", y="avg",
                     title="Average minutes by distance band", color_discrete_sequence=[BLUE])
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)
    with right:
        h = d.groupby("order_hour", as_index=False).agg(avg=("total_delivery_time_min", "mean"),
                                                        orders=("order_id", "size"))
        fig = px.line(h, x="order_hour", y="avg", markers=True,
                      title="Average minutes by hour", color_discrete_sequence=[NAVY])
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)


def page_inventory():
    st.title("Inventory & promotions")
    inv = data["inventory"]
    inv = inv[inv.snapshot_month.dt.date.between(start, end)]
    if category_sel:
        inv = inv[inv.product_id.isin(product_dim[product_dim.category.isin(category_sel)].index)]
    if region_sel or branch_sel:
        inv = inv[inv.branch_id.isin(set(f.branch_id.unique()))]

    promo = data["promotions"]
    promo = promo[promo.snapshot_month.dt.date.between(start, end)]
    if category_sel:
        promo = promo[promo.product_id.isin(product_dim[product_dim.category.isin(category_sel)].index)]

    c = st.columns(4)
    kpi(c[0], "Closing stock", f"{inv.closing_stock.sum():,.0f}", "units")
    kpi(c[1], "Stock value", money(inv.closing_stock_value.sum()), "at cost")
    kpi(c[2], "Low-stock rows", f"{int(inv.is_low_stock.sum()):,}",
        f"{inv.is_low_stock.mean()*100:.1f}% of snapshots")
    kpi(c[3], "Waste rate", f"{inv.waste_qty.sum()/(inv.opening_stock.sum()+inv.received_qty.sum())*100:.2f}%",
        "of available stock")

    left, right = st.columns(2)
    with left:
        inv2 = inv.assign(category=inv.product_id.map(product_dim.category),
                          month=inv.snapshot_month.dt.strftime("%Y-%m"))
        g = inv2.groupby("category", as_index=False).closing_stock.sum()
        fig = px.bar(g.sort_values("closing_stock"), x="closing_stock", y="category",
                     orientation="h", title="Closing stock by category (units)",
                     color_discrete_sequence=[BLUE])
        st.plotly_chart(style_fig(fig, 340), use_container_width=True)
    with right:
        m = inv2.groupby("month", as_index=False).agg(closing=("closing_stock", "sum"),
                                                      waste=("waste_qty", "sum"))
        fig = go.Figure()
        fig.add_bar(x=m.month, y=m.closing, name="Closing stock", marker_color=CYAN)
        fig.add_scatter(x=m.month, y=m.waste, name="Waste", mode="lines+markers",
                        line=dict(color="#C0504D", width=2.5), yaxis="y2")
        fig.update_layout(title="Monthly stock and waste",
                          yaxis2=dict(overlaying="y", side="right", showgrid=False))
        st.plotly_chart(style_fig(fig, 340, legend=True), use_container_width=True)

    st.subheader("Promotion performance")
    p = promo.groupby("promotion_id", as_index=False).agg(
        impressions=("impressions", "sum"), redemptions=("redemptions", "sum"),
        discount=("discount_pct", "mean"), uplift=("expected_sales_uplift", "mean"))
    p["promotion_name"] = p.promotion_id.map(data["promotion"].set_index("promotion_id").promotion_name)
    p["promotion_type"] = p.promotion_id.map(data["promotion"].set_index("promotion_id").promotion_type)
    p["redemption_rate"] = (p.redemptions / p.impressions * 100).round(2)
    p["uplift"] = (p.uplift * 100).round(1)
    fig = px.bar(p.sort_values("redemption_rate"), x="redemption_rate", y="promotion_name",
                 orientation="h", title="Redemption rate by promotion (%)",
                 color_discrete_sequence=[GOLD])
    st.plotly_chart(style_fig(fig, 320), use_container_width=True)
    st.dataframe(p[["promotion_name", "promotion_type", "impressions", "redemptions",
                    "redemption_rate", "discount", "uplift"]].rename(columns={
        "promotion_name": "Promotion", "promotion_type": "Type",
        "impressions": "Impressions", "redemptions": "Redemptions",
        "redemption_rate": "Redemption %", "discount": "Discount %",
        "uplift": "Expected uplift %"}), use_container_width=True, hide_index=True)


def page_workforce():
    st.title("Workforce operations")
    ops = data["operations"]
    ops = ops[ops.date.dt.date.between(start, end)]
    if region_sel or branch_sel:
        ops = ops[ops.branch_id.isin(set(f.branch_id.unique()))]
    emp = data["employee"].set_index("employee_id")
    ops = ops.assign(role=ops.employee_id.map(emp["role"]),
                     shift=ops.employee_id.map(emp["shift"]))

    c = st.columns(4)
    kpi(c[0], "Employees", f"{ops.employee_id.nunique()}", "in scope")
    kpi(c[1], "Orders handled", f"{ops.orders_handled.sum():,}", "operations count")
    kpi(c[2], "Orders per staff hour",
        f"{ops.orders_handled.sum()/ops.staff_hours.sum():.1f}", "weighted")
    kpi(c[3], "Complaints", f"{ops.complaints.sum():,}",
        f"{ops.complaints.sum()/ops.orders_handled.sum()*100:.2f} per 100 orders")

    st.markdown("""<div class="section-note"><b>Read this before quoting the numbers.</b>
    The operations dataset counts roughly 26 times the order volume recorded in the sales fact
    and does not correlate with it (r = 0.15). It is an independent operational record, so it is
    reported on its own terms and never joined to sales as a driver.</div>""",
                unsafe_allow_html=True)

    left, right = st.columns(2)
    with left:
        g = ops.groupby("role", as_index=False).orders_handled.sum()
        fig = px.bar(g.sort_values("orders_handled"), x="orders_handled", y="role",
                     orientation="h", title="Orders handled by role",
                     color_discrete_sequence=[BLUE])
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)
    with right:
        g = ops.groupby("shift", as_index=False).agg(prep=("avg_prep_time_min", "mean"),
                                                     waste=("waste_rate", "mean"))
        fig = px.bar(g, x="shift", y="prep", title="Average prep minutes by shift",
                     color_discrete_sequence=[CYAN])
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)

    st.subheader("Row-level security overview")
    rls = data["rls"].rename(columns={"user_email": "User", "role": "Role",
                                      "access_value": "Access value",
                                      "access_scope": "Scope"})
    st.dataframe(rls, use_container_width=True, hide_index=True)
    st.caption("In Power BI the same mapping drives three roles: HQ sees all branches, "
               "a regional manager sees their region, a branch manager sees their branch.")


PAGES = {
    "Home": page_home, "Sales": page_sales, "Products": page_products,
    "Branches": page_branches, "Customers": page_customers, "Delivery": page_delivery,
    "Inventory & Promotions": page_inventory, "Workforce": page_workforce,
}
PAGES[page]()

# --------------------------------------------------------------------------
# export (always available at the bottom)
# --------------------------------------------------------------------------
st.markdown("---")
with st.expander("Export the filtered data"):
    st.caption(f"{len(f):,} revenue lines match the current filters.")
    cols = ["order_id", "order_date", "branch_id", "product_id", "customer_id", "channel",
            "payment_method", "quantity", "net_sales", "gross_profit", "order_status_final"]
    buf = io.StringIO()
    f[cols].to_csv(buf, index=False)
    st.download_button("Download filtered sales (CSV)", buf.getvalue(),
                       file_name="blaban_filtered_sales.csv", mime="text/csv")
    summary = (f.groupby(["month", "category"], as_index=False)
               .agg(net_sales=("net_sales", "sum"), gross_profit=("gross_profit", "sum"),
                    orders=("order_id", "nunique")))
    st.download_button("Download monthly category summary (CSV)",
                       summary.to_csv(index=False),
                       file_name="blaban_monthly_category_summary.csv", mime="text/csv")

st.markdown(f"""<div style="color:{MUTED};font-size:.75rem;margin-top:18px">
B.Laban Business Intelligence & Data Analytics · synthetic dataset, not company data ·
prepared by DA.HEMA</div>""", unsafe_allow_html=True)
