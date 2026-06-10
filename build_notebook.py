"""Generates analysis.ipynb from cell definitions. Run once to (re)build the notebook."""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

cells.append(nbf.v4.new_markdown_cell("""\
# Treatment Regimen Intensity & Healthcare Utilization - RWE Study

**Research Question:** Among a synthetic cohort of patients with hypertension on
antihypertensive/statin medications, how does treatment regimen intensity
(monotherapy vs. combination therapy with 2+ antihypertensive drug classes)
relate to healthcare utilization (hospitalizations) and total healthcare costs
over a 12-month period - benchmarked against Medicare-scale cost patterns from
CMS SynPUF?

**Data:** Synthea 1K synthetic patient population (primary cohort) + CMS
DE-SynPUF 2008 Beneficiary Summary Sample (cost benchmark). Both datasets are
fully synthetic - no real patient data.

See `../CLAUDE.md` for full project design and `data/README.md` for data
sources.
"""))

cells.append(nbf.v4.new_code_cell("""\
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import os

sns.set_theme(style="whitegrid")
os.makedirs("../visuals", exist_ok=True)
"""))

cells.append(nbf.v4.new_markdown_cell("## 1. Load Data"))

cells.append(nbf.v4.new_code_cell("""\
conditions = pd.read_csv("../data/synthea_1k/csv/conditions.csv", parse_dates=['START','STOP'])
meds = pd.read_csv("../data/synthea_1k/csv/medications.csv", parse_dates=['START','STOP'])
patients = pd.read_csv("../data/synthea_1k/csv/patients.csv", parse_dates=['BIRTHDATE','DEATHDATE'])
encounters = pd.read_csv("../data/synthea_1k/csv/encounters.csv", parse_dates=['START','STOP'])

# Normalize timezones (some files are tz-aware, some are not)
for df_, cols in [(conditions, ['START','STOP']), (meds, ['START','STOP']),
                   (patients, ['BIRTHDATE','DEATHDATE']), (encounters, ['START','STOP'])]:
    for c in cols:
        df_[c] = pd.to_datetime(df_[c]).dt.tz_localize(None)

print(f"Patients: {len(patients):,}")
print(f"Conditions: {len(conditions):,}")
print(f"Medications: {len(meds):,}")
print(f"Encounters: {len(encounters):,}")
"""))

cells.append(nbf.v4.new_markdown_cell("""\
## 2. Cohort Definition

- Patients with a **Hypertension** diagnosis
- On **antihypertensive/statin medications**
- **Index date** = first qualifying CV medication on/after Hypertension diagnosis date
- **Inclusion:** >= 365 days of follow-up data after index date
- **Observation window:** 12 months from index date
"""))

cells.append(nbf.v4.new_code_cell("""\
htn = conditions[conditions['DESCRIPTION'].str.contains('Hypertension', case=False, na=False)]
htn_patients = set(htn['PATIENT'])
print(f"Patients with Hypertension diagnosis: {len(htn_patients)}")

CV_MED_KEYWORDS = (
    "statin|amlodipine|lisinopril|losartan|hydrochlorothiazide|metoprolol|"
    "atenolol|chlorthalidone|valsartan|enalapril"
)
cv_meds = meds[meds['DESCRIPTION'].str.contains(CV_MED_KEYWORDS, case=False, na=False, regex=True)].copy()
cv_meds = cv_meds[cv_meds['PATIENT'].isin(htn_patients)]

ANTIHTN_KEYWORDS = (
    "amlodipine|lisinopril|losartan|hydrochlorothiazide|metoprolol|atenolol|"
    "chlorthalidone|valsartan|enalapril|olmesartan"
)
antihtn_meds = cv_meds[cv_meds['DESCRIPTION'].str.contains(ANTIHTN_KEYWORDS, case=False, na=False, regex=True)]

print(f"Patients on CV meds (statin/antihypertensive): {cv_meds['PATIENT'].nunique()}")
"""))

