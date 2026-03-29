"""Shared utilities for all City General Hospital Streamlit Dashboards."""
import streamlit as st
import pandas as pd
import io

HOSPITAL = "City General Hospital"
BRAND    = "#1a5276"
ACCENT   = "#2e86c1"
OK       = "#27ae60"
WARN     = "#e74c3c"
ORANGE   = "#f39c12"
PURPLE   = "#8e44ad"
TEAL     = "#16a085"
PALETTE  = [BRAND, ACCENT, OK, WARN, ORANGE, PURPLE, TEAL,
            "#d35400","#2c3e50","#7f8c8d","#1abc9c","#e91e63"]

PAGE_CFG = dict(layout="wide", initial_sidebar_state="expanded")

STYLE = f"""
<style>
[data-testid="stAppViewContainer"] {{background: #f0f4f8;}}
[data-testid="stSidebar"] {{background: {BRAND}; color: white;}}
[data-testid="stSidebar"] * {{color: white !important;}}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] .stSlider label {{color: #cce !important;}}
.metric-card {{
    background: white; border-radius: 12px; padding: 18px 16px;
    text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,.08);
    border-left: 5px solid {ACCENT};
}}
.metric-value {{font-size:2rem; font-weight:700; color:{BRAND};}}
.metric-label {{font-size:.85rem; color:#555; margin-top:4px;}}
.metric-sub   {{font-size:.75rem; color:#888;}}
.section-head {{
    background: linear-gradient(90deg,{BRAND},{ACCENT});
    color:white; padding:10px 18px; border-radius:8px;
    font-size:1.05rem; font-weight:600; margin:12px 0 6px 0;
}}
</style>
"""

def page_setup(title, icon="🏥"):
    st.set_page_config(page_title=title, page_icon=icon, **PAGE_CFG)
    st.markdown(STYLE, unsafe_allow_html=True)

def header(title, subtitle=""):
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,{BRAND},{ACCENT});
                padding:20px 28px;border-radius:12px;margin-bottom:18px;
                box-shadow:0 4px 15px rgba(0,0,0,.15)">
        <h2 style="color:white;margin:0;font-size:1.6rem">{title}</h2>
        <p style="color:rgba(255,255,255,.85);margin:4px 0 0 0;font-size:.9rem">{subtitle}</p>
        <p style="color:rgba(255,255,255,.6);margin:2px 0 0 0;font-size:.78rem">{HOSPITAL} | Regional Health Department</p>
    </div>""", unsafe_allow_html=True)

def kpi_row(items):
    """items: list of (label, value, sub, color) tuples."""
    cols = st.columns(len(items))
    for col, (label, value, sub, color) in zip(cols, items):
        col.markdown(f"""
        <div class="metric-card" style="border-left-color:{color}">
            <div class="metric-value" style="color:{color}">{value}</div>
            <div class="metric-label">{label}</div>
            <div class="metric-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

def section(text):
    st.markdown(f'<div class="section-head">📊 {text}</div>', unsafe_allow_html=True)

def download_btn(df, filename, label="⬇ Download CSV"):
    buf = io.BytesIO()
    df.to_csv(buf, index=False)
    st.download_button(label, buf.getvalue(), file_name=filename,
                       mime="text/csv", use_container_width=True)

def find_header(df_raw, min_cols=4):
    for i, row in df_raw.iterrows():
        if row.notna().sum() >= min_cols:
            return i
    return 0
