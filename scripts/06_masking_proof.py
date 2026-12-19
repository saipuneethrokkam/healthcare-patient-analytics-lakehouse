import pandas as pd

silver = pd.read_parquet("data/silver/patients.parquet")
gold = pd.read_parquet("data/gold/patients_masked.parquet")

print("BEFORE MASKING (SILVER)")
print(silver[["patient_id", "name", "phone", "email", "aadhaar", "dob"]].head(5).to_string(index=False))

print("\nAFTER MASKING (GOLD)")
print(gold[["patient_key", "phone", "email", "aadhaar", "age_band"]].head(5).to_string(index=False))