cells.append(nbf.v4.new_code_cell("""\
# Index date = first CV medication on/after first Hypertension diagnosis
htn_first = htn.groupby('PATIENT')['START'].min().rename('htn_date')
cv_meds_idx = cv_meds.merge(htn_first, on='PATIENT')
cv_meds_post = cv_meds_idx[cv_meds_idx['START'] >= cv_meds_idx['htn_date']]
index_dates = cv_meds_post.groupby('PATIENT')['START'].min().rename('index_date').reset_index()

# Determine each patient's data availability end (death date or dataset generation date)
DATA_END = pd.Timestamp("2020-04-28")
last_med_date = meds.groupby('PATIENT')['START'].max().rename('last_med_date')
patients_idx = patients.set_index('Id')

cohort = index_dates.merge(last_med_date, on='PATIENT')
cohort = cohort.merge(
    patients_idx[['DEATHDATE', 'BIRTHDATE', 'GENDER', 'RACE']],
    left_on='PATIENT', right_index=True, how='left'
)
cohort['data_end'] = cohort['DEATHDATE'].fillna(DATA_END)
cohort['data_end'] = cohort[['data_end', 'last_med_date']].max(axis=1)
cohort['followup_days'] = (cohort['data_end'] - cohort['index_date']).dt.days

# Apply inclusion criterion: >= 365 days follow-up
cohort_full = cohort.copy()
cohort = cohort[cohort['followup_days'] >= 365].copy()
cohort['window_end'] = cohort['index_date'] + pd.Timedelta(days=365)

print(f"Patients before follow-up filter: {len(cohort_full)}")
print(f"Final cohort (>= 365 days follow-up): {len(cohort)}")
"""))

cells.append(nbf.v4.new_markdown_cell("""\
## 3. Treatment Regimen Classification

Classify each patient's antihypertensive regimen during the 12-month window
into drug classes (CCB, ARB, ACE inhibitor, beta-blocker, diuretic), then group
patients into **Monotherapy** (1 class) vs **Combination therapy** (2+ classes).
"""))

cells.append(nbf.v4.new_code_cell("""\
def classify_drug(desc):
    \"\"\"Map a medication description to one or more antihypertensive drug classes.\"\"\"
    classes = set()
    d = desc.lower()
    if 'hydrochlorothiazide' in d or 'chlorthalidone' in d:
        classes.add('Diuretic')
    if 'amlodipine' in d:
        classes.add('CCB')
    if 'olmesartan' in d or 'losartan' in d or 'valsartan' in d:
        classes.add('ARB')
    if 'lisinopril' in d or 'enalapril' in d:
        classes.add('ACEI')
    if 'atenolol' in d or 'metoprolol' in d:
        classes.add('Beta-blocker')
    return classes


def regimen_classes(patient_id, window_start, window_end):
    \"\"\"Return the set of antihypertensive drug classes active at any point during the window.\"\"\"
    pmeds = antihtn_meds[antihtn_meds['PATIENT'] == patient_id]
    classes = set()
    for _, row in pmeds.iterrows():
        s = row['START']
        e = row['STOP'] if pd.notna(row['STOP']) else window_end
        if s < window_end and e > window_start:
            classes |= classify_drug(row['DESCRIPTION'])
    return classes


cohort['regimen_classes'] = cohort.apply(
    lambda r: regimen_classes(r['PATIENT'], r['index_date'], r['window_end']), axis=1
)
cohort['n_classes'] = cohort['regimen_classes'].apply(len)
cohort['regimen_group'] = np.where(cohort['n_classes'] <= 1, 'Monotherapy', 'Combination (2+)')

print(cohort['n_classes'].value_counts().sort_index().rename('n_patients'))
print()
print(cohort['regimen_group'].value_counts())
"""))

