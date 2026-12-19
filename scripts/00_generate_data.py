import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)  # same data every run
os.makedirs("data/raw", exist_ok=True)

# ---------- SIZE SETTINGS (change to make it bigger or smaller) ----------
N_PATIENTS = 100_000
N_APPTS    = 500_000
N_LABS     = 400_000
N_BILLS    = 500_000
N_ADM      = 120_000
# --------------------------------------------------------------------------

FIRST = np.array(["Ravi","Anita","Suresh","Priya","Kiran","Lakshmi","Arjun","Meena","Rahul","Divya",
                  "Sai","Harsha","Sneha","Vikram","Pooja","Manoj","Swathi","Naveen"])
LAST = np.array(["Reddy","Sharma","Naidu","Kumar","Rao","Patel","Singh","Iyer","Gupta","Chowdary"])
CITIES = np.array(["Hyderabad","Bangalore","Chennai","Pune","Mumbai","Vizag","Delhi"])
TESTS = np.array(["Blood Sugar","Hemoglobin","Cholesterol","Creatinine","TSH","Vitamin D"])
DEPTS = np.array(["Cardiology","Orthopedics","General","Pediatrics","Neurology","Oncology"])

def messy_ids(nums):
    """Write the same patient ID in 4 different styles (real-world mess)."""
    styles = rng.integers(0, 4, len(nums))
    out = []
    for n, s in zip(nums, styles):
        n = int(n)
        if s == 0:   out.append(f"P{n:06d}")
        elif s == 1: out.append(f"p{n:06d}")
        elif s == 2: out.append(f" P{n:06d} ")
        else:        out.append(f"P-{n:06d}")
    return out

def add_missing(series, fraction):
    """Blank out a fraction of values to create missing data."""
    return series.where(rng.random(len(series)) > fraction)

# ================= PATIENTS (CSV) =================
pid = np.arange(1, N_PATIENTS + 1)
first = rng.choice(FIRST, N_PATIENTS)
last = rng.choice(LAST, N_PATIENTS)
dob = pd.Timestamp("1940-01-01") + pd.to_timedelta(rng.integers(0, 28000, N_PATIENTS), unit="D")
dob_str = pd.Series(np.where(rng.random(N_PATIENTS) < 0.7,
                             dob.strftime("%Y-%m-%d"), dob.strftime("%d/%m/%Y")))
gender = pd.Series(rng.choice(np.array(["M","F","Male","female","",None], dtype=object), N_PATIENTS))

patients = pd.DataFrame({
    "patient_id": messy_ids(pid),
    "name": np.char.add(np.char.add(first, " "), last),
    "dob": add_missing(dob_str, 0.05),
    "gender": gender,
    "phone": add_missing(pd.Series(rng.integers(6_000_000_000, 10_000_000_000, N_PATIENTS).astype(str)), 0.10),
    "email": add_missing(pd.Series(np.char.add(np.char.add(np.char.lower(first), pid.astype(str)), "@mail.com")), 0.10),
    "aadhaar": rng.integers(10**11, 10**12, N_PATIENTS).astype(str),
    "city": rng.choice(CITIES, N_PATIENTS),
})
# add 2% duplicate rows
patients = pd.concat([patients, patients.sample(frac=0.02, random_state=1)], ignore_index=True)
patients.to_csv("data/raw/patients.csv", index=False)
print("patients:", len(patients))

# ================= APPOINTMENTS (JSON) =================
sched = (pd.Timestamp("2026-01-01 09:00") +
         pd.to_timedelta(rng.integers(0, 340, N_APPTS), unit="D") +
         pd.to_timedelta(rng.integers(0, 9, N_APPTS), unit="h"))
status = rng.choice(["Completed", "Cancelled", "No-Show"], N_APPTS, p=[0.80, 0.10, 0.10])
wait = pd.to_timedelta(rng.integers(0, 91, N_APPTS), unit="m")
start = pd.Series(sched + wait).where(status == "Completed")  # only completed visits have a start time

appointments = pd.DataFrame({
    "appointment_id": [f"A{i:07d}" for i in range(1, N_APPTS + 1)],
    "patient_id": messy_ids(rng.integers(1, N_PATIENTS + 1, N_APPTS)),
    "doctor_id": [f"D{d:03d}" for d in rng.integers(1, 101, N_APPTS)],
    "department": rng.choice(DEPTS, N_APPTS),
    "scheduled_time": pd.Series(sched).dt.strftime("%Y-%m-%d %H:%M:%S"),
    "start_time": start.dt.strftime("%Y-%m-%d %H:%M:%S"),
    "status": status,
})
appointments.to_json("data/raw/appointments.json", orient="records")
print("appointments:", len(appointments))

# ================= LAB RESULTS (CSV) =================
labs = pd.DataFrame({
    "lab_id": [f"L{i:07d}" for i in range(1, N_LABS + 1)],
    "patient_id": messy_ids(rng.integers(1, N_PATIENTS + 1, N_LABS)),
    "test_name": rng.choice(TESTS, N_LABS),
    "result_value": add_missing(pd.Series(np.round(rng.uniform(4, 200, N_LABS), 1)), 0.08),
    "result_date": (pd.Timestamp("2026-01-01") +
                    pd.to_timedelta(rng.integers(0, 340, N_LABS), unit="D")).strftime("%Y-%m-%d"),
})
labs.to_csv("data/raw/lab_results.csv", index=False)
print("labs:", len(labs))

# ================= BILLING (CSV) =================
billing = pd.DataFrame({
    "bill_id": [f"B{i:07d}" for i in range(1, N_BILLS + 1)],
    "appointment_id": [f"A{a:07d}" for a in rng.integers(1, N_APPTS + 1, N_BILLS)],
    "patient_id": messy_ids(rng.integers(1, N_PATIENTS + 1, N_BILLS)),
    "amount": add_missing(pd.Series(np.round(rng.uniform(300, 25000, N_BILLS), 2)), 0.07),
    "payment_status": rng.choice(["Paid", "Pending", "paid", "PENDING", "Failed"], N_BILLS),
})
billing.to_csv("data/raw/billing.csv", index=False)
print("billing:", len(billing))

# ================= ADMISSIONS (CSV) - for readmission =================
admit = pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 330, N_ADM), unit="D")
discharge = admit + pd.to_timedelta(rng.integers(1, 11, N_ADM), unit="D")
admissions = pd.DataFrame({
    "admission_id": [f"ADM{i:07d}" for i in range(1, N_ADM + 1)],
    "patient_id": messy_ids(rng.integers(1, N_ADM // 4 + 1, N_ADM)),  # small pool = repeat patients
    "admit_date": admit.strftime("%Y-%m-%d"),
    "discharge_date": discharge.strftime("%Y-%m-%d"),
})
admissions.to_csv("data/raw/admissions.csv", index=False)
print("admissions:", len(admissions))

print("Done! Files created in data/raw/")