# Data Sources

## 1. Synthea 1K Sample (Primary Cohort)
- **Source:** https://synthetichealth.github.io/synthea-sample-data/downloads/synthea_sample_data_csv_apr2020.zip
- **Location:** `synthea_1k/csv/`
- **Description:** 1,172 synthetic patients with full medical records (demographics,
  conditions, medications, encounters, immunizations, observations, etc.) generated
  by Synthea (MITRE).
- **Relevant tables for this project:**
  - `patients.csv` - demographics
  - `conditions.csv` - includes Hypertension (302 records), Stroke, Myocardial
    Infarction
  - `medications.csv` - includes statins (3,232 records) and antihypertensives
    (e.g., Atenolol/Chlorthalidone), with START/STOP dates and DISPENSES - usable
    for PDC calculation
  - `encounters.csv` - for hospitalization/utilization outcomes and costs

## 2. CMS DE-SynPUF 2008 Beneficiary Summary (Cost Benchmark)
- **Source:** https://www.cms.gov/Research-Statistics-Data-and-Systems/Downloadable-Public-Use-Files/SynPUFs/Downloads/DE1_0_2008_Beneficiary_Summary_File_Sample_1.zip
- **Location:** `synpuf_sample1/DE1_0_2008_Beneficiary_Summary_File_Sample_1.csv`
- **Description:** ~116K synthetic Medicare beneficiaries (2008) with chronic
  condition flags (incl. SP_STRKETIA - stroke/TIA, SP_ISCHMCHT - ischemic heart
  disease) and annual cost reimbursements (inpatient, outpatient, carrier/Part B).
- **Use:** Benchmark/contextualize cost figures from the Synthea cohort against
  Medicare-scale claims patterns (population-level comparison, not patient-level
  join).

## Notes
- Both datasets are fully synthetic - no real patient data (PHI/PII) is used.
- Source zip files are not committed to the repo (re-download via links above if
  needed); only extracted CSVs are kept locally.