cells.append(nbf.v4.new_markdown_cell("""\
## 4. Outcomes

- **Hospitalization rate:** count of inpatient/emergency encounters during the
  12-month window
- **Total healthcare cost:** sum of `TOTAL_CLAIM_COST` across all encounters
  during the window
- **Lifetime CV diagnosis (descriptive):** whether the patient has *ever* been
  diagnosed with Stroke, Coronary Heart Disease, Chronic CHF, or Cardiac Arrest
  (not restricted to the 12-month window - reported for cohort context only)
"""))

cells.append(nbf.v4.new_code_cell("""\
CV_DX_PATTERN = "Stroke|Myocardial Infarction|Coronary Heart Disease|Cardiac Arrest|Chronic congestive heart failure"

def hosp_count_and_cost(patient_id, window_start, window_end):
    pe = encounters[
        (encounters['PATIENT'] == patient_id)
        & (encounters['START'] >= window_start)
        & (encounters['START'] < window_end)
    ]
    hosp = pe[pe['ENCOUNTERCLASS'].isin(['inpatient', 'emergency'])]
    return len(hosp), pe['TOTAL_CLAIM_COST'].sum()

def has_lifetime_cv_dx(patient_id):
    pc = conditions[
        (conditions['PATIENT'] == patient_id)
        & (conditions['DESCRIPTION'].str.contains(CV_DX_PATTERN, case=False, na=False))
    ]
    return len(pc) > 0

outcomes = cohort.apply(
    lambda r: hosp_count_and_cost(r['PATIENT'], r['index_date'], r['window_end']), axis=1
)
cohort['hospitalizations'] = [x[0] for x in outcomes]
cohort['total_cost'] = [x[1] for x in outcomes]
cohort['any_hospitalization'] = cohort['hospitalizations'] > 0
cohort['lifetime_cv_dx'] = cohort['PATIENT'].apply(has_lifetime_cv_dx)
cohort['age_at_index'] = (cohort['index_date'] - cohort['BIRTHDATE']).dt.days / 365.25

cohort[['PATIENT','regimen_group','n_classes','hospitalizations','total_cost','lifetime_cv_dx','age_at_index','GENDER']].head()
"""))

cells.append(nbf.v4.new_markdown_cell("## 5. Cohort Characteristics"))

cells.append(nbf.v4.new_code_cell("""\
demo_summary = cohort.groupby('regimen_group').agg(
    n=('PATIENT', 'count'),
    mean_age_at_index=('age_at_index', 'mean'),
    pct_female=('GENDER', lambda s: (s == 'F').mean() * 100),
    pct_lifetime_cv_dx=('lifetime_cv_dx', lambda s: s.mean() * 100),
).round(1)
demo_summary
"""))

cells.append(nbf.v4.new_markdown_cell("""\
**Note on age:** Synthea's hypertension module assigns the diagnosis at a fixed
"adult transition" age (~18.0 years) for the majority of patients, regardless of
realistic onset age. This is a known synthetic-data artifact and is documented
as a limitation - it does not affect the regimen-intensity comparison, which is
based on medication data, but means age should not be over-interpreted as a
realistic clinical variable in this dataset.
"""))

cells.append(nbf.v4.new_markdown_cell("## 6. Primary Outcomes: Monotherapy vs. Combination Therapy"))

cells.append(nbf.v4.new_code_cell("""\
outcome_summary = cohort.groupby('regimen_group').agg(
    n=('PATIENT', 'count'),
    mean_hospitalizations=('hospitalizations', 'mean'),
    pct_with_any_hospitalization=('any_hospitalization', lambda s: s.mean() * 100),
    mean_total_cost=('total_cost', 'mean'),
    median_total_cost=('total_cost', 'median'),
).round(2)
outcome_summary
"""))

