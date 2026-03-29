"""
Run this script once to generate sample Excel data files in the data/ folder.
    python generate_sample_data.py
"""
import os
import random
import numpy as np
import pandas as pd
from openpyxl import Workbook

random.seed(42)
np.random.seed(42)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

# ── Helpers ────────────────────────────────────────────────────────────────────
FIRST_NAMES = [
    "Ahmed", "Ali", "Usman", "Hassan", "Bilal", "Tariq", "Imran", "Faisal",
    "Nasir", "Kamran", "Ayesha", "Fatima", "Sana", "Nadia", "Hina", "Rabia",
    "Asma", "Zara", "Maria", "Sara", "Muhammad", "Adnan", "Shahid", "Waqar",
    "Zubair", "Hamid", "Naeem", "Irfan", "Sajid", "Tahir",
]
LAST_NAMES = [
    "Khan", "Ahmed", "Ali", "Sheikh", "Malik", "Qureshi", "Chaudhry",
    "Butt", "Rana", "Mirza", "Siddiqui", "Ansari", "Raza", "Hussain",
    "Baig", "Zafar", "Noor", "Iqbal", "Javed", "Nawaz",
]

def rname():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"

DEPARTMENTS = [
    "General Medicine", "Surgery", "Gynecology", "Pediatrics",
    "Orthopedics", "ENT", "Ophthalmology", "Dermatology",
    "Cardiology", "Neurology", "Urology", "Psychiatry",
]

SUPPLY_TYPES = ["Medicine", "Surgical", "Equipment", "Stationery", "Consumables"]
PROC_TYPES   = ["Direct", "Tender", "Single Source", "Emergency"]
SUPPLIERS    = [
    "MedCo Supplies", "HealthPharma Ltd", "SurgicalPlus", "MediPro Pakistan",
    "Alpha Medical", "Beta Healthcare", "Gamma Pharma", "Delta Supplies",
    "Crescent Medical", "Star Pharma", "National Meds", "Premier Surgical",
]
SUPPLY_ITEMS = [
    "Paracetamol 500mg", "Amoxicillin 250mg", "Metformin 500mg",
    "Surgical Gloves (Box)", "Disposable Syringes 5ml", "IV Cannula 20G",
    "Bandage Roll 4 inch", "Cotton Wool 500g", "Dressing Gauze",
    "Oxygen Cylinder", "Blood Pressure Monitor", "Glucometer",
    "Saline Solution 500ml", "Distilled Water 500ml", "Hydrogen Peroxide",
    "Antiseptic Solution", "ECG Paper Roll", "Urine Test Strips",
    "Pregnancy Test Kit", "Suture Thread 2-0",
]
BRANDS = ["Nexo", "MedX", "PharmaPlus", "BioHealth", "CuraCare", "Healix", "Vitacare"]
STATUSES_SUPPLY  = ["Received", "Partially Received", "Pending", "Received", "Received"]
STATUSES_PAYMENT = ["Paid", "Pending", "Paid", "Unpaid", "Paid", "Pending"]


# ── 1. Attendance data ─────────────────────────────────────────────────────────
print("Generating attendance.xlsx ...")

staff = [rname() for _ in range(80)]
rows = []
dates = pd.date_range("2024-05-01", "2024-05-31")
for emp_i, emp in enumerate(staff):
    ac_no = 1000 + emp_i
    cnic  = f"42201-{random.randint(1000000,9999999)}-{random.randint(1,9)}"
    for date in dates:
        if date.weekday() >= 6:  # skip Sunday
            continue
        if random.random() < 0.12:  # ~12% absent
            continue
        cin_hour = random.randint(7, 9)
        cin_min  = random.randint(0, 59)
        cout_hour = random.randint(15, 17)
        cout_min  = random.randint(0, 59)
        rows.append([ac_no, cnic, emp, date.strftime("%Y-%m-%d"),
                     f"{cin_hour:02d}:{cin_min:02d}:00", "C/In"])
        rows.append([ac_no, cnic, emp, date.strftime("%Y-%m-%d"),
                     f"{cout_hour:02d}:{cout_min:02d}:00", "C/Out"])

