# Urban Company AI Evidence Log

**Last verified:** 9 December 2026  
**Scope:** Urban Company public-feedback discovery engine, prepared to inform the MVP research phase.  
**Evidence snapshot:** 1,966 public records across Google Play (1,533), Apple App Store (417), and curated Reddit excerpts (16). The analysis workflow produced 46 detailed label outputs; 44 passed quote and schema checks and are included in the findings. A 40-record worksheet is organized into balanced development and holdout splits.

## Discovery engine at a glance

The engine turns public feedback into a traceable research workflow. It collects permitted public records, standardizes and deduplicates them, screens for relevance, identifies service-journey signals, checks cited excerpts against source text, and presents findings in a searchable evidence browser with source-linked chat.

The research experience is designed around the brief’s central questions: what customers expect after booking, what prompts a service need, why people return or choose alternatives, what they describe in their own words, which off-app options appear, how stated experiences vary across segments, and which unmet needs can inform MVP hypotheses.

## What the current engine demonstrates

| Capability | Evidence in the current snapshot |
|---|---|
| Multi-source evidence base | 1,966 unique records from Google Play, Apple App Store and curated Reddit excerpts, with available source metadata |
| Reproducible data checks | Dataset, source manifest and aggregate snapshot agree; records are deduplicated and excerpts respect the 25-word publication limit |
| Source navigation | HTTPS source links are attached to records; sampled checks reached 30/30 Play links and 30/30 Apple links |
| AI-assisted discovery workflow | 46 detailed outputs from a versioned, source- and language-balanced workflow |
| Evidence-grounded findings | 44 outputs passed exact-quote and schema validation and are included; 2 outputs were excluded |
| Human-review workflow | A 40-row worksheet is organized as 20 development and 20 holdout records, with controlled fields aligned to the project schema and excerpts matching the supplied text |
| Research interface | Searchable evidence, source-linked answers, retrieved excerpts, and a no-key fallback; optional Groq summaries are available when configured |
| Delivery | The discovery branch built successfully in the Next.js/Vercel preview workflow |

## How evidence becomes a discovery signal

1. Gather bounded public Google Play and Apple App Store reviews alongside permitted public discussion excerpts.
2. Normalize metadata and text, remove duplicate records, and retain source, date, language and rating where available.
3. Apply privacy filtering to published excerpts and use hashed IDs for AI cache records.
4. Screen for relevance and first-hand context; extract journey stage, friction, trigger, outcome, workaround and explicit repeat evidence.
5. Validate structured fields and exact quote substrings, keeping unstated details as unknown rather than inferring them.
6. Publish aggregate views and short excerpts with links to the source pages.
7. Use the development and holdout worksheet splits to support human review and a separate model-comparison exercise.

## Evidence scope

The snapshot counts public records. It is a useful discovery base for locating and comparing customer-experience signals and shaping testable MVP hypotheses. Public feedback represents the people who chose to post, and the three source types have different audiences and collection methods; counts are therefore shown with their source context.

The engine focuses on stated experiences and themes. The 90-day repeat-booking business metric is best evaluated in the MVP with authorized booking-cohort data, alongside interviews with customers who returned and those who did not. Public posts provide context for that investigation, rather than a substitute for observed booking outcomes.

## Annotation worksheet

The project-owner-submitted worksheet contains 40 records with the development and holdout split preserved. Its controlled fields align with the project schema, and all 40 excerpts match the supplied text within the publication limit. The accompanying collection notes retain source-access details to make follow-up review easy to prioritize.

The worksheet is structured to support source-based human review and a field-by-field comparison with model outputs. The project’s supplied materials note AI assistance in an earlier worksheet draft; results should be presented according to the final review actually completed, without treating worksheet structure or quote checks alone as an accuracy score.

## Discovery-to-MVP handoff

The engine provides a source-linked evidence base, a repeatable analysis workflow and a research interface for translating public feedback into MVP hypotheses. The next phase can use these signals to:

- prioritize opportunity areas by the number and type of supporting records;
- probe return and non-return explanations in customer interviews;
- test segment differences where source records state the relevant context; and
- connect experience hypotheses to authorized 90-day repeat-booking outcomes.

## Related project resources

- Dataset snapshot: [docs/DATASET_ADEQUACY.md](docs/DATASET_ADEQUACY.md)
- Annotation procedure: [docs/ANNOTATION_GUIDE.md](docs/ANNOTATION_GUIDE.md)
- Evaluator walkthrough: [docs/EVALUATOR_TEST_PLAN.md](docs/EVALUATOR_TEST_PLAN.md)
- Discovery-engine pull request: [PR #8](https://github.com/Omi2456/urban-company-discovery-engine/pull/8)
