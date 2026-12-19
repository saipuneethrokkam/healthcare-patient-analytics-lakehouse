import os
import pandas as pd

os.makedirs("docs", exist_ok=True)
os.makedirs("data/quarantine", exist_ok=True)

COLS = ["patient_id", "name", "dob", "gender", "phone", "email", "aadhaar", "city"]
lines = []

def log(msg=""):
    print(msg)
    lines.append(msg)

bronze = pd.read_parquet("data/bronze/patients.parquet")
silver = pd.read_parquet("data/silver/patients.parquet")

# Same ID rule used in the Silver script
bronze["patient_id_clean"] = (bronze["patient_id"].str.strip()
                              .str.upper().str.replace("-", "", regex=False))

# Mark every repeat of a patient (first occurrence is kept)
is_dup = bronze.duplicated(subset="patient_id_clean", keep="first")
removed = bronze[is_dup]
kept = bronze[~is_dup]

log("=== DUPLICATE REMOVAL PROOF: PATIENTS ===")
log(f"1. Rows in Bronze (raw)                  : {len(bronze):,}")
log(f"2. Rows removed as duplicates            : {len(removed):,}")
log(f"3. Rows in Silver (clean)                : {len(silver):,}")
log(f"4. Reconciliation (1 - 2 = 3)            : {len(bronze):,} - {len(removed):,} = {len(bronze) - len(removed):,}")
log(f"   Matches Silver row count?             : {len(bronze) - len(removed) == len(silver)}")
log(f"5. Unique patients in Bronze (clean IDs) : {bronze['patient_id_clean'].nunique():,}")
log(f"6. Unique patients in Silver             : {silver['patient_id'].nunique():,}")
log(f"7. Any duplicate IDs left in Silver?     : {silver['patient_id'].duplicated().any()}")

# Are the removed rows exact copies of the original row?
exact = bronze.duplicated(subset=COLS, keep="first").sum()
log(f"8. Removed rows that are exact copies    : {exact:,} of {len(removed):,}")

# Show 3 real examples: the original row and its duplicate, side by side
log("\n=== EXAMPLES (same patient appearing twice in Bronze) ===")
sample_ids = removed["patient_id_clean"].head(3).tolist()
examples = (bronze[bronze["patient_id_clean"].isin(sample_ids)]
            .sort_values("patient_id_clean")[["patient_id_clean"] + COLS[1:]])
log(examples.to_string(index=False))

# Save the removed rows as evidence (quarantine, never silently deleted)
removed.drop(columns=["patient_id_clean"]).to_csv(
    "data/quarantine/patients_duplicates_removed.csv", index=False)
log(f"\nRemoved rows saved to data/quarantine/patients_duplicates_removed.csv ({len(removed):,} rows)")

with open("docs/duplicate_proof.txt", "w") as f:
    f.write("\n".join(lines))
print("Proof saved to docs/duplicate_proof.txt")