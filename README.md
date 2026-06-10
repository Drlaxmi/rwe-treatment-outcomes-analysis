# Treatment Regimen Intensity & Healthcare Utilization - A Real-World Evidence (RWE) Study

A real-world-evidence-style analysis examining how **antihypertensive treatment
regimen intensity** (monotherapy vs. combination therapy) relates to
**healthcare utilization and cost** in a synthetic hypertension patient cohort,
with cost findings benchmarked against Medicare-scale claims data.

> **Disclaimer:** All data used in this project is **synthetic** (Synthea
> synthetic patient generator + CMS DE-SynPUF synthetic Medicare claims). No
> real patient data (PHI/PII) was used. Findings are illustrative of RWE
> methodology, not real-world clinical conclusions.

---

## 1. Research Question

Among a synthetic cohort of patients with hypertension on antihypertensive/
statin medications, how does **treatment regimen intensity** (monotherapy vs.
combination therapy with 2+ antihypertensive drug classes) relate to
**hospitalization rates** and **total healthcare costs** over a 12-month
period - and how do these cost figures compare to Medicare-scale benchmarks?

## 2. Data Sources

| Dataset | Role | Description |
|---|---|---|
| [Synthea 1K Sample](https://synthetichealth.github.io/synthea-sample-data/downloads/synthea_sample_data_csv_apr2020.zip) | Primary cohort | 1,172 synthetic patients with full medical histories (conditions, medications, encounters, costs) |
| [CMS DE-SynPUF 2008 Beneficiary Summary (Sample 1)](https://www.cms.gov/Research-Statistics-Data-and-Systems/Downloadable-Public-Use-Files/SynPUFs/Downloads/DE1_0_2008_Beneficiary_Summary_File_Sample_1.zip) | Cost benchmark | ~116K synthetic Medicare beneficiaries with chronic condition flags and annual cost reimbursements |

Full data documentation: [data/README.md](data/README.md)

## 3. Methodology

### Cohort Definition
- Patients with a **Hypertension** diagnosis, on antihypertensive/statin
  medications
- **Index date:** first qualifying CV medication on/after the Hypertension
  diagnosis date
- **Inclusion criterion:** >= 365 days of follow-up data after index date
- **Final cohort: 296 patients** (out of 302 hypertension patients identified)
- **Observation window:** 12 months from index date

### Regimen Classification
Each patient's antihypertensive medications during the 12-month window were
mapped to drug classes (Diuretic, CCB, ARB, ACE inhibitor, Beta-blocker), and
patients were grouped as:
- **Monotherapy** (1 drug class): n = 145 (49%)
- **Combination therapy** (2+ drug classes): n = 151 (51%)

### Outcomes
- **Primary:** Hospitalization rate (inpatient/emergency encounters) and total
  healthcare cost, both measured over the 12-month window
- **Secondary (descriptive):** Lifetime prevalence of CV diagnoses (Stroke,
  Coronary Heart Disease, Chronic CHF, Cardiac Arrest)
- **Cost benchmark:** Mean annual costs from CMS SynPUF, segmented by chronic
  condition flags (population-level context, not patient-level linkage)

Full analysis code: [notebooks/analysis.ipynb](notebooks/analysis.ipynb)

## 4. Cohort Characteristics

| | Monotherapy (n=145) | Combination 2+ (n=151) |
|---|---|---|
| Mean age at index | 19.6 | 19.8 |
| % Female | 52.4% | 55.6% |
| % with lifetime CV diagnosis | 19.3% | 23.2% |

**Note:** Synthea's hypertension module assigns the diagnosis at a fixed
"adult transition" age (~18.0 years) for ~75% of patients - a known synthetic
data artifact, not realistic epidemiology. Age is therefore not a meaningful
clinical variable in this dataset and is reported only for completeness.

Diuretics (hydrochlorothiazide/chlorthalidone) were by far the most common drug
class (used by nearly all 296 patients), typically combined with beta-blockers,
CCBs, or ARBs in the combination-therapy group.

![Drug class frequency](visuals/02_drug_class_frequency.png)

## 5. Findings

![Cohort and outcomes overview](visuals/01_cohort_outcomes_overview.png)

| Outcome | Monotherapy | Combination (2+) | Statistical Test |
|---|---|---|---|
| Mean hospitalizations (12mo) | 0.14 | 0.07 | - |
| % with >=1 hospitalization | 9.7% | 6.6% | Chi-square: p = 0.458 (not significant) |
| Mean total cost (12mo) | $235.52 | $361.65 | - |
| Median total cost (12mo) | $129.16 | $258.32 | Mann-Whitney U: p < 0.001 (significant) |

**Interpretation:**
- **Cost:** Patients on combination therapy incurred **significantly higher**
  total healthcare costs over 12 months (median ~2x higher) than those on
  monotherapy. This is consistent with combination regimens reflecting more
  intensive disease management - more medications, more monitoring visits, and
  potentially more comorbidity management overall.
- **Hospitalizations:** Monotherapy patients showed a numerically *higher*
  hospitalization rate (9.7% vs. 6.6%), but **this difference was not
  statistically significant** (chi-square p = 0.458). With only 24 total
  hospitalization events across 296 patients, this comparison is likely
  **underpowered** - a larger cohort would be needed to detect a true effect (or
  confirm there is none). This is reported transparently rather than
  over-interpreted, in line with sound RWE practice.

## 6. Cost Benchmark: Medicare-Scale Context

![Cost benchmark comparison](visuals/03_cost_benchmark_comparison.png)

| Group (CMS SynPUF, n=116,353) | Mean Annual Cost | Median Annual Cost |
|---|---|---|
| No IHD/Stroke flag | $944 | $70 |
| Has IHD and/or Stroke/TIA flag | $8,103 | $3,000 |

At Medicare scale, beneficiaries with a documented cardiovascular condition
(ischemic heart disease and/or stroke/TIA) have **~8.6x higher** average annual
healthcare costs than those without. This benchmark contextualizes the absolute
cost figures in our smaller study cohort and underscores the broader economic
rationale for effective hypertension management - preventing progression to
overt cardiovascular disease carries a substantial downstream cost burden.

## 7. Recommendations (Illustrative)

Framed as a market-access / payer analytics deliverable:
1. **Cost monitoring for combination-therapy patients:** Given significantly
   higher short-term costs, payers/health systems should ensure combination
   regimens are clinically justified (e.g., guideline-concordant
   intensification) rather than driven by avoidable polypharmacy.
2. **Investigate hospitalization drivers with a larger cohort:** The
   directionally higher (but non-significant) hospitalization rate among
   monotherapy patients warrants follow-up with a larger sample - if
   replicated, it could suggest under-treatment in some monotherapy patients.
3. **Leverage CV-condition cost multiplier for value messaging:** The ~8.6x
   cost differential for CV-flagged Medicare beneficiaries supports the value
   case for upstream hypertension management programs (digital health
   adherence tools, care coordination) as a cost-avoidance strategy.

## 8. Limitations

- **Synthetic data:** Both Synthea and SynPUF are synthetic; absolute values
  and associations are illustrative of methodology, not real-world findings.
- **Hypertension diagnosis age artifact:** ~75% of patients assigned HTN at
  exactly age 18.05 (Synthea module design), limiting age-based subgroup
  analysis.
- **Small cohort (n=296):** Limits statistical power, especially for rarer
  outcomes (CV events were too rare for a 12-month outcome and were excluded).
- **No patient-level SynPUF linkage:** The cost benchmark is population-level
  context only.
- **PDC/adherence not used:** The original study design (medication adherence
  via Proportion of Days Covered) was abandoned because Synthea generates
  continuous, gap-free medication records with no simulated non-adherence -
  documented in [CLAUDE.md](CLAUDE.md).

## 9. Tech Stack & Reproduction

- Python 3.13, pandas, numpy, matplotlib, seaborn, scipy, jupyter
- Setup: `python3 -m venv venv && ./venv/bin/pip install -r requirements.txt`
- Run: `./venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/analysis.ipynb`
- Data sourcing: see [data/README.md](data/README.md)

## Project Structure
```
01-rwe-treatment-outcomes-analysis/
├── CLAUDE.md              # Full project design notes & decision log
├── README.md              # This file
├── data/
│   ├── README.md          # Data sources & documentation
│   ├── synthea_1k/         # Synthea synthetic patient data (CSV)
│   ├── synpuf_sample1/     # CMS SynPUF benchmark data (CSV)
│   └── analysis_cohort.csv # Final analysis dataset (296 patients)
├── notebooks/
│   └── analysis.ipynb     # Full analysis notebook
├── visuals/                # Exported charts
├── build_notebook.py       # Script that generates analysis.ipynb
└── linkedin_post.md         # Draft LinkedIn post
```
