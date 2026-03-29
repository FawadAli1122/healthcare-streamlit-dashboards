"""Dashboard 05 – Supply Orders Accountability Review | City General Hospital"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import *
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import streamlit as st

page_setup("Supply Orders – Accountability Review")

DATA_PATH  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "supply_orders_review.xlsx")
SHEET_NAME = "Supply Orders Details"

COL_RENAME = {
    "S.No":                   "sno",
    "MCC No":                 "mcc_no",
    "Brand Name":             "brand_name",
    "Supply Order No.":       "order_no",
    "Supply Order Date":      "order_date",
    "Name of Item":           "item_name",
    "Supplier":               "supplier",
    "Quantity":               "quantity",
    "Cost(Rs.)":              "cost",
    "Delivery Challan date":  "challan_date",
    "Invoices":               "invoices",
    "Inspection Report":      "inspection_report",
    "DTL":                    "dtl",
    "Supply Status":          "supply_status",
    "Bill/Payment Status":    "payment_status",
    "Consumed":               "consumed",
    "Balance":                "balance",
}

@st.cache_data
def load_data():
    try:
        df = pd.read_excel(DATA_PATH, sheet_name=SHEET_NAME, header=2, dtype=str)
    except Exception as e:
        st.error(f"Could not load data: {e}")
        return pd.DataFrame()

    df.columns = df.columns.str.strip()
    df = df.rename(columns={k: v for k, v in COL_RENAME.items() if k in df.columns})
    df = df.dropna(how="all")

    df["order_date"]   = pd.to_datetime(df.get("order_date",   pd.Series(dtype=str)), errors="coerce", dayfirst=True)
    df["challan_date"] = pd.to_datetime(df.get("challan_date", pd.Series(dtype=str)), errors="coerce", dayfirst=True)
    df["cost"]         = pd.to_numeric(df.get("cost",     pd.Series(dtype=str)), errors="coerce").fillna(0)
    df["quantity"]     = pd.to_numeric(df.get("quantity", pd.Series(dtype=str)), errors="coerce").fillna(0)
    df["consumed"]     = pd.to_numeric(df.get("consumed", pd.Series(dtype=str)), errors="coerce")
    df["balance"]      = pd.to_numeric(df.get("balance",  pd.Series(dtype=str)), errors="coerce")

    df["month_label"]  = df["order_date"].dt.to_period("M").astype(str)

    # Normalize status fields
    if "supply_status" in df.columns:
        df["supply_status"] = df["supply_status"].str.strip().str.title().fillna("Unknown")
    else:
        df["supply_status"] = "Unknown"

    if "payment_status" in df.columns:
        df["payment_status"] = df["payment_status"].str.strip().str.title().fillna("Unknown")
    else:
        df["payment_status"] = "Unknown"

    return df

df_raw = load_data()

header(
    "Supply Orders Dashboard – Accountability Review",
    "Comprehensive supply order record for accountability review",
)

if df_raw.empty:
    st.warning("No data available. Please verify the dataset path and sheet name.")
    st.stop()

# ── Sidebar filters ─────────────────────────────────────────────────────────────
st.sidebar.title("Filters")

supply_statuses = sorted(df_raw["supply_status"].dropna().unique().tolist())
sel_supply_status = st.sidebar.multiselect("Supply Status", supply_statuses, default=[])

payment_statuses = sorted(df_raw["payment_status"].dropna().unique().tolist())
sel_payment_status = st.sidebar.multiselect("Payment Status", payment_statuses, default=[])

all_suppliers = sorted(df_raw["supplier"].dropna().unique().tolist()) if "supplier" in df_raw.columns else []
sel_suppliers = st.sidebar.multiselect("Supplier", all_suppliers, default=[])

min_date = df_raw["order_date"].dropna().min().date() if not df_raw["order_date"].isna().all() else pd.Timestamp("2023-07-01").date()
max_date = df_raw["order_date"].dropna().max().date() if not df_raw["order_date"].isna().all() else pd.Timestamp("2024-06-30").date()
date_range = st.sidebar.date_input("Order Date Range",
                                   value=(min_date, max_date),
                                   min_value=min_date, max_value=max_date)

# ── Apply filters ───────────────────────────────────────────────────────────────
df = df_raw.copy()
if sel_supply_status:
    df = df[df["supply_status"].isin(sel_supply_status)]
if sel_payment_status:
    df = df[df["payment_status"].isin(sel_payment_status)]
if sel_suppliers:
    df = df[df["supplier"].isin(sel_suppliers)]
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    df = df[(df["order_date"] >= pd.Timestamp(date_range[0])) &
            (df["order_date"] <= pd.Timestamp(date_range[1]))]

if df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ── KPI row ─────────────────────────────────────────────────────────────────────
total_orders  = len(df)
total_value   = df["cost"].sum()

received_mask = df["supply_status"].str.contains("Received|Complete|Done", case=False, na=False)
received_pct  = round(received_mask.sum() / total_orders * 100, 1) if total_orders > 0 else 0.0

pending_pay_mask = df["payment_status"].str.contains("Pending|Due|Unpaid", case=False, na=False)
pending_payments = pending_pay_mask.sum()

kpi_row([
    ("Total Orders",       f"{total_orders:,}",          "Supply orders",             BRAND),
    ("Total Value",        f"Rs. {total_value:,.0f}",    "Sum of all costs",          ACCENT),
    ("Received %",         f"{received_pct}%",           "Orders received",           OK),
    ("Pending Payments",   f"{pending_payments}",        "Payments awaited",          WARN),
])

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts 1 & 2 side-by-side ───────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    section("Supply Status Breakdown")
    ss_counts = df["supply_status"].value_counts().reset_index()
    ss_counts.columns = ["Supply Status", "Count"]
    color_map_ss = {}
    for s in ss_counts["Supply Status"]:
        sl = s.lower()
        if "receiv" in sl or "complet" in sl or "done" in sl:
            color_map_ss[s] = OK
        elif "partial" in sl:
            color_map_ss[s] = ORANGE
        else:
            color_map_ss[s] = WARN
    fig1 = px.bar(ss_counts, x="Supply Status", y="Count",
                  title="Orders by Supply Status",
                  color="Supply Status",
                  color_discrete_map=color_map_ss)
    fig1.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig1, use_container_width=True)

with col_b:
    section("Payment Status Breakdown")
    ps_counts = df["payment_status"].value_counts().reset_index()
    ps_counts.columns = ["Payment Status", "Count"]
    color_map_ps = {}
    for s in ps_counts["Payment Status"]:
        sl = s.lower()
        if "paid" in sl and "un" not in sl:
            color_map_ps[s] = OK
        elif "pending" in sl or "due" in sl or "unpaid" in sl:
            color_map_ps[s] = WARN
        else:
            color_map_ps[s] = ORANGE
    fig2 = px.bar(ps_counts, x="Payment Status", y="Count",
                  title="Orders by Payment Status",
                  color="Payment Status",
                  color_discrete_map=color_map_ps)
    fig2.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

# ── Chart 3: Top suppliers by value ─────────────────────────────────────────────
section("Top Suppliers by Total Value")
if "supplier" in df.columns:
    top_sup = (
        df.groupby("supplier")["cost"].sum()
        .reset_index()
        .sort_values("cost", ascending=False)
        .head(12)
    )
    fig3 = px.bar(
        top_sup, x="cost", y="supplier", orientation="h",
        title="Top Suppliers – Total Value (Rs.)",
        color="cost", color_continuous_scale=[[0, ACCENT], [1, BRAND]],
        labels={"supplier": "Supplier", "cost": "Value (Rs.)"},
    )
    fig3.update_layout(yaxis={"categoryorder": "total ascending"},
                       coloraxis_showscale=False, height=480)
    st.plotly_chart(fig3, use_container_width=True)

# ── Charts 4 & 5 side-by-side ───────────────────────────────────────────────────
col_c, col_d = st.columns(2)

with col_c:
    section("Consumed vs Balance")
    consumed_total = df["consumed"].dropna().sum()
    balance_total  = df["balance"].dropna().sum()
    if consumed_total > 0 or balance_total > 0:
        cb_data = pd.DataFrame({
            "Category": ["Consumed", "Balance"],
            "Value":    [consumed_total, balance_total],
        })
        fig4 = px.pie(cb_data, names="Category", values="Value",
                      title="Consumed vs Remaining Balance",
                      color="Category",
                      color_discrete_map={"Consumed": OK, "Balance": ORANGE},
                      hole=0.4)
        fig4.update_layout(height=400)
        st.plotly_chart(fig4, use_container_width=True)
    else:
        st.info("No consumed / balance data available for this selection.")

with col_d:
    section("Monthly Order Trend")
    monthly = (
        df.dropna(subset=["order_date"])
        .groupby("month_label")
        .agg(Orders=("cost", "count"), TotalCost=("cost", "sum"))
        .reset_index()
        .sort_values("month_label")
    )
    fig5 = px.line(monthly, x="month_label", y="Orders",
                   title="Monthly Number of Orders",
                   markers=True, color_discrete_sequence=[ACCENT])
    fig5.update_traces(line_width=2.5)
    fig5.update_layout(height=400, xaxis_tickangle=-30,
                       xaxis_title="Month", yaxis_title="Order Count")
    st.plotly_chart(fig5, use_container_width=True)

# ── Chart 6: Top items by cost (horizontal bar) ──────────────────────────────────
section("Top Items by Cost")
if "item_name" in df.columns:
    top_items = (
        df.groupby("item_name")["cost"].sum()
        .reset_index()
        .sort_values("cost", ascending=False)
        .head(15)
    )
    fig6 = px.bar(
        top_items, x="cost", y="item_name", orientation="h",
        title="Top 15 Items – Total Cost (Rs.)",
        color="cost", color_continuous_scale=[[0, PURPLE], [1, BRAND]],
        labels={"item_name": "Item", "cost": "Cost (Rs.)"},
    )
    fig6.update_layout(yaxis={"categoryorder": "total ascending"},
                       coloraxis_showscale=False, height=520)
    st.plotly_chart(fig6, use_container_width=True)

# ── Data table with color coding & download ──────────────────────────────────────
section("Filtered Supply Orders (Color-coded by Status)")

display_df = df.copy()
for col in ["order_date", "challan_date"]:
    if col in display_df.columns:
        display_df[col] = display_df[col].dt.strftime("%Y-%m-%d")

def highlight_status(row):
    """Color rows by supply status."""
    supply = str(row.get("supply_status", "")).lower()
    if "receiv" in supply or "complet" in supply or "done" in supply:
        bg = "background-color: #d4edda; color: #155724"
    elif "pending" in supply or "partial" in supply:
        bg = "background-color: #fff3cd; color: #856404"
    else:
        bg = "background-color: #f8d7da; color: #721c24"
    return [bg] * len(row)

cols_show = [c for c in [
    "sno", "order_no", "order_date", "item_name", "brand_name",
    "supplier", "quantity", "cost", "supply_status", "payment_status",
    "consumed", "balance", "dtl"
] if c in display_df.columns]

try:
    styled = (
        display_df[cols_show]
        .reset_index(drop=True)
        .style.apply(highlight_status, axis=1)
    )
    st.dataframe(styled, use_container_width=True, height=480)
except Exception:
    st.dataframe(display_df[cols_show].reset_index(drop=True),
                 use_container_width=True, height=480)

download_btn(display_df[cols_show], "supply_review_filtered.csv")

if __name__ == "__main__":
    pass
