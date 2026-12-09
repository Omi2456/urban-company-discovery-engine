# Urban Company AI Evidence Log

**Last verified:** 9 December 2026
**Scope:** Discovery engine and public research evidence; the MVP is a separate next phase.
**Current snapshot:** 1,966 public records: 1,533 Google Play, 417 Apple App Store, and 16 curated Reddit excerpts. Of 46 AI outputs, 44 pass quote/schema checks and 2 are excluded. Human annotation and blind-holdout evaluation have not been completed, so no accuracy or human-agreement claim is made.

This log follows the supplied reference's evidence-led reporting style: checks, outcomes, limitations and incomplete work are kept visible. Rohit's project metrics are not transferred to Urban Company.

## Executive summary

The engine collects bounded public app reviews and discussion excerpts, normalises and deduplicates records, applies two-pass AI screening/extraction, validates structured labels and exact quotes, and publishes a privacy-filtered evidence browser with precomputed research views.

The current data is sufficient to deploy and begin MVP hypothesis testing. It is not sufficient to validate model quality, establish representative customer prevalence, or explain 90-day repeat booking. The Reddit slice is especially small. Public source records are not customers or verified bookings.

## Checks and status

| Check | Current evidence | Status |
|---|---|---|
| Dataset integrity | CSV, source counts, excerpt limits, manifest checksum and aggregate snapshot | Pass: 1,966 unique rows; all URLs use HTTPS; all excerpts are within 25 words; aggregate and manifest match |
| Source coverage | 1,533 Play, 417 Apple, 16 curated Reddit; date/language/rating coverage shown in snapshot | Mixed-source sample; coverage differs by platform |
| URL audit | Latest runner sample: 30/30 Play and 30/30 Apple reachable; 16/16 Reddit access-restricted | Checked 76 URLs; 403 means restricted, not necessarily deleted |
| AI screening/extraction | Versioned relevance pass and detailed extraction; source/language-balanced selection | 46 detailed outputs in snapshot; outputs remain hypotheses |
| Exact quotes and schema | Exact substring and field checks; invalid outputs excluded from findings | 44 valid, 2 excluded; 44/46 exact quote checks |
| Independent human labels | None recorded | Pending real annotation |
| Blind holdout scores | No matched human labels | Pending; no accuracy claim |
| Research chat | Retrieves published evidence; no-key fallback shows retrieved records | UI exists; evaluate adversarial prompts and unsupported claims before claiming benchmark parity |
| Deployment | Read-only Streamlit app uses checked public files | Code ready; live deployment/account remains owner action |

## Corpus and interpretation

The count is one public source record, not a unique person, household, booking, completed service or repeat-booking event. Play and Apple reviews may discuss the app, support or one service incident. The Reddit set consists of 16 curated public search excerpts and is not a complete or representative discussion corpus. Collection methods and audiences differ, so source counts are not directly comparable.

Reviewers are self-selected. Ratings are not customer satisfaction rates. Neither complaints nor praise establish churn or retention. A source URL supports traceability but does not prove that the individual item remains visible.

## Pipeline and safeguards

1. Collect bounded Google Play and Apple RSS reviews; optionally collect Reddit through an already-approved OAuth app, while retaining the existing curated Reddit sample.
2. Normalise text and metadata, deduplicate records, and retain source/date/language/rating where available.
3. Apply privacy filtering to public excerpts and hashed IDs to AI cache records; do not publish raw full text, usernames or the private database.
4. Screen relevance, first-hand status and brand context, then extract journey, friction, trigger, outcome, workaround and explicit repeat evidence.
5. Validate output schema and exact quote substrings; preserve unknown values instead of guessing.
6. Export aggregate findings and 25-word maximum excerpts; dashboard integrity checks compare CSV, manifest and aggregates.
7. Independently annotate development and frozen holdout samples before reporting field scores.

## Evidence required next

The workflow requests up to 2,500 Play reviews across English/Hindi and newest/relevant sorts, collects available Apple pages, and includes the existing curated Reddit sample. Actual yield is determined by pagination, deduplication and source availability. Reddit API collection needs an already-approved app and configured secrets; no access-control bypass is permitted.

Work toward 100 valid detailed AI labels and independently annotate about 40 frozen items if the available pool permits. These are practical targets, not guarantees. Report actual n, per-field results, disagreement examples and failed quote/schema checks. Human annotation requires a real person and cannot be generated by the model.

Use public evidence for interview hypotheses. To select a retention root cause, the project still needs actual interviews with returners and non-returners and authorized booking-cohort data for a real denominator and 90-day outcome.

## Related artifacts

- Dataset snapshot and limitations: [docs/DATASET_ADEQUACY.md](docs/DATASET_ADEQUACY.md)
- Reference benchmark and release gates: [docs/ROHIT_BENCHMARK_AND_UC_BUILD_PLAN.md](docs/ROHIT_BENCHMARK_AND_UC_BUILD_PLAN.md)
- Annotation procedure: [docs/ANNOTATION_GUIDE.md](docs/ANNOTATION_GUIDE.md)
- Evaluator walkthrough: [docs/EVALUATOR_TEST_PLAN.md](docs/EVALUATOR_TEST_PLAN.md)
