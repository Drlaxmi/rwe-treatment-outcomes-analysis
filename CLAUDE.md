# Project 1: Treatment Regimen Intensity & Healthcare Utilization - RWE Study

## Status: COMPLETE - analysis, README, and LinkedIn draft done. Pending: review,
## push to GitHub.

## REVISION NOTE
The original design (medication adherence via PDC, comparing adherent vs.
non-adherent patients) was abandoned after data exploration: Synthea generates
continuous, gap-free medication refill records (only 56 gaps >0 days across
15,384 medication transitions), so PDC = ~100% for all 296 patients - no
variation to analyze. CV events (Stroke/MI/CHF/Cardiac Arrest) were also found
to be near-zero (1/296) within any 12-month window, even with a broadened
definition - too rare for a quantitative outcome at this cohort size.

## Research Question (Revised)
Among a synthetic cohort of patients with hypertension on antihypertensive/
statin medications, how does **treatment regimen intensity** (monotherapy vs.
combination therapy with 2+ antihypertensive drug classes) relate to
**healthcare utilization (hospitalizations) and total healthcare costs** over a
12-month period - benchmarked against Medicare-scale cost patterns from CMS
SynPUF? Lifetime CV diagnosis prevalence (Stroke/CHD/CHF/Cardiac Arrest) is
reported as descriptive cohort context.

## Why This Project
- RWE is the **#2 trending HEOR topic for 2026-27** (per ISPOR), and medication
  adherence studies are a classic, widely-used RWE design in pharma/payer
  analytics.
- Directly relevant to RWE Data Scientist / RWD Analyst roles at top MNCs (IQVIA,
  Optum, Aetion, Flatiron Health, Komodo Health, Evidera).
- Builds on the candidate's healthcare analytics + SQL/Python background and
  HEOR-adjacent publications (PMJAY).

## Target Audience / Roles
RWE Analyst, Healthcare Data Analyst (Pharma), HEOR Analyst, Market Access Analyst.

## Disease Area / Cohort
Hypertension / Cardiovascular Disease (CVD) - patients on antihypertensive
medications and/or statins.

## Cohort Definition (Final)
- 296 patients with a Hypertension diagnosis, on antihypertensive/statin
  medications, with >= 365 days of follow-up data after their index date
- **Index date:** first qualifying CV medication on/after HTN diagnosis date
- **Observation window:** 12 months from index date

## Comparison Groups
- **Monotherapy:** 1 antihypertensive drug class active during the 12-month
  window (n=145)
- **Combination therapy:** 2+ antihypertensive drug classes (CCB, ARB, ACEI,
  beta-blocker, diuretic) active during the window (n=151)

## Outcome Measures
- **Primary:** Hospitalization rate (inpatient/emergency encounters) and total
  healthcare cost, both over the 12-month window
- **Secondary/descriptive:** % of each group with a lifetime CV diagnosis
  (Stroke, Coronary Heart Disease, Chronic CHF, Cardiac Arrest); demographics
  (age at index, gender)
- **Cost benchmark:** SynPUF Medicare beneficiary costs by chronic condition
  flags (population-level context, not patient-level join)

## Known Data Limitations
- Hypertension diagnosis age is artificially clustered at ~18.0 years for ~75%
  of patients (Synthea module artifact - assigns HTN at "adult transition" age,
  not realistic epidemiology). Documented as a limitation in the write-up.
- CV events are rare in any 12-month window at this cohort size (n=296) -
  reported as lifetime prevalence only, not as a 12-month outcome.

## Datasets & Data Strategy
- **Primary cohort: Synthea** (synthetic patient generator) - generate a
  hypertension/CVD population including demographics, medications, encounters,
  conditions, and costs. Used to compute PDC and clinical/cost outcomes.
- **Cost benchmark: CMS SynPUF** (Synthetic Medicare claims) - used separately
  (not patient-level joined) to benchmark/validate cost figures against
  Medicare-scale claims patterns, adding RWE credibility.
- Source links and download/generation steps to be documented in `data/README.md`
  when data acquisition begins.

## Methodology / Approach
1. Generate synthetic patient population (hypertension/CVD) using Synthea
2. Extract medication records -> compute PDC per patient over a 1-year window
3. Classify cohort: Adherent (PDC >= 80%) vs Non-adherent (PDC < 80%)
4. Extract outcomes: CV-related encounters/conditions, all-cause
   hospitalizations, total costs
5. Compare outcomes between groups (descriptive stats + basic significance
   tests, e.g., chi-square, t-test)
6. Benchmark cost figures against SynPUF Medicare claims patterns
7. Visualize: PDC distribution, outcome comparisons, cost comparisons
   (Tableau/Python)
8. Write up as an RWE deliverable: research question, methodology, findings,
   limitations, recommendations

## Tech Stack
Python (pandas, numpy, matplotlib/seaborn, scipy for stats), SQL (SQLite for
cohort/PDC queries), Synthea (synthetic data generation), Tableau or Python for
final visuals.

## Deliverables
- `data/` - Synthea-generated dataset + SynPUF benchmark data, with README on
  sourcing/generation (no PHI, synthetic only)
- `sql/` - cohort definition, PDC calculation, and outcome aggregation queries
- `notebooks/` - analysis notebooks (PDC calculation, cohort comparison, stats)
- `visuals/` - charts/dashboard exports (PDC distribution, outcomes, cost
  comparisons)
- `README.md` - consulting-style write-up (problem, methodology, insights,
  recommendations, limitations)
- `linkedin_post.md` - draft post summarizing the project

## Key Risks / Considerations
- Claims/medication data requires careful date-range logic for PDC - validate
  calculations on a small sample first
- Must clearly label data as synthetic, not real patient data
- Avoid overstating causal claims - frame findings as "associations" given
  synthetic/observational data limitations
- SynPUF is used for cost benchmarking context only, not patient-level
  integration - this should be clearly explained in the write-up

## Next Steps
- [x] Set up project folder structure (data/notebooks/visuals)
- [x] Source Synthea 1K sample + CMS SynPUF benchmark data
- [x] Build cohort, regimen classification, and outcomes analysis (notebook)
- [x] Generate visuals, README write-up, LinkedIn post draft
- [ ] User review of README/visuals/LinkedIn drafts
- [ ] Initialize git repo and push to GitHub (github.com/Drlaxmi)
