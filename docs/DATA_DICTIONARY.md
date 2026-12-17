# Data dictionary and KPI contract

**Grain:** one synthetic user; a single monthly activity snapshot. The observation month and churn timing are not supplied.

| Source column | Type | Meaning and caveat |
|---|---|---|
| ID | integer | Unique technical user identifier, not a model feature |
| label | categorical, nullable | Observed `churned` / `retained`; missing means unknown |
| sessions | non-negative integer | Monthly app opens |
| drives | non-negative integer | Monthly drive sessions |
| total_sessions | non-negative real | Estimated lifetime sessions; may not be internally consistent |
| n_days_after_onboarding | non-negative integer | Tenure in days, not a date |
| total_navigations_fav1 | non-negative integer | Navigations to first favourite location |
| total_navigations_fav2 | non-negative integer | Navigations to second favourite location |
| driven_km_drives | non-negative real | Recorded distance in kilometres during drives |
| duration_minutes_drives | non-negative real | Recorded driving minutes |
| activity_days | integer 0–31 | Days app was active in snapshot |
| driving_days | integer 0–31 | Days with driving activity |
| device | categorical | Android / iPhone |

Derived fields: `churn` = 1 churned, 0 retained, missing otherwise. `quality_flag_count` counts review rules applying; `eligible` requires none. `engagement`: Low 0–5, Medium 6–15, High 16–31 activity days. `tenure`: 0–90, 91–365, 366+ days. `persona`: label attached to fitted unsupervised cluster; review rows excluded. `split`: train / validation / test / unlabelled / review; only eligible known outcomes enter supervised splits.

| KPI | Formula | Boundary |
|---|---|---|
| Users | count distinct ID | All source rows after deduplication |
| Known outcomes | count non-null churn | Excludes unknown |
| Churn rate | sum(churn) / count(non-null churn) | Observed, not monthly future churn |
| Retention rate | 1 − observed churn rate | Among known outcomes |
| Review rate | unique review IDs / users | Rule-level counts may overlap |
| Churn concentration | segment churned / total observed churned | All observed labels by default |
| Recall | TP / (TP+FN) | Eligible known holdout |
| Precision | TP / (TP+FP) | Eligible known holdout |
| Capacity lift | top-capacity precision / holdout prevalence | Diagnostic, not uplift |
| Average precision | precision averaged across recall increments | Ranking performance |
| Campaign net benefit | contacts × (incremental retention lift × value − cost per contact) | Assumptions only, RM |
| Break-even lift | cost per contact / value per incremental retention | When value positive |

Fact `fact_user_snapshot` joins `dim_device`, `dim_engagement`, `dim_tenure`, `dim_segment`, `dim_quality` by the integer keys. Other analytical tables (scores, hypotheses, quality rules, comparison, scenarios, etc.) are independent extracts. For score data use ID and split to distinguish the held-out test from unlabelled users; training scores must not be presented as independent evidence.
