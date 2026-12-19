# Healthcare Patient Analytics Lakehouse

## Project Overview

This project implements a healthcare data lakehouse using
Python, Pandas, Parquet, SQLite, and Power BI.

The pipeline processes approximately 1.62 million synthetic
hospital records across five datasets.

It follows the Medallion Architecture:

Raw → Bronze → Silver → Gold → SQL KPIs → Power BI

## Technologies Used

- Python 3.11
- Pandas
- NumPy
- PyArrow
- SQLite
- Power BI Desktop
- Git and GitHub

## Datasets

| Dataset | Records |
|---|---:|
| Patients | 102,000 |
| Appointments | 500,000 |
| Lab Results | 400,000 |
| Billing | 500,000 |
| Admissions | 120,000 |

All datasets are synthetic and generated locally.

## Bronze Layer

Script: `scripts/01_bronze_ingest.py`

- Ingests CSV and JSON datasets.
- Stores data in Parquet format.
- Adds source-file and ingestion-time metadata.

## Silver Layer

Script: `scripts/02_silver_clean.py`

- Standardizes patient identifiers.
- Removes duplicate patient records.
- Standardizes dates and categorical values.
- Flags missing values.
- Performs data-quality checks.

### Duplicate Removal

- Initial patient records: 102,000
- Duplicates removed: 2,000
- Final unique patients: 100,000

## Gold Layer

Script: `scripts/03_gold_mask_kpi.py`

- Replaces patient IDs with hashed patient keys.
- Removes patient names.
- Masks phone numbers, emails, and Aadhaar numbers.
- Converts dates of birth into age bands.
- Calculates appointment wait times and readmission metrics.

## KPI Results

| KPI | Result |
|---|---:|
| Total admissions | 120,000 |
| 30-day readmissions | 33,428 |
| 30-day readmission rate | 27.86% |
| Average appointment wait | Approximately 45 minutes |

These results come from synthetic data and are not
representative of real hospital performance.

## Power BI Dashboard

The dashboard contains nine visuals covering:

1. Average wait time by department
2. Average wait time by month
3. Readmission rate by month
4. Overall readmission rate
5. Total admissions
6. No-show and cancellation rates
7. Average wait time by age band
8. Total billing amount by payment status
9. Missing billing amounts

![Healthcare Dashboard](docs/dashboard.png)

## Data Model

![Entity Relationship Diagram](docs/erd.png)

## Project Structure

```text
healthcare_lakehouse/
├── scripts/
│   ├── 00_generate_data.py
│   ├── 01_bronze_ingest.py
│   ├── 02_silver_clean.py
│   ├── 02b_prove_duplicates.py
│   ├── 03_gold_mask_kpi.py
│   └── 04_kpi_sql.py
├── sql/
│   └── kpi_queries.sql
├── docs/
│   ├── dashboard.png
│   ├── erd.png
│   ├── duplicate_proof.txt
│   ├── silver_quality_report.txt
│   └── lineage_access_control.md
├── data/
├── .gitignore
└── README.md
```

## How to Run

Use Python 3.11 and install the required packages:

```powershell
python -m pip install numpy pandas pyarrow
```

Run the scripts in order from the project root:

```powershell
python scripts/00_generate_data.py
python scripts/01_bronze_ingest.py
python scripts/02_silver_clean.py
python scripts/02b_prove_duplicates.py
python scripts/03_gold_mask_kpi.py
python scripts/04_kpi_sql.py
```

The final SQL script uses Python's built-in SQLite module.

Generated datasets are excluded from GitHub because
they can be recreated using the scripts.

## Data Lineage and Security

See [Lineage and Accessnymization.
Production security controls are documented as recommendations,
not as implemented access restrictions.

## Author

R M Sai Puneeth