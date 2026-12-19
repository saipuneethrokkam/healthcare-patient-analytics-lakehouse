import os
import hashlib
import pandas as pd

SILVER = "data/silver"
GOLD = "data/gold"
os.makedirs(GOLD, exist_ok=True)

SALT = "lakehouse-demo-salt"      # in real life this lives in a secrets vault
REF_DATE = pd.Timestamp("2026-12-31")

def pseudo(series):
    """patient_id -> irreversible hash key (same ID always gives the same key)"""
    return series.map(lambda x: hashlib.sha256((SALT + x).encode()).hexdigest()[:16])

# ================= MASKED PATIENTS =================
p = pd.read_parquet(f"{SILVER}/patients.parquet")
p["patient_key"] = pseudo(p["patient_id"])
p["phone"] = "XXXXXX" + p["phone"].str[-4:]
p["email"] = p["email"].str.replace(r"^(.).*@", r"\1***@", regex=True)
p["aadhaar"] = "XXXXXXXX" + p["aadhaar"].str[-4:]

age = (REF_DATE - p["dob"]).dt.days // 365.25
p["age_band"] = (pd.cut(age, bins=[-1, 17, 34, 49, 64, 200],
                        labels=["0-17", "18-34", "35-49", "50-64", "65+"])
                 .astype("string").fillna("Unknown"))

gold_patients = p.drop(columns=["patient_id", "name", "dob"])
gold_patients.to_parquet(f"{GOLD}/patients_masked.parquet", index=False)
gold_patients.to_csv(f"{GOLD}/patients_masked.csv", index=False)
print(f"patients_masked: {len(gold_patients):,} rows")

# ================= APPOINTMENTS + WAIT-TIME KPI =================
a = pd.read_parquet(f"{SILVER}/appointments.parquet")
a["patient_key"] = pseudo(a["patient_id"])
a = a.drop(columns=["patient_id"])

done = a[(a["status"] == "Completed") & (~a["bad_wait_flag"])].copy()
done["month"] = done["scheduled_time"].dt.to_period("M").astype(str)

wait_dept = done.groupby("department")["wait_minutes"].agg(
    visits="count", avg_wait="mean", median_wait="median",
    p90_wait=lambda s: s.quantile(0.9)).round(1).reset_index()
wait_month = done.groupby("month")["wait_minutes"].agg(
    visits="count", avg_wait="mean").round(1).reset_index()

wait_dept.to_csv(f"{GOLD}/kpi_wait_by_department.csv", index=False)
wait_month.to_csv(f"{GOLD}/kpi_wait_by_month.csv", index=False)
a.to_parquet(f"{GOLD}/appointments_masked.parquet", index=False)
print("\nAverage wait time by department (minutes):")
print(wait_dept.to_string(index=False))

# ================= READMISSION KPI =================
adm = pd.read_parquet(f"{SILVER}/admissions.parquet")
adm = adm.sort_values(["patient_id", "admit_date"])
adm["prev_discharge"] = adm.groupby("patient_id")["discharge_date"].shift(1)
adm["days_since_prev_discharge"] = (adm["admit_date"] - adm["prev_discharge"]).dt.days
adm["is_readmission_30d"] = adm["days_since_prev_discharge"].between(0, 30)
adm["overlap_flag"] = adm["days_since_prev_discharge"] < 0   # admitted before previous discharge
adm["patient_key"] = pseudo(adm["patient_id"])
adm["admit_month"] = adm["admit_date"].dt.to_period("M").astype(str)
adm = adm.drop(columns=["patient_id"])

total = len(adm)
readm = int(adm["is_readmission_30d"].sum())
print(f"\nAdmissions: {total:,} | 30-day readmissions: {readm:,} | rate: {readm / total * 100:.2f}%")
print(f"Overlapping admissions flagged (data quality): {int(adm['overlap_flag'].sum()):,}")

readm_month = adm.groupby("admit_month").agg(
    admissions=("admission_id", "count"),
    readmissions=("is_readmission_30d", "sum")).reset_index()
readm_month["readmission_rate_pct"] = (
    readm_month["readmissions"] / readm_month["admissions"] * 100).round(2)

readm_month.to_csv(f"{GOLD}/kpi_readmission_by_month.csv", index=False)
adm.to_parquet(f"{GOLD}/admissions_readmission.parquet", index=False)

# ================= BILLING (masked key only) =================
b = pd.read_parquet(f"{SILVER}/billing.parquet")
b["patient_key"] = pseudo(b["patient_id"])
b.drop(columns=["patient_id"]).to_parquet(f"{GOLD}/billing_masked.parquet", index=False)
print(f"\nbilling_masked: {len(b):,} rows")

# ================= LAB RESULTS (masked key only) =================
l = pd.read_parquet(f"{SILVER}/lab_results.parquet")
l["patient_key"] = pseudo(l["patient_id"])
l.drop(columns=["patient_id"]).to_parquet(f"{GOLD}/lab_results_masked.parquet", index=False)
print(f"lab_results_masked: {len(l):,} rows")

print("\nGold layer complete. Files are in data/gold/")