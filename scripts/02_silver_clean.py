import os
from datetime import datetime
import pandas as pd

BRONZE = "data/bronze"
SILVER = "data/silver"
os.makedirs(SILVER, exist_ok=True)
os.makedirs("docs", exist_ok=True)

cleaned_at = datetime.now().isoformat(timespec="seconds")
report = []

def log(msg):
    print(msg)
    report.append(msg)

def clean_id(s):
    """' p-000123 ' -> 'P000123'"""
    return s.str.strip().str.upper().str.replace("-", "", regex=False)

def finish(df, name):
    df["_cleaned_at"] = cleaned_at
    df.to_parquet(f"{SILVER}/{name}.parquet", index=False)
    log(f"  saved silver/{name}.parquet ({len(df):,} rows)\n")

# ======================= PATIENTS =======================
log("== PATIENTS ==")
df = pd.read_parquet(f"{BRONZE}/patients.parquet")
log(f"  rows in bronze: {len(df):,}")

df["patient_id"] = clean_id(df["patient_id"])
df["name"] = df["name"].str.strip().str.title()
df["city"] = df["city"].str.strip().str.title()

# two date formats -> one date column
d1 = pd.to_datetime(df["dob"], format="%Y-%m-%d", errors="coerce")
d2 = pd.to_datetime(df["dob"], format="%d/%m/%Y", errors="coerce")
df["dob"] = d1.fillna(d2)

# gender
gender_map = {"m": "Male", "male": "Male", "f": "Female", "female": "Female"}
df["gender"] = df["gender"].str.strip().str.lower().map(gender_map).fillna("Unknown")

# missing flags (we keep nulls, we do not invent values)
df["dob_missing"] = df["dob"].isna()
df["phone_missing"] = df["phone"].isna()
df["email_missing"] = df["email"].isna()

before = len(df)
df = df.drop_duplicates(subset="patient_id", keep="first")
log(f"  duplicates removed: {before - len(df):,}")
log(f"  missing dob: {df['dob_missing'].sum():,} | phone: {df['phone_missing'].sum():,} | email: {df['email_missing'].sum():,}")
log(f"  unique patient_ids: {df['patient_id'].nunique():,}")
finish(df, "patients")
valid_patients = set(df["patient_id"])

# ======================= APPOINTMENTS =======================
log("== APPOINTMENTS ==")
df = pd.read_parquet(f"{BRONZE}/appointments.parquet")
log(f"  rows in bronze: {len(df):,}")

df["patient_id"] = clean_id(df["patient_id"])
df["status"] = df["status"].str.strip().str.title()
df["scheduled_time"] = pd.to_datetime(df["scheduled_time"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
df["start_time"] = pd.to_datetime(df["start_time"], format="%Y-%m-%d %H:%M:%S", errors="coerce")

before = len(df)
df = df.drop_duplicates(subset="appointment_id", keep="first")
log(f"  duplicates removed: {before - len(df):,}")

df["wait_minutes"] = (df["start_time"] - df["scheduled_time"]).dt.total_seconds() / 60
df["bad_wait_flag"] = df["wait_minutes"] < 0
df["orphan_patient_flag"] = ~df["patient_id"].isin(valid_patients)
log(f"  completed visits with wait time: {df['wait_minutes'].notna().sum():,}")
log(f"  negative wait flagged: {df['bad_wait_flag'].sum():,} | patient not found: {df['orphan_patient_flag'].sum():,}")
finish(df, "appointments")

# ======================= LAB RESULTS =======================
log("== LAB RESULTS ==")
df = pd.read_parquet(f"{BRONZE}/lab_results.parquet")
log(f"  rows in bronze: {len(df):,}")

df["patient_id"] = clean_id(df["patient_id"])
df["result_value"] = pd.to_numeric(df["result_value"], errors="coerce")
df["result_date"] = pd.to_datetime(df["result_date"], format="%Y-%m-%d", errors="coerce")
df["result_missing"] = df["result_value"].isna()

before = len(df)
df = df.drop_duplicates(subset="lab_id", keep="first")
log(f"  duplicates removed: {before - len(df):,}")
log(f"  missing result values flagged: {df['result_missing'].sum():,}")
finish(df, "lab_results")

# ======================= BILLING =======================
log("== BILLING ==")
df = pd.read_parquet(f"{BRONZE}/billing.parquet")
log(f"  rows in bronze: {len(df):,}")

df["patient_id"] = clean_id(df["patient_id"])
df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
df["payment_status"] = df["payment_status"].str.strip().str.title()
df["amount_missing"] = df["amount"].isna()

before = len(df)
df = df.drop_duplicates(subset="bill_id", keep="first")
log(f"  duplicates removed: {before - len(df):,}")
log(f"  missing amounts flagged: {df['amount_missing'].sum():,}")
log("  payment status counts: " + str(df["payment_status"].value_counts().to_dict()))
finish(df, "billing")

# ======================= ADMISSIONS =======================
log("== ADMISSIONS ==")
df = pd.read_parquet(f"{BRONZE}/admissions.parquet")
log(f"  rows in bronze: {len(df):,}")

df["patient_id"] = clean_id(df["patient_id"])
df["admit_date"] = pd.to_datetime(df["admit_date"], format="%Y-%m-%d", errors="coerce")
df["discharge_date"] = pd.to_datetime(df["discharge_date"], format="%Y-%m-%d", errors="coerce")
df["bad_dates_flag"] = df["discharge_date"] < df["admit_date"]

before = len(df)
df = df.drop_duplicates(subset="admission_id", keep="first")
log(f"  duplicates removed: {before - len(df):,}")
log(f"  discharge-before-admit flagged: {df['bad_dates_flag'].sum():,}")
finish(df, "admissions")

# ---- save the data-quality report for your document ----
with open("docs/silver_quality_report.txt", "w") as f:
    f.write("\n".join(report))
print("Silver cleaning complete. Report saved to docs/silver_quality_report.txt")