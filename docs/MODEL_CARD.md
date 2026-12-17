# Model card — retrospective churn ranking

## Intended use

Educational comparison of behavioural patterns and capacity-constrained ranking. Not approved for operational decisions, automatic user contact, or future predictions. Input metrics and outcome may overlap in time; only dated pre-outcome features and independently subsequent outcomes can validate prospective prediction.

## Data and validation

- 13,307 eligible labelled users. Stratified split at user level: 7,984 train, 2,661 validation, 2,662 test (429 positives).
- Seed 42. Preprocessing inside training pipelines; six comparison candidates including prevalence and activity-only benchmarks. Hyperparameter selection on stratified training folds. Calibration uses training data; validation sets the threshold with contact capacity. Test withheld from candidate and threshold selection.
- 658 eligible users with unknown outcomes have demonstration scores but no accuracy claim. Review rows are not scored.
- IDs, label, eligibility flags, cluster and split are not features. Data is synthetic; no protected demographic data. Device/engagement subgroup metrics are diagnostics, not a fairness certification.

| Candidate | Training CV average precision |
|---|---:|
| Logistic regression | 0.370 |
| Histogram gradient boosting | 0.360 |
| Random forest | 0.359 |
| Decision tree | 0.327 |
| Activity-only logistic regression | 0.314 |
| Prevalence baseline | 0.161 |

Selected logistic model: 0.354 held-out AP (95% bootstrap CI 0.311–0.400), ROC-AUC 0.724 (0.698–0.749). AP is 2.19 times held-out prevalence (0.161). Test accuracy 74.7% is lower than the all-retained baseline's 83.9% because accuracy alone rewards the majority class. Recall 47.3% (203 / 429), precision 31.2%; 448 false positives and 226 false negatives. The model remains limited. Diagnostics are in `comparison.csv`, `calibration.csv`, `pr_curve.csv`, `roc_curve.csv`, `subgroups_test.csv`, `ablation.csv` and `importance.csv`.

Validation-selected threshold 0.23 produced 24.5% validation contact rate and 24.46% test contact rate. Separately, ranking the top 25% of test scores captures 207 of 429 observed churn cases; 665 selected, precision 31.1%, lift 1.93×. Do not confuse ranking capacity with threshold results or causal uplift.

Feature permutation importance measures decline in AP when shuffled; correlated features can share signal. Local explanations replace one feature with its training median or mode and measure the calibrated score change. They are not additive or causal and correlated features can make them unstable. Outputs are educational.

## Release gates for a real implementation

Obtain timestamped telemetry and a documented outcome definition; separate feature/label windows and split temporally; validate drift and subgroup error rates; resolve review records; compare economic utility and consent eligibility; use a randomized holdout for impact; assign monitoring/rollback ownership. Monitor data completeness, calibration, score stability, precision/recall when labels mature, guardrail metrics and experiment effect. Retraining triggers are proposed, not currently operational. No production deployment, API, or real-user treatment is demonstrated.
