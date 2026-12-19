import os
import sqlite3
import pandas as pd

os.makedirs("sql", exist_ok=True)
os.makedirs("data/gold/dashboard", exist_ok=True)
G = "data/gold"
DB = "data/gold/lakehouse_gold.db"

if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)

# ---------- load Gold parquet files into SQL tables ----------
a = pd.read_parquet(f"{G}/appointments_masked.parquet",
                    columns=["appointment_id", "patient_key", "department", "status",
                             "scheduled_time", "wait_minutes", "bad_wait_flag"])
a["scheduled_time"] = a["scheduled_time"].dt.strftime("%Y-%m-%d %H:%M:%S")
a["bad_wait_flag"] = a["bad_wait_flag"].astype(int)
a.to_sql("appointments", con, index=False, chunksize=50000)

p = pd.read_parquet(f"{G}/patients_masked.parquet", columns=["patient_key", "age_band", "gender", "city"])
p.to_sql("patients", con, index=False, chunksize=50000)

adm = pd.read_parquet(f"{G}/admissions_readmission.parquet",
                      columns=["admission_id", "patient_key", "admit_month", "is_readmission_30d"])
adm["is_readmission_30d"] = adm["is_readmission_30d"].astype(int)
adm.to_sql("admissions", con, index=False, chunksize=50000)

b = pd.read_parquet(f"{G}/billing_masked.parquet",
                    columns=["bill_id", "patient_key", "amount", "payment_status", "amount_missing"])
b["amount_missing"] = b["amount_missing"].astype(int)
b.to_sql("billing", con, index=False, chunksize=50000)

con.execute("CREATE INDEX idx_appt_patient ON appointments(patient_key)")
con.execute("CREATE INDEX idx_pat_key ON patients(patient_key)")
con.commit()
print("Gold tables loaded into SQL database:", DB)

# ---------- KPI queries ----------
QUERIES = {
"q1_wait_by_department": """
SELECT department,
       COUNT(*)                    AS visits,
       ROUND(AVG(wait_minutes), 1) AS avg_wait_min
FROM appointments
WHERE status = 'Completed' AND bad_wait_flag = 0
GROUP BY department
ORDER BY avg_wait_min DESC
""",

"q2_wait_by_month": """
SELECT STRFTIME('%Y-%m', scheduled_time) AS month,
       COUNT(*)                          AS visits,
       ROUND(AVG(wait_minutes), 1)       AS avg_wait_min
FROM appointments
WHERE status = 'Completed' AND bad_wait_flag = 0
GROUP BY month
ORDER BY month
""",

"q3_no_show_rate_by_department": """
SELECT department,
       COUNT(*) AS appointments,
       ROUND(100.0 * SUM(CASE WHEN status = 'No-Show'   THEN 1 ELSE 0 END) / COUNT(*), 2) AS no_show_pct,
       ROUND(100.0 * SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancelled_pct
FROM appointments
GROUP BY department
ORDER BY no_show_pct DESC
""",

"q4_readmission_overall": """
SELECT COUNT(*) AS admissions,
       SUM(is_readmission_30d) AS readmissions_30d,
       ROUND(100.0 * SUM(is_readmission_30d) / COUNT(*), 2) AS readmission_rate_pct
FROM admissions
""",

"q5_readmission_by_month": """
SELECT admit_month,
       COUNT(*) AS admissions,
       SUM(is_readmission_30d) AS readmissions,
       ROUND(100.0 * SUM(is_readmission_30d) / COUNT(*), 2) AS rate_pct
FROM admissions
GROUP BY admit_month
ORDER BY admit_month
""",

"q6_wait_by_age_band": """
SELECT p.age_band,
       COUNT(*)                      AS visits,
       ROUND(AVG(a.wait_minutes), 1) AS avg_wait_min
FROM appointments a
JOIN patients p ON a.patient_key = p.patient_key
WHERE a.status = 'Completed' AND a.bad_wait_flag = 0
GROUP BY p.age_band
ORDER BY p.age_band
""",

"q7_billing_by_status": """
SELECT payment_status,
       COUNT(*)                 AS bills,
       ROUND(SUM(amount), 2)    AS total_amount,
       SUM(amount_missing)      AS bills_missing_amount
FROM billing
GROUP BY payment_status
ORDER BY total_amount DESC
""",
}

# save all queries into one .sql file (a deliverable)
with open("sql/kpi_queries.sql", "w") as f:
    for name, q in QUERIES.items():
        f.write(f"-- {name}\n{q.strip()};\n\n")

for name, q in QUERIES.items():
    df = pd.read_sql_query(q, con)
    df.to_csv(f"data/gold/dashboard/{name}.csv", index=False)
    print(f"\n=== {name} ===")
    print(df.to_string(index=False))

con.close()
print("\nDone. SQL saved to sql/kpi_queries.sql, results in data/gold/dashboard/")