cells.append(nbf.v4.new_code_cell("""\
# Statistical comparisons
mono = cohort[cohort['regimen_group'] == 'Monotherapy']
combo = cohort[cohort['regimen_group'] == 'Combination (2+)']

# Chi-square test: any hospitalization (categorical) vs regimen group
contingency = pd.crosstab(cohort['regimen_group'], cohort['any_hospitalization'])
chi2, p_chi2, _, _ = stats.chi2_contingency(contingency)

# Mann-Whitney U test: total cost (non-normal, skewed cost data)
u_stat, p_mw = stats.mannwhitneyu(mono['total_cost'], combo['total_cost'], alternative='two-sided')

print("Contingency table (any hospitalization):")
print(contingency)
print(f"\\nChi-square test (hospitalization vs regimen group): chi2={chi2:.3f}, p={p_chi2:.3f}")
print(f"Mann-Whitney U test (total cost, mono vs combo): U={u_stat:.1f}, p={p_mw:.3f}")
"""))

cells.append(nbf.v4.new_markdown_cell("## 7. Visualizations"))

cells.append(nbf.v4.new_code_cell("""\
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))

# Regimen distribution
cohort['regimen_group'].value_counts().plot(
    kind='bar', ax=axes[0], color=['#4C72B0', '#DD8452']
)
axes[0].set_title('Cohort by Regimen Intensity')
axes[0].set_xlabel('')
axes[0].set_ylabel('Number of Patients')
axes[0].tick_params(axis='x', rotation=0)

# Hospitalization rate
(cohort.groupby('regimen_group')['any_hospitalization'].mean() * 100).plot(
    kind='bar', ax=axes[1], color=['#4C72B0', '#DD8452']
)
axes[1].set_title('% Patients with >=1 Hospitalization\\n(12-month window)')
axes[1].set_xlabel('')
axes[1].set_ylabel('% of Patients')
axes[1].tick_params(axis='x', rotation=0)

# Total cost distribution
sns.boxplot(data=cohort, x='regimen_group', y='total_cost', hue='regimen_group',
            ax=axes[2], palette=['#4C72B0', '#DD8452'], legend=False)
axes[2].set_title('Total Healthcare Cost\\n(12-month window)')
axes[2].set_xlabel('')
axes[2].set_ylabel('Total Cost (USD)')

plt.tight_layout()
plt.savefig('../visuals/01_cohort_outcomes_overview.png', dpi=150, bbox_inches='tight')
plt.show()
"""))

cells.append(nbf.v4.new_code_cell("""\
# Regimen class composition
class_counts = pd.Series([c for classes in cohort['regimen_classes'] for c in classes]).value_counts()

fig, ax = plt.subplots(figsize=(6, 4))
class_counts.plot(kind='bar', ax=ax, color='#55A868')
ax.set_title('Frequency of Antihypertensive Drug Classes in Cohort')
ax.set_ylabel('Number of Patients Using Class')
ax.tick_params(axis='x', rotation=30)
plt.tight_layout()
plt.savefig('../visuals/02_drug_class_frequency.png', dpi=150, bbox_inches='tight')
plt.show()
"""))

cells.append(nbf.v4.new_markdown_cell("""\
## 8. Cost Benchmark: CMS SynPUF (Medicare-Scale Context)

The Synthea cohort (n=296) is small. To add real-world scale context, we compare
average annual costs in our cohort against the CMS DE-SynPUF 2008 Beneficiary
Summary Sample (~116K synthetic Medicare beneficiaries), segmented by chronic
condition flags (Ischemic Heart Disease, Stroke/TIA). This is a **population-level
benchmark**, not a patient-level join.
"""))

