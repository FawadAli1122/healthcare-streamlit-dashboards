"""Dashboard 01 – Attendance Analysis | City General Hospital"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import *
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import streamlit as st

page_setup("Attendance Dashboard")

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "attendance.xlsx")

# ── Load data ──────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    try:
        df = pd.read_excel(DATA_PATH, sheet_name="Sheet1", dtype=str)
    except Exception as e:
        st.error(f"Could not load data: {e}")
        return pd.DataFrame()

    df.columns = df.columns.str.strip()
    rename = {
        "AC-No.": "ac_no",
        "No.":    "cnic",
        "Name":   "Name",
        "Date":   "Date",
        "Time":   "Time",
        "State":  "State",
    }
    df = df.rename(columns={k: v for k, v in rename.items() if k in df.columns})

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Time"] = pd.to_datetime(df["Time"], errors="coerce", format="%H:%M:%S")
    df["Hour"] = df["Time"].dt.hour
    df["State"] = df["State"].str.strip()
    df = df.dropna(subset=["Date"])
    return df

df_raw = load_data()

header(
    "Attendance Analysis Dashboard",
    "Employee attendance records – Check-In / Check-Out tracking",
)

if df_raw.empty:
    st.warning("No data available. Please verify the dataset path.")
    st.stop()

# ── Sidebar filters ─────────────────────────────────────────────────────────────
st.sidebar.title("Filters")

all_names = sorted(df_raw["Name"].dropna().unique().tolist())
sel_names = st.sidebar.multiselect("Employee Name", all_names, default=[])

min_date = df_raw["Date"].min().date()
max_date = df_raw["Date"].max().date()
date_range = st.sidebar.date_input("Date Range", value=(min_date, max_date),
                                   min_value=min_date, max_value=max_date)

state_opt = st.sidebar.radio("State", ["Both", "C/In", "C/Out"])

# ── Apply filters ───────────────────────────────────────────────────────────────
df = df_raw.copy()
if sel_names:
    df = df[df["Name"].isin(sel_names)]

if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start_dt = pd.Timestamp(date_range[0])
    end_dt   = pd.Timestamp(date_range[1])
    df = df[(df["Date"] >= start_dt) & (df["Date"] <= end_dt)]

if state_opt != "Both":
    df = df[df["State"] == state_opt]

if df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ── KPI row ─────────────────────────────────────────────────────────────────────
total_employees  = df["Name"].nunique()
total_records    = len(df)
working_days_per = (
    df[df["State"] == "C/In"]
    .groupby("Name")["Date"]
    .nunique()
)
avg_working_days = round(working_days_per.mean(), 1) if not working_days_per.empty else 0
daily_count      = df.groupby("Date").size()
peak_day         = daily_count.idxmax().strftime("%d %b %Y") if not daily_count.empty else "N/A"
peak_val         = int(daily_count.max()) if not daily_count.empty else 0

kpi_row([
    ("Total Employees",    f"{total_employees:,}",        "Unique staff",              BRAND),
    ("Total Records",      f"{total_records:,}",          "Check-in + Check-out",      ACCENT),
    ("Avg Working Days",   f"{avg_working_days}",         "Per employee (C/In days)",  OK),
    ("Peak Attendance Day",peak_day,                      f"{peak_val} records",        ORANGE),
])

st.markdown("<br>", unsafe_allow_html=True)

# ── Chart 1: Top 25 employees by working days ────────────────────────────────────
section("Top 25 Employees by Working Days")
cin_df = df[df["State"] == "C/In"].copy()
if not cin_df.empty:
    top25 = (
        cin_df.groupby("Name")["Date"]
        .nunique()
        .reset_index()
        .rename(columns={"Date": "Working Days"})
        .sort_values("Working Days", ascending=False)
        .head(25)
    )
    fig1 = px.bar(
        top25, x="Working Days", y="Name", orientation="h",
        color="Working Days",
        color_continuous_scale=[[0, ACCENT], [1, BRAND]],
        title="Top 25 Employees – Working Days",
        labels={"Name": "Employee", "Working Days": "Days Present"},
    )
    fig1.update_layout(yaxis={"categoryorder": "total ascending"},
                       coloraxis_showscale=False, height=560)
    st.plotly_chart(fig1, use_container_width=True)
else:
    st.info("No C/In records to display.")

# ── Charts 2 & 3 side-by-side ───────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    section("Daily Attendance Trend")
    daily = df.groupby(df["Date"].dt.date).size().reset_index()
    daily.columns = ["Date", "Records"]
    fig2 = px.line(
        daily, x="Date", y="Records",
        title="Daily Attendance Count",
        markers=True, color_discrete_sequence=[ACCENT],
    )
    fig2.update_traces(line_width=2.5)
    fig2.update_layout(height=380)
    st.plotly_chart(fig2, use_container_width=True)

with col_b:
    section("C/In vs C/Out Split")
    state_counts = df["State"].value_counts().reset_index()
    state_counts.columns = ["State", "Count"]
    fig3 = px.pie(
        state_counts, names="State", values="Count",
        title="Check-In vs Check-Out",
        color_discrete_sequence=[OK, WARN],
        hole=0.4,
    )
    fig3.update_layout(height=380)
    st.plotly_chart(fig3, use_container_width=True)

# ── Charts 4 & 5 side-by-side ───────────────────────────────────────────────────
col_c, col_d = st.columns(2)

with col_c:
    section("Distribution of Working Days per Employee")
    wd_dist = (
        df[df["State"] == "C/In"]
        .groupby("Name")["Date"]
        .nunique()
        .reset_index()
        .rename(columns={"Date": "Working Days"})
    )
    if not wd_dist.empty:
        fig4 = px.histogram(
            wd_dist, x="Working Days",
            nbins=20,
            title="Working Days Distribution",
            color_discrete_sequence=[PURPLE],
        )
        fig4.update_layout(height=380, bargap=0.05)
        st.plotly_chart(fig4, use_container_width=True)
    else:
        st.info("No data for histogram.")

with col_d:
    section("Hourly Arrival Time Distribution")
    cin_hours = df[(df["State"] == "C/In") & df["Hour"].notna()].copy()
    if not cin_hours.empty:
        hour_counts = cin_hours.groupby("Hour").size().reset_index(name="Count")
        fig5 = px.bar(
            hour_counts, x="Hour", y="Count",
            title="Arrivals by Hour of Day (C/In)",
            color="Count",
            color_continuous_scale=[[0, ACCENT], [1, BRAND]],
            labels={"Hour": "Hour (24h)", "Count": "Check-ins"},
        )
        fig5.update_layout(height=380, coloraxis_showscale=False)
        st.plotly_chart(fig5, use_container_width=True)
    else:
        st.info("No time data available.")

# ── Data table & download ────────────────────────────────────────────────────────
section("Filtered Attendance Records")
search = st.text_input("Search by employee name", "")
display_df = df.copy()
display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
display_df["Time"] = display_df["Time"].dt.strftime("%H:%M:%S").fillna("N/A")

if search:
    display_df = display_df[display_df["Name"].str.contains(search, case=False, na=False)]

st.dataframe(display_df.reset_index(drop=True), use_container_width=True, height=420)
download_btn(display_df, "attendance_filtered.csv")

if __name__ == "__main__":
    pass
