# Healthcare Streamlit Dashboards

A collection of **five interactive, filter-driven dashboards** built with [Streamlit](https://streamlit.io/) and [Plotly](https://plotly.com/python/) for analysing real-world healthcare operational data — covering staff attendance, outpatient (OPD) patient registrations, and multi-year procurement records.

The dashboards were developed as part of a data analytics portfolio to demonstrate end-to-end data analysis work: raw Excel ingestion, data cleaning, KPI computation, and interactive visualisation — all in pure Python.

---

## Live Dashboards at a Glance

| # | Dashboard | Dataset | Key Analysis |
|---|-----------|---------|--------------|
| 1 | **Attendance Analysis** | Biometric check-in / check-out logs | Working days per employee, peak attendance, hourly arrival patterns |
| 2 | **OPD Patient Registration** | Oct–Nov outpatient records | Daily patient flow, department load, age/gender breakdown, revenue |
| 3 | **Supply Orders 2022-23** | Procurement register FY 2022-23 | Top suppliers & items, monthly order trend, supply-type split |
| 4 | **Supply Orders 2023-24** | Procurement register FY 2023-24 | Supplier & brand comparison, DTL status tracking, cost trend |
| 5 | **Supply Orders – Review** | Consolidated accountability records | Supply & payment status, consumed vs balance, pending payments |

---

## Repository Structure

```
healthcare-streamlit-dashboards/
│
├── dashboard_01_attendance.py          # Dashboard 1 – Staff Attendance
├── dashboard_02_opd.py                 # Dashboard 2 – OPD Patients
├── dashboard_03_supply_orders_2223.py  # Dashboard 3 – Supply Orders FY 2022-23
├── dashboard_04_supply_orders_2324.py  # Dashboard 4 – Supply Orders FY 2023-24
├── dashboard_05_supply_nab.py          # Dashboard 5 – Supply Orders Review
│
├── utils.py                            # Shared styles, KPI cards, colour palette
├── generate_sample_data.py             # Script to regenerate all sample Excel files
│
├── data/
│   ├── attendance.xlsx                 # ~3,800 biometric records (May 2024)
│   ├── opd_data.xlsx                   # ~3,800 OPD registrations (Oct–Nov 2023)
│   ├── supply_orders_2223.xlsx         # ~120 supply orders (FY 2022-23)
│   ├── supply_orders_2324.xlsx         # ~110 supply orders (FY 2023-24)
│   └── supply_orders_review.xlsx       # ~120 supply orders with statuses
│
├── requirements.txt
└── .gitignore
```

---

## Quickstart

### 1. Clone the repository
```bash
git clone https://github.com/FawadAli1122/healthcare-streamlit-dashboards.git
cd healthcare-streamlit-dashboards
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run any dashboard
```bash
streamlit run dashboard_01_attendance.py
streamlit run dashboard_02_opd.py
streamlit run dashboard_03_supply_orders_2223.py
streamlit run dashboard_04_supply_orders_2324.py
streamlit run dashboard_05_supply_nab.py
```

Each command opens the dashboard in your browser at `http://localhost:8501`.

> **Note:** The `data/` folder is already included. If you ever need to regenerate fresh sample data, run:
> ```bash
> python generate_sample_data.py
> ```

---

## Dashboard Details

### Dashboard 1 — Attendance Analysis

**File:** `dashboard_01_attendance.py`
**Data:** `data/attendance.xlsx`

**What the data contains:**
Biometric machine export — one row per swipe event with employee name, date, time, and state (`C/In` or `C/Out`).

**Analysis performed:**
- Total unique employees, total swipe records, average working days per employee, peak attendance day
- Top 25 employees ranked by working days present (horizontal bar chart)
- Daily attendance count trend over the month (line chart)
- Check-In vs Check-Out split (donut chart)
- Distribution of working days per employee (histogram)
- Hourly arrival time distribution — identifies early vs late arrivals (bar chart)

**Sidebar filters:** Employee name (multi-select), date range, state (C/In / C/Out / Both)

---

### Dashboard 2 — OPD Patient Registration

**File:** `dashboard_02_opd.py`
**Data:** `data/opd_data.xlsx`

**What the data contains:**
Outpatient registration records with patient name, registration date, department, age, gender (encoded in a `GN` field as `M/25` or `F/30`), and consultation charge.

**Analysis performed:**
- Total patients, total revenue, active departments, daily average patients
- Patient count by department (bar chart)
- Daily registration trend for Oct & Nov (line chart)
- Month-over-month patient share — October vs November (donut chart)
- Age group distribution across 7 bands: 0-4, 5-12, 13-17, 18-29, 30-49, 50-64, 65+ (bar chart)
- Gender split across the top 10 departments (grouped bar chart)
- Revenue contribution per department (bar chart)

**Sidebar filters:** Department (multi-select), registration date range, gender, age range slider

---

### Dashboard 3 — Supply Orders FY 2022-23

**File:** `dashboard_03_supply_orders_2223.py`
**Data:** `data/supply_orders_2223.xlsx`

**What the data contains:**
Procurement register for fiscal year 2022-23 with supply order number, date, supply type (Medicine / Surgical / Equipment etc.), procurement type (Tender / Direct etc.), item name, quantity, supplier, and amount.

**Analysis performed:**
- Total orders, total procurement value, unique suppliers, unique items
- Top 10 suppliers by total amount (horizontal bar chart)
- Supply type breakdown — share of each category (donut chart)
- Monthly order count trend across the fiscal year (bar chart)
- Top 15 supply items by total value (horizontal bar chart)
- Quantity vs Amount scatter plot — highlights bulk vs high-value orders

**Sidebar filters:** Supply type, procurement type, supplier (multi-select), amount range slider

---

### Dashboard 4 — Supply Orders FY 2023-24

**File:** `dashboard_04_supply_orders_2324.py`
**Data:** `data/supply_orders_2324.xlsx`

**What the data contains:**
More detailed procurement register for 2023-24 adding MCC number, brand name, order date, delivery challan date, DTL (Drug Testing Laboratory) date and receiving date.

**Analysis performed:**
- Total orders, total cost, unique suppliers, count of pending DTL reports
- Top suppliers vs top items by cost — side-by-side comparison (horizontal bar charts)
- Monthly supply order count trend (line chart)
- DTL received vs pending status (donut chart) — measures quality compliance
- Brand comparison by total cost (bar chart)

**Sidebar filters:** Supplier, brand name, order date range, cost range slider

---

### Dashboard 5 — Supply Orders Accountability Review

**File:** `dashboard_05_supply_nab.py`
**Data:** `data/supply_orders_review.xlsx`

**What the data contains:**
Consolidated supply order record with full lifecycle tracking: supply status (Received / Partially Received / Pending), payment/bill status (Paid / Pending / Unpaid), quantity consumed, and remaining balance.

**Analysis performed:**
- Total orders, total value, percentage of orders fully received, count of pending payments
- Supply status breakdown — color-coded (green = received, amber = partial, red = pending)
- Payment status breakdown — color-coded by financial health
- Top suppliers by total value (horizontal bar chart)
- Consumed vs balance ratio (donut chart) — shows utilisation of procured stock
- Monthly order trend (line chart)
- Top 15 items by total cost (horizontal bar chart)
- Color-coded data table: rows turn green/amber/red based on supply status with CSV export

**Sidebar filters:** Supply status, payment status, supplier (multi-select), order date range

---

## How to Use Your Own Data

The dashboards read standard Excel files. To connect your own data:

1. Open the dashboard `.py` file you want to use.
2. Update the `DATA_PATH` variable at the top to point to your file:
   ```python
   DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "your_file.xlsx")
   ```
3. Update `SHEET_NAME` if your sheet name differs.
4. Update `COL_RENAME` / `COL_MAP` to map your column names to the internal names used by the dashboard (the mapping is clearly commented in each file).

No other changes are needed — all charts and filters are driven by the internal column names.

---

## Tech Stack

| Library | Purpose |
|---------|---------|
| `streamlit` | Web app framework — UI, layout, sidebar, widgets |
| `plotly express` | Interactive charts — bar, line, pie, scatter, histogram |
| `pandas` | Data ingestion, cleaning, aggregation |
| `numpy` | Numeric utilities |
| `openpyxl` | Excel file reading/writing |

---

## Requirements

```
streamlit>=1.32.0
pandas>=2.0.0
plotly>=5.18.0
openpyxl>=3.1.0
numpy>=1.26.0
xlrd>=2.0.1
```

Install all at once:
```bash
pip install -r requirements.txt
```

---

## About the Work

These dashboards were built to bring clarity to day-to-day healthcare operations data that is typically locked in Excel spreadsheets. The goal was to make it possible for non-technical staff to explore and filter data themselves without needing to know Excel formulas or pivot tables.

Key design decisions:
- **Shared `utils.py`** — single source of truth for colours, page config, KPI card HTML, and download button so all dashboards look consistent.
- **Sidebar filters on every dashboard** — all charts react to the same filters simultaneously.
- **`@st.cache_data`** — data is loaded and parsed once per session so filtering stays fast even on large files.
- **Graceful error handling** — every dashboard shows a clear warning if the data file is missing or the filters return no results, rather than crashing.
- **CSV export on every dashboard** — filtered results can be downloaded at any time.

---

## Author

**Fawad Ali**
Data Analyst | Healthcare & Public Sector
[GitHub](https://github.com/FawadAli1122)
