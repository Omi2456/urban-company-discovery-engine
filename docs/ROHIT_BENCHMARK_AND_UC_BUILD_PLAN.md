# Benchmark: Rohit's SIP Discovery Engine

**Reference reviewed:** [Rohit9252/sip-discovery-engine](https://github.com/Rohit9252/sip-discovery-engine), its public documentation, and [live reference app](https://sip-discovery-engine-nine.vercel.app/).
**Urban Company scope:** public Google Play and Apple App Store reviews plus a small, carefully qualified Reddit sample; Google Play remains the main source.
**Assessment:** the engine now follows the reference's multi-source, evidence-first architecture and is ready for an exploratory deployment. Its evidence scale and independent evaluation are still smaller and less mature.

## Feature comparison

| Standard | Rohit's reference | Urban Company engine | Gap |
|---|---|---|---|
| Collection breadth | 312,157 collected SIP-related posts across app stores, Reddit, YouTube and TradingQ&A; 3,003 detailed labels | 1,966 current records: 1,533 Google Play, 417 Apple App Store, 16 curated Reddit; 44 quote-valid AI labels | Same multi-source idea, far smaller evidence volume. Reddit is a very small sample; Play and Apple coverage expanded in the latest automated run. |
| Staged classification | Keyword filter, AI relevance/first-time pass, detailed extraction and code rules | Relevance screen, detailed extraction, source-balanced batch selection, schema and quote checks | Pattern is similar; UC labels remain exploratory. |
| Story-led experience | One page moves from problem and findings through journey, opportunity areas, model checks and chat | One page now leads with coded signals, adds a friction-by-journey grid, source stories and a fixed chat input; audit detail is expandable | Product flow follows the same pattern; the UC research question and evidence are domain-specific. |
| Counted research findings | Nine brief questions with explicit bases, numerators and denominators; journey and opportunity views | Research-question, journey/friction, source coverage, evidence browser and retrieval chat use precomputed, integrity-checked data | Core reporting pattern is present; small labelled sample limits confident ranking. |
| Evidence and chat guardrails | Exact quotes, supported n-of-N claims, vague-claim controls and pre-call investment refusal | Exact quote/schema gate; chat retrieves published evidence and has a no-key retrieval fallback | Partial parity. Expand adversarial chat checks before treating it as an evaluated analyst. |
| Human evaluation | Reviewed 30-item golden set, 20-post blind holdout, field scores and recall/chat checks; below-bar results remain visible | Annotation, split and evaluator workflow exists; human labels = 0 and holdout scores = 0 | Main parity gap. Do not claim classifier accuracy yet. |
| Deployment | Local collection/analysis; Vercel reads precomputed JSON; optional chat calls AI | Local/GitHub Actions collection; Streamlit reads integrity-checked precomputed files; optional chat calls AI | Same separation. The repository changes need to reach `main` before Streamlit deployment. |

Reference counts describe its SIP project; they are not acceptance thresholds or Urban Company claims. The useful standard is to report coverage, limitations and below-bar model results honestly.

## Data adequacy and next steps

The latest 1,966-row multi-source snapshot is enough to deploy the evidence browser and prepare exploratory interview hypotheses. The 44 quote-valid AI labels are about 2.2% of the corpus and have not been checked by an independent annotator. The 16 Reddit records are too few to establish source triangulation. App-store reviews and public discussions are self-selected and do not verify bookings.

The latest collection run yielded 1,533 Google Play records, 417 Apple RSS reviews and 16 curated Reddit excerpts. The workflow requested up to 2,500 Play records across newest/relevant English and newest Hindi. Actual yield depends on pagination, duplicates, feed availability, and authorized API access. Reddit OAuth collection only runs if an already-approved app is configured; there is no bypass.

For stronger model evaluation, work toward 100 valid detailed labels, then independently annotate a frozen sample of about 40, split into development and blind holdout where the pool permits. These are practical targets, not guarantees. Report per-field scores, disagreements, quote failures and actual sample sizes. If the model quota or source yield is lower, report what was achieved rather than implying the target was met.

Public sources cannot explain silent non-returners or calculate 90-day repeat booking. That requires real customer interviews and authorized, linked booking-cohort data. Keep those as separate discovery work before choosing the MVP problem.

## Release gates

- [x] Public CSV, aggregate snapshot and manifest are checked against each other; unsupported source types, malformed labels and invalid quote states fail validation.
- [x] Read-only dashboard checks the CSV checksum, row count, source counts and aggregate integrity.
- [x] Exact quote/schema failures are excluded from AI research counts.
- [x] Documentation distinguishes source records from customers/bookings and AI labels from human validation.
- [ ] Merge the open GitHub pull request and inspect the resulting Actions collection yield and URL audit.
- [ ] Independently annotate a frozen sample and report holdout metrics before making accuracy claims.
- [ ] Conduct customer research and use authorized cohort data before choosing a retention root cause.