att_df = pd.DataFrame(rows, columns=["AC-No.", "No.", "Name", "Date", "Time", "State"])
with pd.ExcelWriter(os.path.join(DATA_DIR, "attendance.xlsx"), engine="openpyxl") as w:
    att_df.to_excel(w, sheet_name="Sheet1", index=False)
print(f"  done: {len(att_df)} rows written.")


# ── 2. OPD data ────────────────────────────────────────────────────────────────
print("Generating opd_data.xlsx ...")

opd_rows = []
dates_opd = pd.date_range("2023-10-01", "2023-11-30")
sno = 1
for date in dates_opd:
    if date.weekday() >= 6:
        continue
    n_patients = random.randint(40, 120)
    for _ in range(n_patients):
        dept = random.choice(DEPARTMENTS)
        age  = random.randint(1, 90)
        gender = random.choice(["M", "F"])
        gn = f"{gender}/{age}"
        amount = random.choice([0, 50, 100, 150, 200, 250])
        opd_rows.append([
            sno,
            date.strftime("%Y-%m-%d"),
            rname(),
            f"ADM{sno:05d}",
            gn,
            rname(),
            dept,
            f"City Area {random.randint(1,10)}",
            age,
            "Y",
            random.choice(["user01","user02","user03","user04"]),
            amount,
        ])
        sno += 1

opd_cols = [
    "SNO", "TBL_CENTRAL_REGISTRATION_RDATE", "TBL_CENTRAL_REGISTRATION_PTNAM",
    "ADMISSIONNO", "GN", "TBL_CENTRAL_REGISTRATION_FNAME",
    "UPPER_TBL_CENTRAL_REGISTRATION", "TBL_CENTRAL_REGISTRATION_ADDRE",
    "TBL_CENTRAL_REGISTRATION_AGE", "DMY", "UNAME", "AMOUNT",
]
opd_df = pd.DataFrame(opd_rows, columns=opd_cols)
with pd.ExcelWriter(os.path.join(DATA_DIR, "opd_data.xlsx"), engine="openpyxl") as w:
    opd_df.to_excel(w, sheet_name="Sheet1", index=False)
print(f"  done: {len(opd_df)} rows written.")


# ── 3. Supply Orders 2022-23 ───────────────────────────────────────────────────
print("Generating supply_orders_2223.xlsx ...")

so_rows = []
dates_so = pd.date_range("2022-07-01", "2023-06-30", freq="W")
for i, date in enumerate(dates_so, 1):
    for _ in range(random.randint(1, 4)):
        item = random.choice(SUPPLY_ITEMS)
        qty  = random.randint(10, 500)
        amt  = round(random.uniform(5000, 500000), 0)
        so_rows.append([
            i,
            f"SO-{2223}-{i:04d}",
            date.strftime("%Y-%m-%d"),
            random.choice(SUPPLY_TYPES),
            random.choice(PROC_TYPES),
            item,
            qty,
            random.choice(SUPPLIERS),
            amt,
            random.choice(["DTL-A", "DTL-B", "DTL-C", None]),
            "",
        ])

so_cols = [
    "S.No", "Supply Order No.", "Dated", "Supply Type", "Type of Procurement",
    "Name of Supply Item", "Quantity", "Supplier", "Amount", "DTL", "Remarks",
]
so_df = pd.DataFrame(so_rows, columns=so_cols)

wb = Workbook()
ws = wb.active
ws.title = "SupplyOrder 2022-23"
# Two blank header rows (header=2 in loader)
ws.append(["City General Hospital – Supply Orders 2022-23"])
ws.append(["Fiscal Year 2022-23"])
ws.append(so_cols)
for r in so_df.itertuples(index=False):
    ws.append(list(r))
wb.save(os.path.join(DATA_DIR, "supply_orders_2223.xlsx"))
print(f"  done: {len(so_df)} rows written.")


# ── 4. Supply Orders 2023-24 ───────────────────────────────────────────────────
print("Generating supply_orders_2324.xlsx ...")

