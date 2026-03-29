"""Dashboard 03 – Supply Orders 2022-23 | City General Hospital"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import *
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import streamlit as st

page_setup("Supply Orders 2022-23")

DATA_PATH  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "supply_orders_2223.xlsx")
SHEET_NAME = "SupplyOrder 2022-23"

COL_RENAME = {
    "S.No":                 "sno",
    "Supply Order No.":     "order_no",
    "Dated":                "dated",
    "Supply Type":          "supply_type",
    "Type of Procurement":  "procurement_type",
    "Name of Supply Item":  "item_name",
    "Quantity":             "quantity",
    "Supplier":             "supplier",
    "Amount":               "amount",
    "DTL":                  "dtl",
    "Remarks":              "remarks",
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

    df["dated"]    = pd.to_datetime(df.get("dated",    pd.Series(dtype=str)), errors="coerce", dayfirst=True)
    df["amount"]   = pd.to_numeric(df.get("amount",    pd.Series(dtype=str)), errors="coerce").fillna(0)
    df["quantity"] = pd.to_numeric(df.get("quantity",  pd.Series(dtype=str)), errors="coerce").fillna(0)

    df["month_label"] = df["dated"].dt.to_period("M").astype(str)
    return df

df_raw = load_data()

header(
    "Supply Orders Dashboard – 2022-23",
    "Procurement & supply order analysis for fiscal year 2022-23",
)

if df_raw.empty:
    st.warning("No data available. Please verify the dataset path and sheet name.")
    st.stop()

# ── Sidebar filters ─────────────────────────────────────────────────────────────
st.sidebar.title("Filters")

supply_types = sorted(df_raw["supply_type"].dropna().unique().tolist()) if "supply_type" in df_raw.columns else []
sel_supply   = st.sidebar.multiselect("Supply Type", supply_types, default=[])

proc_types  = sorted(df_raw["procurement_type"].dropna().unique().tolist()) if "procurement_type" in df_raw.columns else []
sel_proc    = st.sidebar.multiselect("Procurement Type", proc_types, default=[])

all_suppliers = sorted(df_raw["supplier"].dropna().unique().tolist()) if "supplier" in df_raw.columns else []
sel_suppliers = st.sidebar.multiselect("Supplier", all_suppliers, default=[])

amt_min = float(df_raw["amount"].min())
amt_max = float(df_raw["amount"].max()) if df_raw["amount"].max() > 0 else 1.0
amt_range = st.sidebar.slider("Amount Range (Rs.)", amt_min, amt_max,
                               (amt_min, amt_max), format="%.0f")

# ── Apply filters ───────────────────────────────────────────────────────────────
df = df_raw.copy()
if sel_supply:
    df = df[df["supply_type"].isin(sel_supply)]
if sel_proc:
    df = df[df["procurement_type"].isin(sel_proc)]
if sel_suppliers:
    df = df[df["supplier"].isin(sel_suppliers)]
df = df[(df["amount"] >= amt_range[0]) & (df["amount"] <= amt_range[1])]

if df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ── KPI row ─────────────────────────────────────────────────────────────────────
total_orders    = len(df)
total_value     = df["amount"].sum()
unique_suppliers = df["supplier"].nunique() if "supplier" in df.columns else 0
unique_items    = df["item_name"].nunique() if "item_name" in df.columns else 0

kpi_row([
    ("Total Orders",      f"{total_orders:,}",             "Supply orders",             BRAND),
    ("Total Value",       f"Rs. {total_value:,.0f}",       "Sum of all amounts",        ACCENT),
    ("Unique Suppliers",  f"{unique_suppliers}",            "Distinct vendors",          OK),
    ("Unique Items",      f"{unique_items}",                "Distinct supply items",     ORANGE),
])

st.markdown("<br>", unsafe_allow_html=True)

# ── Chart 1: Top 10 suppliers by amount ─────────────────────────────────────────
section("Top 10 Suppliers by Total Amount")
if "supplier" in df.columns:
    top_sup = (
        df.groupby("supplier")["amount"].sum()
        .reset_index()
        .sort_values("amount", ascending=False)
        .head(10)
    )
    fig1 = px.bar(
        top_sup, x="amount", y="supplier", orientation="h",
        title="Top 10 Suppliers – Total Amount (Rs.)",
        color="amount", color_continuous_scale=[[0, ACCENT], [1, BRAND]],
        labels={"supplier": "Supplier", "amount": "Amount (Rs.)"},
    )
    fig1.update_layout(yaxis={"categoryorder": "total ascending"},
                       coloraxis_showscale=False, height=480)
    st.plotly_chart(fig1, use_container_width=True)

# ── Charts 2 & 5 side-by-side ───────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    section("Supply Type Breakdown")
    if "supply_type" in df.columns:
        st_counts = df["supply_type"].value_counts().reset_index()
        st_counts.columns = ["Supply Type", "Count"]
        fig2 = px.pie(st_counts, names="Supply Type", values="Count",
                      title="Orders by Supply Type",
                      color_discrete_sequence=PALETTE,
                      hole=0.4)
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True)

with col_b:
    section("Monthly Order Trend")
    if "dated" in df.columns:
        monthly = (
            df.dropna(subset=["dated"])
            .groupby("month_label")
            .agg(Orders=("amount", "count"), Value=("amount", "sum"))
            .reset_index()
            .sort_values("month_label")
        )
        fig5 = px.bar(monthly, x="month_label", y="Orders",
                      title="Orders per Month",
                      color="Value",
                      color_continuous_scale=[[0, ACCENT], [1, BRAND]],
                      labels={"month_label": "Month", "Orders": "No. of Orders"})
        fig5.update_layout(height=400, coloraxis_showscale=False, xaxis_tickangle=-30)
        st.plotly_chart(fig5, use_container_width=True)

# ── Chart 3: Top 15 items by amount ─────────────────────────────────────────────
section("Top 15 Supply Items by Amount")
if "item_name" in df.columns:
    top_items = (
        df.groupby("item_name")["amount"].sum()
        .reset_index()
        .sort_values("amount", ascending=False)
        .head(15)
    )
    fig3 = px.bar(
        top_items, x="amount", y="item_name", orientation="h",
        title="Top 15 Items – Total Value (Rs.)",
        color="amount", color_continuous_scale=[[0, ORANGE], [1, WARN]],
        labels={"item_name": "Item", "amount": "Amount (Rs.)"},
    )
    fig3.update_layout(yaxis={"categoryorder": "total ascending"},
                       coloraxis_showscale=False, height=520)
    st.plotly_chart(fig3, use_container_width=True)

# ── Chart 4: Quantity vs Amount scatter ─────────────────────────────────────────
section("Quantity vs Amount")
scatter_df = df[(df["quantity"] > 0) & (df["amount"] > 0)].copy()
if not scatter_df.empty:
    fig4 = px.scatter(
        scatter_df, x="quantity", y="amount",
        title="Quantity vs Amount (per order)",
        color="supply_type" if "supply_type" in scatter_df.columns else None,
        hover_data=["item_name"] if "item_name" in scatter_df.columns else None,
        color_discrete_sequence=PALETTE,
        labels={"quantity": "Quantity", "amount": "Amount (Rs.)"},
    )
    fig4.update_layout(height=440)
    st.plotly_chart(fig4, use_container_width=True)
else:
    st.info("Insufficient quantity/amount data for scatter plot.")

# ── Data table & download ────────────────────────────────────────────────────────
section("Filtered Supply Orders")
display_df = df.copy()
if "dated" in display_df.columns:
    display_df["dated"] = display_df["dated"].dt.strftime("%Y-%m-%d")
st.dataframe(display_df.reset_index(drop=True), use_container_width=True, height=420)
download_btn(display_df, "supply_orders_2223_filtered.csv")

if __name__ == "__main__":
    pass
