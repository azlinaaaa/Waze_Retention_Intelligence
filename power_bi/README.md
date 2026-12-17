# Power BI Desktop semantic model kit

A native PBIX has **not** been generated or tested. The complete offline HTML dashboard and Excel workbook are ready to use. The files here support building a genuine Power BI report locally from actual validated data, without inventing a PBIX.

## Import

1. Extract the ZIP. In Power BI Desktop, create a text parameter `pFolder` containing the absolute path to the project's `data/processed` folder (no trailing separator needed).
2. Create a blank query named `fnLoadCsv` using Advanced Editor and paste `fnLoadCsv.pq`. Then create six blank queries named exactly as in `Queries.pq` and paste the corresponding expression. Alternatively use Get Data > Text/CSV on the six fact/dimension CSV files; check your inferred types match the query.
3. Create one-to-many relationships on the appropriate keys below, active and single-direction from dimension to fact. Hide surrogate keys from report view. Sort engagement with an optional sort index (Low, Medium, High, Unknown).
4. Copy measures individually from `Measures.dax` using New Measure on the fact; format churn/retention/review/coverage as percentages. The model intentionally has no date dimension.
5. Validate with all slicers cleared: 14,999 users, 14,299 known outcomes, 2,536 churned, 11,763 retained, 700 unknown, 17.7355% churn, 1,034 review rows. Test Android: 5,327 users.
6. Import independent evaluation tables `comparison.csv`, `capacity_test.csv`, `subgroups_test.csv`, and `campaign_scenarios.csv` for standalone diagnostic visuals. Do not connect them as user-level facts or imply filters change global validation metrics. The user-level score file may be used as a separate drill-through table only after respecting split and eligibility.

| Dimension (1) | Key | Fact (*) |
|---|---|---|
| dim_device | device_key | fact_user_snapshot |
| dim_engagement | engagement_key | fact_user_snapshot |
| dim_tenure | tenure_key | fact_user_snapshot |
| dim_segment | persona_key | fact_user_snapshot |
| dim_quality | quality_status_key | fact_user_snapshot |

## Report page design

- Executive overview: Users, known outcomes, churn rate, retained, unknown labels KPI cards; observed churn rate by engagement; device and quality slicers.
- Engagement: clustered bar of known outcomes and churn, matrix across tenure/device/activity; tooltip counts and denominators.
- Quality: review user count, review rate; disposition; rule-level exceptions in a disconnected table (counts overlap).
- Segments: persona matrix with eligible users and observed churn; no marketing automation.
- Model: CV average precision chart; held-out capacity/recall/precision charts; annotate dataset/model limitations.
- Campaign: scenario net value table and break-even; hypothetical assumptions only.

Use navy #173B4B, teal #087F80, terracotta #C9654D, gold #C68C3D. Keep accessible contrast and avoid use of colour alone. Do not publish a live row-level report before confirming source rights.

The import code and DAX are provided as a Desktop implementation aid. They are not executed by the project pipeline; validate after import.
