# Proposed retention experiment

**Decision owner:** hypothetical growth product manager. Analyst: design/readout; data engineering: event quality and eligibility; privacy/product: intervention approval. No Waze team or campaign was actually engaged.

## Charter

Question: Does a consented, relevant onboarding/support intervention increase 30-day retention among an eligible low-engagement cohort relative to business-as-usual? First obtain dated behaviour and subsequent outcomes, stable consent/eligibility and a measured baseline. Define retention in advance as a qualifying app activity in days 23–30 after assignment (this is a proposed definition, not the supplied label).

- Treatment: neutral opt-in onboarding/support message; control: current experience.
- Randomize at user ID level, stratified by device and initial engagement if practicable, 1:1. Keep assignment stable; exclude employees, duplicates, recent opt-outs and infeasible records before randomization. Do not select using contemporaneous labels.
- Primary endpoint: intention-to-treat absolute retention difference and two-sided 95% CI; all assigned users included under the predefined missing-outcome policy.
- Guardrails: opt-out, support complaints, notification volume, accessibility, no unsafe in-drive messaging, app performance. Set limits and approval criteria before launch. Check sample-ratio mismatch and telemetry health before inference.
- Planning assumptions only: baseline 70%, MDE +5 percentage points, alpha 0.05, power 0.80. Normal approximation yields 1,251 users per arm, or 1,390 per arm allowing 10% outcome loss. Recompute when an actual baseline and variance are known. This experiment may require a larger eligible population than the snapshot has.
- Avoid repeated significance peeking; freeze analysis and measurement window. Report denominators, effect/CI, guardrails and missingness.
- Scale only if effect, economics, privacy and guardrails support the decision; otherwise iterate or stop.

## Illustrative business case

Example contact volume 1,000, RM50 per incremental retained user, RM2/contact. Assumptions, not actual Waze costs/values or experiment outcomes. Incremental benefit = contacts × lift × value; cost = contacts × contact cost. At 2%, 5%, 8% absolute lift, expected net values = RM−1,000, RM500, RM2,000. Break-even = 4 percentage points. Actual economics require verified retention value, cost, reachable population and measured causal effect. Model precision is not incremental lift.

## Delivery gates (proposed schedule)

Weeks 1–2: confirm date windows, event integrity, consent and baseline; design intervention and success criteria.
Weeks 3–4: security/privacy/product review; validate assignment, instrumentation, sample size and experiment plan.
Next 30 days: fixed-window pilot with guardrail monitoring and preplanned analysis; no premature declarations of success.
After endpoint: analyst readout, economics sensitivity, go/iterate/stop decision and monitoring.
