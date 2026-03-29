"""Dashboard 04 – Supply Orders 2023-24 | City General Hospital"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import *
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import streamlit as st

page_setup("Supply Orders 2023-24")

DATA_PATH  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "supply_orders_2324.xlsx")
SHEET_NAME = "Supply Orders Details 2023-24"

COL_RENAME = {
    "S.No":                              "sno",
    "MCC No":                            "mcc_no",
    "Brand Name":                        "brand_name",
    "Supply Order No.":                  "order_no",
    "Supply Order Date":                 "order_date",
    "Name of Item/Supply Order No.":     "item_name",
    "Supplier":                          "supplier",
    "Supply Order (Quantity)":           "quantity",
    "Cost (Rs.)":                        "cost",
    "Delivery Challan date":             "challan_date",
    "DTL Date":                          "dtl_date",
    "DTL Receiving Date":                "dtl_recv_date",
    "DTL Report":                        "dtl_report",
}

@st.cache_data
def load_data():
    try:
        df = pd.read_excel(DATA_PATH, sheet_name=SHEET_NAME, header=1, dtype=str)
    except Exception as e:
        st.error(f"Could not load data: {e}")
        return pd.DataFrame()

    df.columns = df.columns.str.strip()
    df = df.rename(columns={k: v for k, v in COL_RENAME.items() if k in df.columns})
    df = df.dropna(how="all")

    df["order_date"]   = pd.to_datetime(df.get("order_date",   pd.Series(dtype=str)), errors="coerce", dayfirst=True)
    df["challan_date"] = pd.to_datetime(df.get("challan_date", pd.Series(dtype=str)), errors="coerce", dayfirst=True)
    df["dtl_date"]     = pd.to_datetime(df.get("dtl_date",     pd.Series(dtype=str)), errors="coerce", dayfirst=True)
    df["dtl_recv_date"]= pd.to_datetime(df.get("dtl_recv_date",pd.Series(dtype=str)), errors="coerce", dayfirst=True)
    df["cost"]         = pd.to_numeric(df.get("cost",          pd.Series(dtype=str)), errors="coerce").fillna(0)
    df["quantity"]     = pd.to_numeric(df.get("quantity",      pd.Series(dtype=str)), errors="coerce").fillna(0)

    df["month_label"]  = df["order_date"].dt.to_period("M").astype(str)

    # DTL status
    if "dtl_recv_date" in df.columns:
        df["dtl_status"] = df["dtl_recv_date"].apply(
            lambda x: "Received" if pd.notna(x) else "Pending"
        )
    else:
        df["dtl_status"] = "Unknown"

    return df

df_raw = load_data()

header(
    "Supply Orders Dashboard – 2023-24",
    "Procurement & supply order analysis for fiscal year 2023-24",
)

if df_raw.empty:
    st.warning("No data available. Please verify the dataset path and sheet name.")
    st.stop()

# ── Sidebar filters ─────────────────────────────────────────────────────────────
st.sidebar.title("Filters")

all_suppliers = sorted(df_raw["supplier"].dropna().unique().tolist()) if "supplier" in df_raw.columns else []
sel_suppliers = st.sidebar.multiselect("Supplier", all_suppliers, default=[])

all_brands = sorted(df_raw["brand_name"].dropna().unique().tolist()) if "brand_name" in df_raw.columns else []
sel_brands = st.sidebar.multiselect("Brand Name", all_brands, default=[])

min_date = df_raw["order_date"].dropna().min().date() if not df_raw["order_date"].isna().all() else pd.Timestamp("2023-07-01").date()
max_date = df_raw["order_date"].dropna().max().date() if not df_raw["order_date"].isna().all() else pd.Timestamp("2024-06-30").date()
date_range = st.sidebar.date_input("Order Date Range",
                                   value=(min_date, max_date),
                                   min_value=min_date, max_value=max_date)

cost_min = float(df_raw["cost"].min())
cost_max = float(df_raw["cost"].max()) if df_raw["cost"].max() > 0 else 1.0
cost_range = st.sidebar.slider("Cost Range (Rs.)", cost_min, cost_max,
                                (cost_min, cost_max), format="%.0f")

# ── Apply filters ───────────────────────────────────────────────────────────────
df = df_raw.copy()
if sel_suppliers:
    df = df[df["supplier"].isin(sel_suppliers)]
if sel_brands:
    df = df[df["brand_name"].isin(sel_brands)]
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    df = df[(df["order_date"] >= pd.Timestamp(date_range[0])) &
            (df["order_date"] <= pd.Timestamp(date_range[1]))]
df = df[(df["cost"] >= cost_range[0]) & (df["cost"] <= cost_range[1])]

if df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ── KPI row ─────────────────────────────────────────────────────────────────────
total_orders     = len(df)
total_cost       = df["cost"].sum()
unique_suppliers = df["supplier"].nunique() if "supplier" in df.columns else 0
pending_dtl      = (df["dtl_status"] == "Pending").sum() if "dtl_status" in df.columns else 0

kpi_row([
    ("Total Orders",      f"{total_orders:,}",          "Supply orders",             BRAND),
    ("Total Cost",        f"Rs. {total_cost:,.0f}",     "Sum of all costs",          ACCENT),
    ("Unique Suppliers",  f"{unique_suppliers}",         "Distinct vendors",          OK),
    ("Pending DTL",       f"{pending_dtl}",              "Awaiting DTL report",       WARN),
])

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts 1 & 2 side-by-side ───────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    section("Top Suppliers by Cost")
    if "supplier" in df.columns:
        top_sup = (
            df.groupby("supplier")["cost"].sum()
            .reset_index()
            .sort_values("cost", ascending=False)
            .head(12)
        )
        fig1 = px.bar(
            top_sup, x="cost", y="supplier", orientation="h",
            title="Top Suppliers – Total Cost (Rs.)",
            color="cost", color_continuous_scale=[[0, ACCENT], [1, BRAND]],
            labels={"supplier": "Supplier", "cost": "Cost (Rs.)"},
        )
        fig1.update_layout(yaxis={"categoryorder": "total ascending"},
                           coloraxis_showscale=False, height=440)
        st.plotly_chart(fig1, use_container_width=True)

with col_b:
    section("Top Items by Cost")
    if "item_name" in df.columns:
        top_items = (
            df.groupby("item_name")["cost"].sum()
            .reset_index()
            .sort_values("cost", ascending=False)
            .head(12)
        )
        fig2 = px.bar(
            top_items, x="cost", y="item_name", orientation="h",
            title="Top Items – Total Cost (Rs.)",
            color="cost", color_continuous_scale=[[0, ORANGE], [1, WARN]],
            labels={"item_name": "Item", "cost": "Cost (Rs.)"},
        )
        fig2.update_layout(yaxis={"categoryorder": "total ascending"},
                           coloraxis_showscale=False, height=440)
        st.plotly_chart(fig2, use_container_width=True)

# ── Chart 3: Monthly order trend ────────────────────────────────────────────────
section("Monthly Order Trend")
monthly = (
    df.dropna(subset=["order_date"])
    .groupby("month_label")
    .agg(Orders=("cost", "count"), TotalCost=("cost", "sum"))
    .reset_index()
    .sort_values("month_label")
)
fig3 = px.line(monthly, x="month_label", y="Orders",
               title="Monthly Number of Supply Orders",
               markers=True, color_discrete_sequence=[ACCENT])
fig3.update_traces(line_width=2.5)
fig3.update_layout(height=380, xaxis_tickangle=-30,
                   xaxis_title="Month", yaxis_title="Order Count")
st.plotly_chart(fig3, use_container_width=True)

# ── Charts 4 & 5 side-by-side ───────────────────────────────────────────────────
col_c, col_d = st.columns(2)

with col_c:
    section("DTL Status Distribution")
    if "dtl_status" in df.columns:
        dtl_counts = df["dtl_status"].value_counts().reset_index()
        dtl_counts.columns = ["DTL Status", "Count"]
        fig4 = px.pie(dtl_counts, names="DTL Status", values="Count",
                      title="DTL Received vs Pending",
                      color="DTL Status",
                      color_discrete_map={"Received": OK, "Pending": WARN, "Unknown": "#aaa"},
                      hole=0.4)
        fig4.update_layout(height=400)
        st.plotly_chart(fig4, use_container_width=True)

with col_d:
    section("Brand Comparison by Cost")
    if "brand_name" in df.columns:
        brand_cost = (
            df.groupby("brand_name")["cost"].sum()
            .reset_index()
            .sort_values("cost", ascending=False)
            .head(12)
        )
        fig5 = px.bar(brand_cost, x="brand_name", y="cost",
                      title="Top Brands – Total Cost (Rs.)",
                      color="cost",
                      color_continuous_scale=[[0, PURPLE], [1, BRAND]],
                      labels={"brand_name": "Brand", "cost": "Cost (Rs.)"})
        fig5.update_layout(height=400, coloraxis_showscale=False, xaxis_tickangle=-35)
        st.plotly_chart(fig5, use_container_width=True)

# ── Data table & download ────────────────────────────────────────────────────────
section("Filtered Supply Orders")
display_df = df.copy()
for col in ["order_date", "challan_date", "dtl_date", "dtl_recv_date"]:
    if col in display_df.columns:
        display_df[col] = display_df[col].dt.strftime("%Y-%m-%d")
st.dataframe(display_df.reset_index(drop=True), use_container_width=True, height=420)
download_btn(display_df, "supply_orders_2324_filtered.csv")

if __name__ == "__main__":
    pass
