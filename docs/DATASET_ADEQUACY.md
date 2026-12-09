# Google Play dataset adequacy

**Snapshot assessed:** 9 December 2026
**Published corpus:** 812 Google Play India reviews
**Decision:** enough to deploy the evidence browser and generate app-friction hypotheses; not enough to validate the full Urban Company service journey or make a retention claim.

## What is in this snapshot

| Measure | Current value |
|---|---:|
| Google Play reviews | 812 |
| Date span | 26 Aug 2017–8 Dec 2026 |
| English / Hindi | 726 / 86 |
| 1 / 2 / 3 / 4 / 5 star | 471 / 42 / 51 / 39 / 209 |
| Detailed AI outputs returned | 23 |
| Quote- and schema-usable AI labels | 22 (2.7% of reviews) |
| Independent human labels / holdout scores | 0 / 0 |

The collection is a convenience sample built from newest and relevant English reviews and newest Hindi reviews. Pagination, ranking and language coverage affect what is returned. The star ratings are the distribution among people who chose to review the app, not customer satisfaction prevalence. A source URL is a traceability aid and does not prove continued visibility of the individual review.

## Is this enough?

**For an exploratory app-friction engine: yes, with caveats.** The 812 records provide a useful searchable corpus and enough material to identify candidate themes around the app, booking flow, support and stated service incidents. The dashboard is deployable with this snapshot, and its aggregate counts are tied to the published CSV and checksum.

**For a strong discovery conclusion or AI quality claim: not yet.** Only 22 records currently have detailed AI labels that pass quote and schema checks. That is too small to rank opportunities confidently or establish field-level model reliability. Labels have not been checked by an independent human, and there is no frozen holdout score.

**For Urban Company service quality or 90-day repeat booking: no.** Google Play reviews can describe app problems or a single service experience. They do not prove a completed booking, identify unique customers, reveal silent non-returners, or link a later booking to an earlier one. More Google Play reviews cannot supply those missing facts.

## What more data would help

Keep the collection Google Play-only as requested. For a more stable app-friction read, expand to roughly **2,000–3,000 unique reviews** if permitted pagination yields that volume, with coverage across recent and older dates, star ratings, and English/Hindi. This is a practical research target, not a statistical guarantee; collection must record actual yield and avoid describing ranking-based reviews as representative.

More raw reviews alone are not enough. Before using AI theme counts to choose an MVP problem, aim for at least **100 quote- and schema-valid detailed labels** and independently annotate a frozen sample of about **40** (development plus holdout). Report per-field scores and disagreements. If the provider quota or available labels prevent that, publish the smaller numbers and do not claim model accuracy.

The central business question still needs evidence outside public reviews: qualifying customer interviews with returners and non-returners, plus authorized internal booking-cohort data to measure a 90-day repeat outcome. Those inputs cannot be generated from public app reviews.

## Interpretation rules

- The counted unit is a public review record, not a person, household, booking, or customer.
- A complaint does not establish churn; praise does not establish retention.
- Unknown or unstated fields stay unknown; do not infer city, household, referral or repeat behavior from language or rating.
- AI labels remain exploratory until independent human annotation and a blind holdout evaluation are complete.
- Use the dataset to prepare interview probes and test app-related hypotheses, not to claim population prevalence or select a final root cause.

## Scope change from the earlier mixed-source snapshot

The prior 959-row publication included 812 Google Play, 124 Apple App Store, 18 Reddit and 5 Trustpilot records. This project now publishes Google Play only, per the project owner's direction. The prior mixed-source AI pilot had 44 usable labels; after applying the single-source scope, the current Play-only dataset has 22 usable labels. The old figures are historical and are not used in current findings.
