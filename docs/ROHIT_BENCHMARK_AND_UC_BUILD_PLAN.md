# Direct benchmark: Rohit's SIP Discovery Engine

**Reference reviewed:** [Rohit9252/sip-discovery-engine](https://github.com/Rohit9252/sip-discovery-engine), its README and architecture notes, plus the [live reference app](https://sip-discovery-engine-nine.vercel.app/).
**Urban Company scope:** Google Play reviews only, per the project owner's direction.
**Assessment:** The Urban Company engine follows the reference's evidence-first pipeline pattern and is deployable as a bounded research dashboard. It does not match the reference's evidence scale or evaluation maturity.

## Feature-by-feature comparison

| Standard | Rohit's reference | Urban Company engine | Assessment |
|---|---|---|---|
| Collection and data scope | 312,157 collected SIP-related posts across app stores, Reddit, YouTube and TradingQ&A; 3,003 detailed labels | 812 Urban Company India Google Play reviews; 22 usable detailed labels in the current snapshot | Same concept of public evidence, much smaller volume and one platform. Reviews concern app users and are not verified home-service bookings. |
| Staged classification | Keyword filter, AI relevance/first-time pass, detailed extraction pass and code rules | Two-pass relevance and detailed extraction, followed by quote/schema checks and aggregate export | Pattern matched. The Urban Company field taxonomy is distinct and its AI labels remain exploratory. |
| Counted research findings | Nine brief questions with explicit bases, numerators and denominators; journey and opportunity views | Research-question, journey/friction and evidence views use precomputed counts, known denominators, unknowns and excerpts | Core reporting pattern matched; small AI-labelled n limits conclusions. |
| Quote and unsupported-claim controls | Exact quotes checked; chat checks quotes and n-of-N claims, strips vague unsupported claims, and refuses investment advice before an AI call | Exact evidence quotes and schema are gated; the optional research chat retrieves published evidence and falls back to keyword retrieval without a key | Partial match. No completed benchmark-equivalent adversarial chat test suite or documented refusal score yet. |
| Human evaluation | 30-item reviewed golden set, 20-post blind holdout, field scores and recall/chat checks published. The reference reports below-bar results honestly: three of four key holdout fields are under 80%. | Evaluation and annotation workflows exist; current independent labels = 0 and holdout scores = 0 | Main parity gap. Do not claim the classifier is accurate or validated. |
| Deployment architecture | Local collection/analysis; Vercel reads precomputed JSON; only optional chat calls AI | Local/GitHub Actions collection; Streamlit reads checked, precomputed public files; optional chat calls AI | Same separation. Streamlit deployment needs the updated branch on GitHub; no key is needed for the evidence browser. |
| User testing and product validation | Reference documents tests and reported user/evaluation work for its own SIP MVP | This repo is the discovery engine; target-user interviews, MVP tests and a final product deck are not completed by the engine | These are separate project deliverables and require real participants/owner evidence. |

The reference's counts and scores describe its SIP project and are not acceptance thresholds or claims for Urban Company. Its own holdout table is a useful standard for honest reporting: results below the bar remain visible rather than being presented as validation.

## Data sufficiency for this project

The current 812-review sample is sufficient to deploy the review browser and prepare **app-related** interview hypotheses. Its 22 detailed labels (2.7% coverage) are insufficient for robust theme ranking or model-quality claims. The labels are split across 14 English and 8 Hindi reviews; no independent human labels or blind holdout scores exist.

If AI-assisted app-theme ranking is needed before MVP selection, collect more Google Play reviews only: target 2,000–3,000 unique records if permitted pagination returns them, ensure coverage across rating/date and English/Hindi, then label at least 100 reviews that pass all gates and independently annotate a frozen sample of about 40. Those are practical targets, not statistical guarantees. The current engine does not need more sources to be deployable.

Even a much larger Google Play set cannot establish home-service satisfaction or 90-day repeat booking. For those claims, the missing evidence is actual customer interviews and authorized booking-cohort data, not a higher Play Store row count.

## Release gates

- [x] Google Play-only publication enforced by export, snapshot reconciliation and dataset validation.
- [x] Read-only dashboard uses a CSV checksum, row count, source-count and aggregate-integrity gates.
- [x] Exact quote/schema failures are excluded from research counts.
- [x] Deployment instructions identify the app entry point, branch, dependencies and optional secret.
- [ ] Re-run collection on GitHub Actions after pushing/merging this branch; inspect actual yield and run URL checks.
- [ ] Complete human annotation and frozen holdout evaluation before making AI accuracy claims.
- [ ] Conduct customer research and use authorized cohort data before selecting a retention root cause.
