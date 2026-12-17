# Release and candidate verification checklist

## Verified in the finished build
- [x] SHA-256 of input and all processed outputs verified.
- [x] Full classification and segmentation pipeline run, not quick mode.
- [x] 19 automated data and pipeline tests passed; SQLite integrity and foreign keys passed.
- [x] Eighteen SQL business queries executed with saved results.
- [x] Three notebooks generated with executed analytical outputs and charts.
- [x] Workbook opened with six sheets, native chart, formulas and cached KPI/scenario values; no cached error cells.
- [x] Eight-slide deck opened, native charts confirmed and every slide rendered/inspected.
- [x] Six-page PDF rendered and inspected.
- [x] Offline dashboard JavaScript smoke test: six page renders, filter counts, capacity updates, CSV export invocation and three campaign scenarios.

## Before public posting or use in an interview
- [ ] Read the README and run the workflow yourself, then verify and explain the outputs.
- [ ] Confirm the source dataset's upstream origin and licence/redistribution terms. The complete delivered archive is for individual review.
- [ ] If rights are uncertain, share only your own written analysis/aggregate visuals after checking permitted use. Do not push the full raw data, row-level extracts, scores or HTML that embeds user rows.
- [ ] Open dashboard in Chrome or Edge. Run the optional browser QA script (requires installed Playwright and browser); inspect all pages and mobile layout. Real browser execution was unavailable here.
- [ ] Import and validate Power BI queries/measures in Desktop if a native PBIX is desired; there is no PBIX in this delivery.
- [ ] If using remote GitHub Actions or Docker, execute locally/remotely and inspect results. These configurations are included but were not run externally.
- [ ] Add your own truthful author attribution, document AI assistance as appropriate, review the model card. Do not claim actual operational results, causal impact, or a guaranteed interview.
