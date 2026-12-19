# Healthcare Patient Analytics Lakehouse
## Deliverable 5: Data Lineage and Access-Control Documentation

Project: Healthcare Patient Analytics Lakehouse
Dataset: Synthetic Hospital Data
Architecture: Bronze → Silver → Gold

---

## 1. Data Lineage

Data lineage describes how information moves through
the healthcare lakehouse.

### Stage 1: Data Generation

Script: scripts/00_generate_data.py

Five synthetic hospital datasets were generated:

- Patients: 102,000 records (including duplicates)
- Appointments: 500,000 records
- Lab Results: 400,000 records
- Billing: 500,000 records
- Admissions: 120,000 records

Output: data/raw/

### Stage 2: Bronze Layer

Script: scripts/01_bronze_ingest.py

The Bronze layer ingests raw CSV and JSON files
without applying business-level cleansing.

Tracking columns:
- _source_file
- _ingested_at

Output: data/bronze/

### Stage 3: Silver Layer

Script: scripts/02_silver_clean.py

The Silver layer performs data cleansing.

Operations:
- Standardizes patient identifiers.
- Removes duplicate patient records.
- Standardizes date formats.
- Handles missing values using flags.
- Standardizes gender and payment status.
- Checks invalid appointment and admission dates.

Results:
- Bronze patient records: 102,000
- Duplicate patient records removed: 2,000
- Silver patient records: 100,000

Output: data/silver/

### Stage 4: Duplicate Verification

Script: scripts/02b_prove_duplicates.py

Duplicate-removal evidence is stored in:

- docs/duplicate_proof.txt
- data/quarantine/patients_duplicates_removed.csv

The verification confirms that 2,000 duplicate
patient records were removed.

### Stage 5: Gold Layer

Script: scripts/03_gold_mask_kpi.py

The Gold layer protects sensitive patient information.

Transformations:
- Patient IDs replaced with hashed patient keys.
- Patient names removed.
- Phone numbers partially masked.
- Email addresses partially masked.
- Aadhaar numbers partially masked.
- Dates of birth replaced with age bands.

The Gold layer also calculates appointment waiting
times and 30-day readmission indicators.

Output: data/gold/

### Stage 6: SQL KPI Processing

Script: scripts/04_kpi_sql.py

SQLite is used to execute SQL queries on Gold data.

Seven KPI queries were executed.

Important results:
- Total admissions: 120,000
- Readmissions within 30 days: 33,428
- Readmission rate: 27.86%
- Average appointment wait: approximately 45 minutes

Outputs:
- sql/kpi_queries.sql
- data/gold/dashboard/

### Stage 7: Dashboard

Tool: Microsoft Power BI Desktop

The dashboard displays:
- Average waiting time by department
- Average waiting time by month
- Readmission rate by month
- Overall readmission rate
- Total admissions
- No-show and cancellation rates
- Waiting time by age band
- Billing amount by payment status
- Missing billing amounts

Dashboard evidence:
docs/dashboard.png

---

## 2. Access-Control Policy

Access control determines which users can access
different layers of healthcare information.

### Data Engineer

Bronze: Read and Write
Silver: Read and Write
Gold: Read and Write

Responsible for ingestion, cleansing and pipeline maintenance.

### Data Analyst

Bronze: No Access
Silver: No Access
Gold: Read Only

Uses masked datasets for reporting and analysis.

### Doctor

Bronze: No Direct Access
Silver: No Direct Access
Gold: Read Only

Identifiable clinical records should be accessed only
through authorized hospital systems when required.

### Hospital Administrator

Bronze: Restricted
Silver: Restricted
Gold: Read Only

Uses operational and financial reports.

### Compliance Officer

Bronze: Audited Access
Silver: Audited Access
Gold: Read Only

Reviews privacy, security and data-handling practices.

---

## 3. Sensitive Data Protection

Patient ID:
Replaced with a pseudonymous hashed patient key.

Patient Name:
Removed from Gold datasets.

Phone:
Only the last four digits are retained.

Email:
Partially masked.

Aadhaar:
Only the last four digits are retained.

Date of Birth:
Replaced with an age band.

These controls reduce exposure of sensitive data,
but do not guarantee complete anonymization.

---

## 4. Recommended Security Controls

For a production deployment:

1. Implement role-based access control.
2. Encrypt data at rest.
3. Encrypt data during transmission.
4. Maintain audit logs.
5. Store hashing secrets in a secure vault.
6. Restrict access to sensitive patient information.
7. Establish data retention and deletion policies.

These are recommended production controls and are
not implemented as enforceable permissions in
this local demonstration.

---

## 5. Compliance Considerations

The project demonstrates privacy-conscious data
processing principles relevant to healthcare.

Applicable regulations may include:
- India's Digital Personal Data Protection Act, 2023.
- HIPAA for applicable US healthcare environments.

This educational project does not claim formal
regulatory compliance.

---

## 6. Conclusion

The Healthcare Patient Analytics Lakehouse demonstrates
a complete Bronze, Silver and Gold data pipeline.

It includes data ingestion, cleansing, duplicate removal,
sensitive-field masking, KPI calculations and dashboards.

Data lineage provides traceability, while the proposed
access-control policy describes how sensitive information
should be restricted in a production environment.