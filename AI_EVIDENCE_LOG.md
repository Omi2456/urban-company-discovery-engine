# Urban Company AI Evidence Log

**Last verified:** 9 December 2026  
**Scope:** Urban Company public-feedback discovery engine; MVP validation is the next project phase.  
**Evidence snapshot:** 1,966 public records: 1,533 Google Play reviews, 417 Apple App Store reviews, and 16 curated Reddit excerpts. The pipeline produced 46 detailed AI label outputs; 44 passed quote and schema checks and 2 were excluded from findings. A 40-row annotation worksheet is organized into 20 development and 20 holdout records.

## Discovery engine at a glance

The engine turns public feedback into a reviewable research workflow: it collects permitted public records, normalizes and deduplicates them, screens for relevance, extracts journey and service themes, checks every cited excerpt against its source text, and presents findings through a searchable evidence browser and source-linked chat.

Its design supports the Urban Company questions in the brief: expectations after booking, service triggers, repeat or alternative choices, reasons people give for booking again or not, off-app options, segment differences where the evidence states them, and unmet needs that may inform MVP hypotheses.

## Evidence and quality checks

| Area | Evidence in the current snapshot |
|---|---|
| Dataset integrity | 1,966 unique records; source URLs use HTTPS; excerpts stay within the 25-word publication limit; dataset, manifest and aggregate snapshot agree |
| Source mix | Google Play, Apple App Store and curated Reddit excerpts are represented, with source-level counts and available dates, languages and ratings |
| Link check | 30/30 sampled Play links and 30/30 sampled Apple links were reachable; 16/16 Reddit links were access-restricted during the automated check |
| AI screening and extraction | 46 detailed outputs were produced using a versioned, source/language-balanced workflow |
| Quote and schema checks | 44 outputs passed exact-quote and field validation; 2 were excluded from findings |
| Annotation worksheet | 40 rows split evenly between development and holdout; controlled values match the project schema and all 40 excerpts match the supplied source text |
| Research experience | The discovery workspace offers source-linked answers, retrieved excerpts and a no-key fallback; the optional Groq integration can provide generated summaries |
| Build and delivery | The Next.js preview/build succeeded on the discovery branch; production publication follows the repository’s review and deployment workflow |

## How the workflow works

1. Collect bounded public Google Play and Apple App Store reviews, plus permitted public discussion excerpts.
2. Normalize text and metadata, deduplicate records, and retain source, date, language and rating when available.
3. Apply privacy filtering to published excerpts and hashed IDs to AI cache records; keep raw full text, usernames and private databases out of the public snapshot.
4. Screen for relevance, first-hand status and brand context; extract journey stage, friction, trigger, outcome, workaround and explicit repeat evidence.
5. Validate structured fields and exact quote substrings; preserve unknown values rather than infer details.
6. Publish aggregate views and short excerpts with links back to source pages.
7. Use development and holdout worksheet rows as the basis for a separate human review and model-comparison pass.

## Interpreting the evidence

The 1,966 count describes public records, not unique people, households, bookings, completed services or repeat-booking events. App-store feedback can concern the app, customer support or an individual service incident. The 16-record Reddit set is a curated public sample. Collection methods and audiences differ across sources, so source totals are best read separately.

People who post publicly are self-selected. The snapshot is useful for finding and comparing hypotheses, while customer-level return behaviour and population prevalence are questions for subsequent MVP research. The 90-day repeat-booking metric requires authorized booking-cohort data; public posts alone do not contain that outcome.

## Annotation worksheet and next validation step

The project-owner-submitted worksheet contains 40 records, with development and holdout splits preserved. Its controlled categorical fields match the project schema, and each quoted excerpt matches the supplied text within the publication limit. The supplied ZIP records AI assistance in an earlier worksheet draft; accordingly, this artifact is described as a submitted annotation worksheet, rather than as an independently human-authored gold standard.

The worksheet notes indicate that 22 Google Play links were not directly verified, 7 Apple rows point to general listing pages, and 11 Reddit links were access-restricted. These source-access notes are retained so the next reviewer can prioritize link-level checks. The worksheet has not yet been compared field-by-field with model outputs; that comparison is the next validation step before reporting model accuracy or human agreement.

## Discovery-to-MVP handoff

The current engine provides a source-linked evidence base, a repeatable analysis workflow, and a research interface for turning public feedback into MVP hypotheses. For the next phase, carry the strongest evidence-backed themes into returner and non-returner interviews, compare potential opportunity areas, and validate the 90-day repeat-booking metric with authorized cohort data.

## Related project resources

- Dataset snapshot: [docs/DATASET_ADEQUACY.md](docs/DATASET_ADEQUACY.md)
- Annotation procedure: [docs/ANNOTATION_GUIDE.md](docs/ANNOTATION_GUIDE.md)
- Evaluator walkthrough: [docs/EVALUATOR_TEST_PLAN.md](docs/EVALUATOR_TEST_PLAN.md)
- Discovery-engine pull request: [PR #8](https://github.com/Omi2456/urban-company-discovery-engine/pull/8)

