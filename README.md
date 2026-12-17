# Waze User Retention & Decision Intelligence

**End-to-end product analytics portfolio | Python · SQL · Statistics · Machine Learning · Excel · BI**

> **Decision:** Prioritise research into low-engagement users and validate a retention intervention in a randomized experiment before deployment. This is an independent educational case study using a supplied synthetic Waze snapshot, not a Waze internal project.

## Start here

1. **[Interactive dashboard](dashboard/index.html)** — unzip the project and double-click the HTML file. No server or internet required. Six sections: executive overview, engagement, quality, personas, model and campaign lab.
2. **[Executive decision brief](report/Retention_Decision_Brief.pdf)** — six-page decision narrative, evidence, limitations and next steps.
3. **[Stakeholder presentation](report/Retention_Stakeholder_Presentation.pptx)** — eight slides, editable PowerPoint charts and speaker notes.
4. **[Excel analytics workbook](report/Retention_Analytics.xlsx)** — device selector, native chart, data quality sheet, model metrics and an editable scenario calculator.
5. **[Technical workflow](docs/TECHNICAL_GUIDE.md)** — reproducible setup, notebooks, SQL, model and BI import instructions.
6. **[Interview walkthrough](docs/INTERVIEW_GUIDE.md)** — explain your decisions, show evidence, and practise technical questions.

![Observed churn by engagement](assets/engagement.png)

## Business situation

A product growth team needs to identify groups with high observed churn, determine what evidence is reliable, and evaluate whether a targeted retention test would be worth running. The dataset contains one row per user, a monthly activity snapshot, device/tenure attributes and some observed churn labels, but no dates, user journey events, campaign outcomes or revenue. Therefore, descriptive relationships and retrospective ranking are feasible; forward-looking prediction and causal ROI are not validated.

| Outcome | Result |
|---|---:|
| Source users | 14,999 |
| Known outcomes | 14,299 |
| Churn / retention among known outcomes | 17.74% / 82.26% |
| Unknown outcomes | 700 (not assumed retained) |
| Distinct records flagged for review | 1,034 |
| Behavioural modelling eligibility | 13,965 users (13,307 labelled) |
| Low vs high activity observed churn | 37.96% vs 7.80% (4.87×) |
| Eligible-only low vs high activity | 36.58% vs 7.81% |
| Selected logistic model, held-out ROC-AUC | 0.724 |
| Average precision vs prevalence baseline | 0.354 vs 0.161 (2.19×) |
| Holdout recall / precision at frozen threshold 0.23 | 47.3% / 31.2% |
| Top 25% risk rank, holdout churn captured / precision | 48.3% / 31.1% |
| SQL business questions | 18, executed |
| Dataset/pipeline automated tests | 19 passed |

**Key insight:** Low-activity users account for 973 of 2,536 observed churn cases. Even after quality exclusions, the association persists. An exploratory adjusted logistic model estimated low-vs-high activity odds ratio 7.40 (95% CI 6.46–8.48); this is not a risk ratio or evidence of causation.

![Capacity trade-off](assets/capacity.png)

**Recommendation:** First resolve source ambiguities and collect dated features and a subsequent outcome window. Then test a consented intervention. Set a contact capacity and evaluate calibrated scores only after temporal validation. Under illustrative RM50 per incremental retention and RM2 per contact, a 4% absolute incremental lift is break-even; the current dataset cannot establish actual lift or financial impact.

## Architecture

```mermaid
flowchart LR
    A[Supplied CSV] --> B[Ingest and validate]
    B --> C[Quality rules and review queue]
    C --> D[Clean analytical snapshot]
    D --> E[Descriptive and statistical analysis]
    D --> F[Eligible model cohort]
    F --> G[Train CV, validation, held-out test]
    F --> H[Unsupervised personas]
    E --> I[SQLite star schema and SQL]
    G --> I
    H --> I
    I --> J[Offline dashboard / Excel / BI import]
    I --> K[Executive brief / stakeholder deck]
    J --> L[Proposed randomized pilot]
```

| Area | Evidence in this repository |
|---|---|
| Acquisition & provenance | `data/raw/`, source SHA-256 and manifest; immutable raw CSV |
| Data quality | `src/quality.py`, exceptions, review records, missingness, sensitivity tests |
| SQL and modelling | `data/waze.db`, five dimensions, fact, views, keys and indexes; `sql/` query extracts |
| Statistics | `src/analysis.py`, effect sizes, Wilson intervals, multiple-testing adjustment, adjusted odds |
| Machine learning | `src/model.py`, six benchmarks, training-fold preprocessing and tuning, calibration, frozen validation threshold, separate holdout |
| Segmentation | `src/segments.py`, silhouette/stability checks, two descriptive personas |
| Decision support | `dashboard/`, `report/`, `power_bi/`, assumption-driven campaign analysis |
| Engineering | config, versioned run manifest, unit/reconciliation tests, GitHub Actions workflow template, Dockerfile |
| Communication | decision brief, presentation, model card, data dictionary, experiment and interview guides |

## Reproduce the analytical core

Python 3.11+ recommended (versions pinned to those used for the saved run; see [technical guide](docs/TECHNICAL_GUIDE.md)). From the extracted project directory:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.pipeline
python -m src.make_assets
python -m src.build_dashboard
python -m unittest discover -s tests -p test_pipeline.py -v
```

For the existing results, no Python installation is required to read the PDF, open the Excel/PowerPoint files, or launch the dashboard. Python reruns the data, SQL and ML outputs; see the technical guide for report regeneration requirements. Run the full pipeline rather than `--quick` for comparable results. Models are local files; do not load untrusted pickle/joblib artifacts.

## Scope and integrity

* Data is educational/synthetic. The supplied file is not live telemetry; original upstream URL/licence was not verified here. Confirm redistribution rights before making the archive, row-level dashboard or source data public. Keep it private until then.
* There is no date column, cohort observation window, route/geolocation, revenue, campaign assignment or intervention outcome. Do not present fabricated monthly trends, maps, causal experiments, or revenue.
* The model is a contemporaneous classification demonstration, not a production future churn predictor. Same-window activity could overlap the label definition. All model metrics refer to eligible labelled records.
* Power BI is supplied as a star schema import kit, DAX and Power Query instructions; no native PBIX or live service deployment is claimed. Browser dashboard is instead delivered as a complete offline HTML report. Real browser visual QA could not be run in the build environment; JavaScript smoke tests and analytics validation are documented.
* A GitHub Actions workflow and Dockerfile are included for future execution, not claimed as hosted or built on external services.
* No real campaign was launched and no actual financial results were achieved.

[Model card](docs/MODEL_CARD.md) · [Data dictionary](docs/DATA_DICTIONARY.md) · [Experiment plan](docs/EXPERIMENT_PLAN.md) · [Quality & remediation](docs/REMEDIATION.md) · [BI import kit](power_bi/README.md)