so24_rows = []
dates_so24 = pd.date_range("2023-07-01", "2024-06-30", freq="W")
for i, date in enumerate(dates_so24, 1):
    for _ in range(random.randint(1, 3)):
        item   = random.choice(SUPPLY_ITEMS)
        brand  = random.choice(BRANDS)
        qty    = random.randint(10, 300)
        cost   = round(random.uniform(8000, 600000), 0)
        challan_days = random.randint(5, 30)
        dtl_days     = random.randint(1, 10)
        challan_date = (date + pd.Timedelta(days=challan_days)).strftime("%Y-%m-%d")
        dtl_date     = (date + pd.Timedelta(days=challan_days + dtl_days)).strftime("%Y-%m-%d")
        dtl_recv     = dtl_date if random.random() > 0.35 else ""
        so24_rows.append([
            i, f"MCC-{i:04d}", brand,
            f"SO-{2324}-{i:04d}",
            date.strftime("%Y-%m-%d"),
            item,
            random.choice(SUPPLIERS),
            qty, cost,
            challan_date, dtl_date, dtl_recv,
            "Passed" if dtl_recv else "",
        ])

so24_cols = [
    "S.No", "MCC No", "Brand Name", "Supply Order No.", "Supply Order Date",
    "Name of Item/Supply Order No.", "Supplier", "Supply Order (Quantity)",
    "Cost (Rs.)", "Delivery Challan date", "DTL Date",
    "DTL Receiving Date", "DTL Report",
]
so24_df = pd.DataFrame(so24_rows, columns=so24_cols)

wb24 = Workbook()
ws24 = wb24.active
ws24.title = "Supply Orders Details 2023-24"
ws24.append(["City General Hospital – Supply Orders 2023-24"])
ws24.append(so24_cols)
for r in so24_df.itertuples(index=False):
    ws24.append(list(r))
wb24.save(os.path.join(DATA_DIR, "supply_orders_2324.xlsx"))
print(f"  done: {len(so24_df)} rows written.")


# ── 5. Supply Orders Accountability Review ─────────────────────────────────────
print("Generating supply_orders_review.xlsx ...")

rev_rows = []
dates_rev = pd.date_range("2023-07-01", "2024-06-30", freq="W")
for i, date in enumerate(dates_rev, 1):
    for _ in range(random.randint(1, 4)):
        item   = random.choice(SUPPLY_ITEMS)
        brand  = random.choice(BRANDS)
        qty    = random.randint(20, 400)
        cost   = round(random.uniform(5000, 700000), 0)
        consumed = round(qty * random.uniform(0.3, 1.0), 0)
        balance  = qty - consumed
        supply_st  = random.choice(STATUSES_SUPPLY)
        payment_st = random.choice(STATUSES_PAYMENT)
        challan_date = (date + pd.Timedelta(days=random.randint(3, 20))).strftime("%Y-%m-%d")
        rev_rows.append([
            i, f"MCC-{i:04d}", brand,
            f"SO-{i:04d}",
            date.strftime("%Y-%m-%d"),
            item,
            random.choice(SUPPLIERS),
            qty, cost,
            challan_date,
            "INV-" + str(i),
            "IR-" + str(i),
            "DTL-" + str(i),
            supply_st,
            payment_st,
            consumed, balance,
        ])

rev_cols = [
    "S.No", "MCC No", "Brand Name", "Supply Order No.", "Supply Order Date",
    "Name of Item", "Supplier", "Quantity", "Cost(Rs.)",
    "Delivery Challan date", "Invoices", "Inspection Report", "DTL",
    "Supply Status", "Bill/Payment Status", "Consumed", "Balance",
]
rev_df = pd.DataFrame(rev_rows, columns=rev_cols)

wb_rev = Workbook()
ws_rev = wb_rev.active
ws_rev.title = "Supply Orders Details"
ws_rev.append(["City General Hospital – Supply Orders Accountability Review"])
ws_rev.append(["Fiscal Year 2023-24"])
ws_rev.append(rev_cols)
for r in rev_df.itertuples(index=False):
    ws_rev.append(list(r))
wb_rev.save(os.path.join(DATA_DIR, "supply_orders_review.xlsx"))
print(f"  done: {len(rev_df)} rows written.")


print("\nAll sample data files created successfully in:", DATA_DIR)
