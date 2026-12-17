# Hiring manager walkthrough

## What to show in 3 minutes

1. Open the README, then the offline dashboard. Say: "The business question is which behavioural groups should be researched first, and what evidence would justify a retention pilot."
2. Show the executive overview and engagement analysis: 14,999 users, 17.74% observed churn; low vs high activity 37.96% vs 7.80%. Explain the denominator and avoid causal language.
3. Open quality: 1,034 review records; show why 700 missing labels are unknown and why you kept all observed outcomes for descriptive analysis but excluded questionable behaviour from modelling.
4. Explain SQL: a single user snapshot grain and five dimensions; show one CTE/window query and its actual output.
5. Model page: six benchmarks, CV AP selection, 0.354 holdout AP vs 0.161 prevalence, threshold recall 47.3%, 448 false positives. Acknowledge majority-class accuracy is misleading.
6. Campaign lab: change uplift to zero to demonstrate cost and scenario sensitivity. End with a randomized pilot and temporal validation, not an assertion of achieved savings.

## Interview practice

| Question | Key points to demonstrate |
|---|---|
| Why are there two analysis cohorts? | Observed labels describe the whole snapshot; behavioural model excludes unresolved inconsistent rows. Sensitivity supports the engagement association. |
| How did you handle missing labels? | Preserve unknown, compare observed features, exclude supervised fitting/evaluation. Small standardized differences do not prove missing at random. |
| Why not optimise accuracy? | Churn minority. Baseline accuracy 83.9%, zero recall. AP and capacity trade-offs are more appropriate. |
| How did you prevent data leakage? | Exclude ID/label/target-derived features, fit preprocessing in folds, validation for threshold, test held out. Still need time windows, because same-window activity may overlap churn. |
| Why logistic regression? | Best mean training CV AP here, interpretable baseline; small CV differences do not guarantee superiority everywhere. |
| What is the difference between 4.87× and adjusted OR 7.40? | Unadjusted rate ratio vs adjusted odds ratio, not the same scale; both associations. |
| Why not send messages to high scores now? | Future performance, calibration, intervention consent, cost, and causal uplift unverified; randomized pilot required. |
| What is a star schema? | One user fact, five many-to-one dimensional joins. No invented date dimension. |
| How did you test the project? | Automated checks on raw data, outcomes, rule overlaps, split, model outputs, SQL integrity and reconciliation. Node smoke test; real browser QA to run locally. |
| What would you change with real event logs? | Dated feature window, future label window, temporal splits, cohort retention and monitoring, randomized outcomes. |

## Suggested resume bullets (adapt only after you have verified and can explain your work)

- Developed an end-to-end product retention analytics case study on 14,999 synthetic user records using Python, SQL, Excel and interactive BI-style reporting; implemented auditable data quality checks, identifying 1,034 unique review records.
- Analysed engagement patterns and built a SQLite dimensional model with 18 executed analytical queries; observed 37.96% churn among low-activity users versus 7.80% among high-activity users.
- Benchmarked six classification approaches and evaluated a calibrated logistic model on an independent eligible holdout (ROC-AUC 0.724; average precision 0.354 versus 0.161 prevalence baseline); designed a capacity-constrained retention experiment.

Do not write “reduced Waze churn”, “generated RM500”, “deployed to Waze”, “built a native Power BI dashboard”, or “predicted real-world churn” based on this case. Explain any use of AI assistance honestly. Run the project yourself, inspect the code, and make defensible decisions before claiming authorship or skills. The project improves portfolio evidence but does not guarantee an interview.
