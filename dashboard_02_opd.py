"""Dashboard 02 – OPD Patient Analysis | City General Hospital"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import *
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import streamlit as st

page_setup("OPD Dashboard")

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "opd_data.xlsx")

COL_MAP = {
    "TIME":                                       "time_frac",
    "TBL_CENTRAL_REGISTRATION_PTNAM":             "patient_name",
    "TBL_CENTRAL_REGISTRATION_RDATE":             "reg_date",
    "ADMISSIONNO":                                "admission_no",
    "GN":                                         "gender_age",
    "TBL_CENTRAL_REGISTRATION_FNAME":             "father_name",
    "UPPER_TBL_CENTRAL_REGISTRATION":             "department",
    "TBL_CENTRAL_REGISTRATION_ADDRE":             "address",
    "TBL_CENTRAL_REGISTRATION_AGE":               "age",
    "SNO":                                        "sno",
    "DMY":                                        "age_type",
    "UNAME":                                      "username",
    "AMOUNT":                                     "amount",
}

AGE_BINS   = [0, 5, 13, 18, 30, 50, 65, 200]
AGE_LABELS = ["0-4", "5-12", "13-17", "18-29", "30-49", "50-64", "65+"]

@st.cache_data
def load_data():
    try:
        df = pd.read_excel(DATA_PATH, sheet_name="Sheet1", header=0, dtype=str)
    except Exception as e:
        st.error(f"Could not load data: {e}")
        return pd.DataFrame()

    df.columns = df.columns.str.strip()
    df = df.rename(columns={k: v for k, v in COL_MAP.items() if k in df.columns})

    df["reg_date"] = pd.to_datetime(df.get("reg_date", pd.Series(dtype=str)),
                                    errors="coerce", dayfirst=True)
    df["age"]    = pd.to_numeric(df.get("age",    pd.Series(dtype=str)), errors="coerce")
    df["amount"] = pd.to_numeric(df.get("amount", pd.Series(dtype=str)), errors="coerce").fillna(0)

    # Extract gender from gender_age column (typical format: M/25 or F/30)
    if "gender_age" in df.columns:
        df["gender"] = df["gender_age"].str.extract(r"^([MmFf])", expand=False).str.upper()
        df["gender"] = df["gender"].fillna("Unknown")
    else:
        df["gender"] = "Unknown"

    df["age_group"] = pd.cut(df["age"], bins=AGE_BINS, labels=AGE_LABELS,
                             right=False, include_lowest=True)
    df["month_label"] = df["reg_date"].dt.strftime("%b %Y")
    return df

df_raw = load_data()

header(
    "OPD Patient Registration Dashboard",
    "Outpatient Department – October & November patient records",
)

if df_raw.empty:
    st.warning("No data available. Please verify the dataset path.")
    st.stop()

# ── Sidebar filters ─────────────────────────────────────────────────────────────
st.sidebar.title("Filters")

all_depts = sorted(df_raw["department"].dropna().unique().tolist()) if "department" in df_raw.columns else []
sel_depts = st.sidebar.multiselect("Department", all_depts, default=[])

min_date = df_raw["reg_date"].dropna().min().date() if not df_raw["reg_date"].isna().all() else pd.Timestamp("2023-10-01").date()
max_date = df_raw["reg_date"].dropna().max().date() if not df_raw["reg_date"].isna().all() else pd.Timestamp("2023-11-30").date()
date_range = st.sidebar.date_input("Registration Date Range",
                                   value=(min_date, max_date),
                                   min_value=min_date, max_value=max_date)

gender_opts = ["All"] + sorted(df_raw["gender"].dropna().unique().tolist())
sel_gender  = st.sidebar.selectbox("Gender", gender_opts)

age_min_val = int(df_raw["age"].dropna().min()) if not df_raw["age"].isna().all() else 0
age_max_val = int(df_raw["age"].dropna().max()) if not df_raw["age"].isna().all() else 120
age_rng = st.sidebar.slider("Age Range", age_min_val, age_max_val,
                             (age_min_val, age_max_val))

# ── Apply filters ───────────────────────────────────────────────────────────────
df = df_raw.copy()
if sel_depts:
    df = df[df["department"].isin(sel_depts)]
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    df = df[(df["reg_date"] >= pd.Timestamp(date_range[0])) &
            (df["reg_date"] <= pd.Timestamp(date_range[1]))]
if sel_gender != "All":
    df = df[df["gender"] == sel_gender]
df = df[(df["age"] >= age_rng[0]) & (df["age"] <= age_rng[1])]

if df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ── KPI row ─────────────────────────────────────────────────────────────────────
total_patients = len(df)
total_revenue  = df["amount"].sum()
num_depts      = df["department"].nunique() if "department" in df.columns else 0
num_days       = df["reg_date"].nunique()
daily_avg      = round(total_patients / num_days, 1) if num_days > 0 else 0

kpi_row([
    ("Total Patients",   f"{total_patients:,}",    "Registered visits",             BRAND),
    ("Total Revenue",    f"Rs. {total_revenue:,.0f}", "Sum of charges",             ACCENT),
    ("Departments",      f"{num_depts}",            "Active departments",            OK),
    ("Daily Average",    f"{daily_avg}",            "Patients per day",             ORANGE),
])

st.markdown("<br>", unsafe_allow_html=True)

# ── Chart 1: Patients by department ─────────────────────────────────────────────
section("Patients by Department")
if "department" in df.columns:
    dept_counts = (
        df["department"].value_counts()
        .reset_index()
        .rename(columns={"index": "department", "department": "Count", "count": "Count"})
    )
    if "department" in dept_counts.columns and dept_counts.shape[1] == 2:
        dept_counts.columns = ["Department", "Count"]
    fig1 = px.bar(
        dept_counts, x="Department", y="Count",
        title="Patient Registrations by Department",
        color="Count", color_continuous_scale=[[0, ACCENT], [1, BRAND]],
    )
    fig1.update_layout(coloraxis_showscale=False, height=420,
                       xaxis_tickangle=-35)
    st.plotly_chart(fig1, use_container_width=True)

# ── Charts 2 & 5 side-by-side ───────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    section("Daily Patient Registration Trend")
    daily = df.groupby(df["reg_date"].dt.date).size().reset_index()
    daily.columns = ["Date", "Patients"]
    fig2 = px.line(daily, x="Date", y="Patients",
                   title="Daily Registrations", markers=True,
                   color_discrete_sequence=[ACCENT])
    fig2.update_traces(line_width=2.5)
    fig2.update_layout(height=380)
    st.plotly_chart(fig2, use_container_width=True)

with col_b:
    section("Monthly Comparison (Oct vs Nov)")
    monthly = df.groupby("month_label").size().reset_index(name="Patients")
    fig5 = px.pie(monthly, names="month_label", values="Patients",
                  title="Oct vs Nov Patient Share",
                  color_discrete_sequence=[BRAND, ACCENT],
                  hole=0.4)
    fig5.update_layout(height=380)
    st.plotly_chart(fig5, use_container_width=True)

# ── Charts 3 & 4 side-by-side ───────────────────────────────────────────────────
col_c, col_d = st.columns(2)

with col_c:
    section("Age Group Distribution")
    age_grp = df["age_group"].value_counts().reindex(AGE_LABELS).fillna(0).reset_index()
    age_grp.columns = ["Age Group", "Count"]
    fig3 = px.bar(age_grp, x="Age Group", y="Count",
                  title="Patients by Age Group",
                  color="Count",
                  color_continuous_scale=[[0, ACCENT], [1, BRAND]])
    fig3.update_layout(height=380, coloraxis_showscale=False)
    st.plotly_chart(fig3, use_container_width=True)

with col_d:
    section("Gender by Department (Top 10 Depts)")
    if "department" in df.columns:
        top_depts = df["department"].value_counts().head(10).index.tolist()
        gd = df[df["department"].isin(top_depts)]
        gd_grp = gd.groupby(["department", "gender"]).size().reset_index(name="Count")
        fig4 = px.bar(gd_grp, x="department", y="Count", color="gender",
                      barmode="group",
                      title="Gender Split by Department",
                      color_discrete_sequence=[ACCENT, WARN, ORANGE],
                      labels={"department": "Department"})
        fig4.update_layout(height=380, xaxis_tickangle=-30)
        st.plotly_chart(fig4, use_container_width=True)

# ── Chart 6: Revenue by department ──────────────────────────────────────────────
section("Revenue by Department")
if "department" in df.columns:
    rev_dept = df.groupby("department")["amount"].sum().reset_index()
    rev_dept = rev_dept.sort_values("amount", ascending=False)
    fig6 = px.bar(rev_dept, x="department", y="amount",
                  title="Total Revenue by Department",
                  color="amount",
                  color_continuous_scale=[[0, OK], [1, BRAND]],
                  labels={"department": "Department", "amount": "Revenue (Rs.)"})
    fig6.update_layout(coloraxis_showscale=False, height=420, xaxis_tickangle=-35)
    st.plotly_chart(fig6, use_container_width=True)

# ── Data table & download ────────────────────────────────────────────────────────
section("Filtered OPD Records")
display_df = df.copy()
display_df["reg_date"] = display_df["reg_date"].dt.strftime("%Y-%m-%d")
cols_show = [c for c in ["patient_name", "reg_date", "department", "gender",
                          "age", "age_group", "amount", "username"] if c in display_df.columns]
st.dataframe(display_df[cols_show].reset_index(drop=True),
             use_container_width=True, height=420)
download_btn(display_df[cols_show], "opd_filtered.csv")

if __name__ == "__main__":
    pass
