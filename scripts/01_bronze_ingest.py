import os
from datetime import datetime
import pandas as pd

RAW = "data/raw"
BRONZE = "data/bronze"
os.makedirs(BRONZE, exist_ok=True)

run_time = datetime.now().isoformat(timespec="seconds")

def add_tracking(df, source_file):
    df["_source_file"] = source_file
    df["_ingested_at"] = run_time
    return df

# ---- CSV files ----
csv_files = {
    "patients": "patients.csv",
    "lab_results": "lab_results.csv",
    "billing": "billing.csv",
    "admissions": "admissions.csv",
}

for name, file in csv_files.items():
    df = pd.read_csv(f"{RAW}/{file}", dtype=str)   # keep everything as text in Bronze
    df = add_tracking(df, file)
    df.to_parquet(f"{BRONZE}/{name}.parquet", index=False)
    print(f"{name}: {len(df):,} rows loaded to bronze")

# ---- JSON file ----
appts = pd.read_json(f"{RAW}/appointments.json", dtype=False, convert_dates=False)
appts = add_tracking(appts, "appointments.json")
appts.to_parquet(f"{BRONZE}/appointments.parquet", index=False)
print(f"appointments: {len(appts):,} rows loaded to bronze")

print("Bronze ingestion complete.")