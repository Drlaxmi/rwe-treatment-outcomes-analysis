# LinkedIn Post Draft

---

**Option A (Insight-led)**

Does adding more blood pressure medications cost more - and does it actually
reduce hospitalizations?

I ran a Real-World Evidence (RWE) style analysis on a synthetic cohort of 296
hypertension patients, comparing those on a single antihypertensive
(monotherapy) vs. those on 2+ drug classes (combination therapy):

📊 Combination therapy patients had ~2x higher healthcare costs over 12 months
(median $258 vs $129, p<0.001)

📊 Monotherapy patients showed a numerically higher hospitalization rate (9.7%
vs 6.6%) - but this was NOT statistically significant (p=0.46), likely due to
sample size. I reported it honestly rather than overselling it.

📊 Benchmarking against CMS Medicare claims data (SynPUF, ~116K beneficiaries):
patients flagged with ischemic heart disease/stroke have ~8.6x higher annual
costs than those without - underscoring why upstream hypertension management
matters for cost containment.

This project used Synthea (synthetic EHR) + CMS SynPUF (synthetic Medicare
claims) - fully synthetic, no real patient data - and Python (pandas, scipy,
seaborn) for the analysis.

Full write-up + code: [GitHub link]

#HealthcareAnalytics #RealWorldEvidence #HEOR #DigitalHealth #DataScience

---

**Option B (Career-framing led)**

As someone transitioning from clinical practice + healthcare strategy into
healthcare analytics, I wanted to get hands-on with the kind of Real-World
Evidence (RWE) analysis that pharma and payer teams run every day.

So I built a small RWE study from scratch:
🔹 Defined a patient cohort and index date (standard pharmacoepidemiology
   design)
🔹 Classified treatment regimens (mono vs. combination antihypertensive
   therapy)
🔹 Compared healthcare utilization & costs between groups
🔹 Benchmarked findings against Medicare-scale claims data (CMS SynPUF)

Key takeaway: combination therapy costs significantly more in the short term
(p<0.001) - but I also found a result that was NOT statistically significant,
and I think that's just as important to report clearly as the significant ones.

Synthetic data (Synthea + CMS SynPUF), Python/pandas/scipy - full project on
GitHub: [link]

#HEOR #RWE #HealthcareAnalytics #CareerChange #AIinHealthcare

---

## Notes
- Replace `[GitHub link]` with the actual repo URL once pushed.
- Consider attaching `visuals/01_cohort_outcomes_overview.png` and
  `visuals/03_cost_benchmark_comparison.png` as post images.
- Pick Option A or B (or blend) depending on whether this is part of a series
  (B works well as an intro post for the whole 5-project series).