cells.append(nbf.v4.new_code_cell("""\
synpuf = pd.read_csv("../data/synpuf_sample1/DE1_0_2008_Beneficiary_Summary_File_Sample_1.csv")

# Total annual reimbursement = IP + OP + Carrier (Part B)
cost_cols = ['MEDREIMB_IP', 'MEDREIMB_OP', 'MEDREIMB_CAR']
synpuf['total_annual_cost'] = synpuf[cost_cols].sum(axis=1)

# SP_ISCHMCHT / SP_STRKETIA: 1 = has condition, 2 = does not have condition
synpuf['has_ihd'] = synpuf['SP_ISCHMCHT'] == 1
synpuf['has_stroke_tia'] = synpuf['SP_STRKETIA'] == 1
synpuf['has_cv_condition'] = synpuf['has_ihd'] | synpuf['has_stroke_tia']

synpuf_summary = synpuf.groupby('has_cv_condition')['total_annual_cost'].agg(['count','mean','median']).round(2)
synpuf_summary.index = ['No CV condition flag', 'Has IHD and/or Stroke/TIA flag']
synpuf_summary
"""))

cells.append(nbf.v4.new_code_cell("""\
fig, ax = plt.subplots(figsize=(7, 4.5))

comparison = pd.DataFrame({
    'Group': ['Synthea: Monotherapy', 'Synthea: Combination (2+)',
              'SynPUF: No CV condition flag', 'SynPUF: Has IHD/Stroke flag'],
    'Mean Annual Cost (USD)': [
        mono['total_cost'].mean(),
        combo['total_cost'].mean(),
        synpuf_summary.loc['No CV condition flag', 'mean'],
        synpuf_summary.loc['Has IHD and/or Stroke/TIA flag', 'mean'],
    ],
    'Source': ['Synthea cohort', 'Synthea cohort', 'SynPUF benchmark', 'SynPUF benchmark']
})

sns.barplot(data=comparison, x='Group', y='Mean Annual Cost (USD)', hue='Source', ax=ax, dodge=False)
ax.set_title('Mean Annual Healthcare Cost: Study Cohort vs. Medicare-Scale Benchmark')
ax.tick_params(axis='x', rotation=20)
plt.tight_layout()
plt.savefig('../visuals/03_cost_benchmark_comparison.png', dpi=150, bbox_inches='tight')
plt.show()
"""))

cells.append(nbf.v4.new_markdown_cell("## 9. Save Final Cohort Dataset"))

cells.append(nbf.v4.new_code_cell("""\
output_cols = [
    'PATIENT', 'GENDER', 'RACE', 'age_at_index', 'index_date', 'window_end',
    'n_classes', 'regimen_group', 'hospitalizations', 'any_hospitalization',
    'total_cost', 'lifetime_cv_dx'
]
cohort[output_cols].to_csv('../data/analysis_cohort.csv', index=False)
print(f"Saved {len(cohort)} patients to data/analysis_cohort.csv")
"""))

cells.append(nbf.v4.new_markdown_cell("""\
## 10. Summary of Findings (draft - to be refined into README)

- Final cohort: **296** hypertension patients on antihypertensive/statin therapy
  with >= 12 months of follow-up data.
- **145 (49%)** were on **monotherapy** and **151 (51%)** on **combination
  therapy** (2+ antihypertensive drug classes) during the 12-month observation
  window.
- Monotherapy patients had a **higher hospitalization rate** but **lower total
  healthcare costs** than combination-therapy patients - see statistical test
  results above for significance.
- Diuretics (hydrochlorothiazide/chlorthalidone) were the most common drug
  class, often combined with CCBs and ARBs.
- Cost benchmarking against CMS SynPUF shows [fill in after running] - useful
  for contextualizing whether the synthetic cohort's cost magnitudes are
  plausible at Medicare scale.

**Limitations:**
- Synthetic data (Synthea + SynPUF) - findings are illustrative, not real-world
  evidence.
- Hypertension diagnosis age artificially clustered at ~18 years (Synthea
  artifact).
- Small cohort size (n=296) limits statistical power, especially for rare
  events (CV events excluded as a 12-month outcome for this reason).
- SynPUF benchmark is population-level, not patient-level matched.
"""))

nb['cells'] = cells
with open('notebooks/analysis.ipynb', 'w') as f:
    nbf.write(nb, f)

print("Notebook written to notebooks/analysis.ipynb")
