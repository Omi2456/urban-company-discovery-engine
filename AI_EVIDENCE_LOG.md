# Urban Company AI Evidence Log

**Last verified:** 9 December 2026
**Scope:** Discovery engine and public research evidence; the MVP is a separate next phase.
**Current snapshot:** 1,966 public records: 1,533 Google Play, 417 Apple App Store, and 16 curated Reddit excerpts. Of 46 AI outputs, 44 pass quote/schema checks and 2 are excluded. Human annotation and blind-holdout evaluation have not been completed, so no accuracy or human-agreement claim is made.

This log records the Urban Company discovery workflow, its evidence snapshot, its quality checks and the work that remains for later validation.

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
| Research chat | Next.js workspace chat retrieves published evidence; optional Groq summaries cite retrieved excerpts; no-key fallback remains available | Implemented on the open discovery-engine PR; run the fixed question review before making answer-quality claims |
| Deployment | Read-only published snapshot and Next.js workspace are available in the project workflow | Preview/build checks pass on the branch; production merge and owner-controlled deployment remain separate |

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

## Evidence gaps carried into MVP work

The workflow requests up to 2,500 Play reviews across English/Hindi and newest/relevant sorts, collects available Apple pages, and includes the existing curated Reddit sample. Actual yield is determined by pagination, deduplication and source availability. Reddit API collection needs an already-approved app and configured secrets; no access-control bypass is permitted.

The latest user-supplied worksheet contains 40 rows with 20 development and 20 holdout IDs. Its controlled categorical fields match the project schema, and all 40 evidence quotes match the supplied excerpts within the 25-word limit. These are structural checks against the worksheet, not checks against every original source page.

The worksheet's notes show source verification is incomplete: 22 Google Play links were not verified directly, the 7 Apple rows use general listing URLs, and the 11 Reddit links were inaccessible. The worksheet originated as AI-assisted labeling. It is retained as a user-finalized AI-assisted artifact, not independent human ground truth; it must not be imported as `data/human_labels.csv` or used to calculate accuracy. The published snapshot therefore continues to report zero independent human labels and zero blind holdout comparisons.

This is sufficient to move from engine implementation into MVP discovery. Later work can add permitted public sources, independently verified annotations, returner/non-returner interviews and authorized booking-cohort data. Those activities are needed to validate the 90-day repeat-booking opportunity, but they do not prevent starting the MVP.

## Related artifacts

- Dataset snapshot and limitations: [docs/DATASET_ADEQUACY.md](docs/DATASET_ADEQUACY.md)
- Annotation procedure: [docs/ANNOTATION_GUIDE.md](docs/ANNOTATION_GUIDE.md)
- Evaluator walkthrough: [docs/EVALUATOR_TEST_PLAN.md](docs/EVALUATOR_TEST_PLAN.md)

## Discovery-to-MVP handoff, 12 December 2026

The discovery engine is an exploratory, source-linked research workspace. Its public evidence and AI labels support problem exploration; they do not establish customer-level 90-day repeat booking. Continue to use the source excerpts for hypotheses and interview prompts, and carry source verification and independent annotation as later validation tasks.

The chat-and-layout update is in [PR #8](https://github.com/Omi2456/urban-company-discovery-engine/pull/8). Production merge and deployment remain owner-controlled.

