# Project execution tracker

**Purpose:** Internal execution control for the NextLeap Urban Company graduation project. This is not part of the AI Evidence Log. Update statuses only after verification.

## Engine release

| Workstream | Current verified state | Next action | Owner |
|---|---|---|---|
| Public corpus | 870 rows: 811 Play Store, 43 Apple App Store, 16 Reddit manual excerpts | Improve source diversity and inspect recoverability of the historical 7,266-row snapshot; do not inflate counts | Engine |
| Additional public sources | 5 Trustpilot and 2 Reddit excerpts curated in `data/public_review_seed.csv`; not yet imported into the published snapshot | Add the seed import step after the active AI collection run completes, then verify manifest counts | Engine |
| Corpus adequacy | Useful for exploratory app-friction hypotheses; not sufficient for repeat-booking root-cause claims | Add a visible adequacy/bias assessment and broaden permitted source mix | Engine |
| AI extraction | 32 detailed labels; schema 32/32 clean; exact quotes 32/32 valid | Extend to at least 40 if quota and source mix allow | Engine |
| Human golden set | No independent human labels yet | Owner labels the annotation artifact without viewing AI predictions | Project owner |
| Holdout evaluation | Evaluation code exists; no human holdout matches yet | Import labels and publish field/per-label metrics and disagreements | Engine + owner |
| Evaluator dashboard | Streamlit read-only dashboard code exists; live deployment not verified | Deploy on Streamlit Community Cloud and smoke-test without API key | Project owner |
| Legacy artifact privacy | Seven prior Actions artifacts contain full raw review text; current workflow no longer uploads them; expiry 15 Dec 2026 | Decide whether to delete after preserving only a privacy-filtered export; do not share raw artifact links | Project owner + engine |
| Primary research | Survey/interview source files not present in repo | Add anonymised actual responses and interview notes; no invented records | Project owner |
| Insight promotion | No final opportunity should be claimed from current public corpus alone | Triangulate human-checked public evidence with primary research and counterexamples | Joint |

## Project delivery beyond the engine

| Deliverable | Evidence required before marking complete |
|---|---|
| Business metric decomposition | Explicit 90-day cohort definition, customer-side behaviours, measurable leading indicators and data limitations |
| Primary research | 5–6 qualifying UC customers, returners and non-returners, more than one service category, total bookings recorded |
| Problem definition | Segment, journey moment, root cause, workaround, user value and business rationale supported by triangulation |
| AI-native MVP | Publicly deployed, real task works, no booking/messaging/account actions and no UC scraping |
| MVP user testing | At least 3 target users attempt real tasks; observed outcomes and iteration log |
| Success and guardrails | Business metric, leading indicators, guardrails, tool-choice evaluation and anti-unnecessary-service measure |
| Risks | Solution-specific failure modes and mitigations |
| Final deck | Maximum 10 slides; engine explanation, metric, findings, research, problem, MVP/testing, metrics, risks and limitations |

## Owner-only actions (do not automate or fabricate)

1. Independently annotate the generated golden-set CSV. Preserve annotation IDs and development/holdout split; do not look at model predictions before submitting labels.
2. Upload anonymised primary-research survey responses and interview notes that were actually collected. Remove names, phone numbers, addresses and booking documents.
3. Complete qualifying interviews and MVP tests with real participants if these have not yet happened.

## Definition of done for the engine

- Dataset integrity checks pass and the dashboard states the corpus unit of analysis.
- Source mix, dates, language, source types, AI-label coverage, missingness and bias are visible.
- Research questions show numerators, denominators, unknowns, source links and counterexamples.
- At least 40 detailed AI labels have passed schema and exact-quote checks, or the shortfall and reason are explicitly documented.
- Human labels are independent; holdout is frozen; field-level and per-label metrics, confusion and disagreements are reported.
- Read-only dashboard works without a model API key and source links are smoke-tested.
- No claim is made that public reviews estimate the 90-day repeat-booking rate.
