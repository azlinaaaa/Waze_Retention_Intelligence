# Review findings addressed

| Issue in a typical first portfolio version | Upgrade shipped | Remaining constraint |
|---|---|---|
| Generic business framing | Explicit decision, stakeholder roles, success criteria, decision gates | Hypothetical case, not actual Waze stakeholders |
| Unclear data source | Exact supplied CSV, checksum, manifest, schema | Original upstream licence/URL not verified; no live data |
| Missing labels treated as retained | Unknown separate; 700 outcomes preserved; diagnostic missingness | Missingness mechanism cannot be established |
| Logical anomalies and silent editing | 6 auditable rule checks; 1,034 distinct users in review; sensitivity analysis | Require source owner before correcting; not proof of bad source values |
| Weak SQL | SQLite star schema, 5 dimensions, keys/indexes, 18 business queries and outputs | No longitudinal data, so no time/cohort modelling |
| Charts without evidence | Disaggregated counts/rates and intervals, sensitivity, correlations and adjusted associations | Neither correlation nor adjustment proves causality |
| Multiple uncorrected tests | Nine exploratory comparisons, effect sizes and Holm correction | Exploratory, not preregistered research |
| Model accuracy claims | Six benchmarks, stratified train/val/test, calibrated scores, AP, recall, confusion matrix and CIs | Same-snapshot only, limited recall and false positives |
| No operational threshold reasoning | Validation-selected threshold under capacity; held-out capacity curve | No production threshold recommendation without temporal validation |
| No segment profiles | Two descriptive personas, silhouette and seed sensitivity | Modest separation; labels not real identities |
| Black-box model | Permutation importance, subgroup metrics and local feature-perturbation score changes | Not causal; no protected features or fairness certification |
| No business economics | Editable assumption-driven cost/lift calculator and break-even | No real revenue, campaign or realised ROI |
| No experiment | Randomized test plan with sample-size assumptions and guardrails | No experiment conducted |
| Static presentation | Offline interactive dashboard, editable Excel, 8-slide stakeholder deck, 6-page brief | Native Power BI file not generated; browser visual tests pending |
| No repeatability | Modular pipeline, config, version pins, checksum, SQL outputs, tests and CI template | CI not externally run; Docker unbuilt |
| Oversold professional claims | Explicit limitations, interview guide, accurate resume bullets | Candidate should personally run and explain project |
