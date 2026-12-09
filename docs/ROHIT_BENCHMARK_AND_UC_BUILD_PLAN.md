# Benchmark review: Rohit's SIP Discovery Engine and MVP

Reviewed on 8 December 2026 from the public repositories:
- https://github.com/Rohit9252/sip-discovery-engine
- https://github.com/Rohit9252/sip-ai-mvp

This is a design benchmark, not a claim that the Urban Company project has the same data, findings, or validation.

## What is worth adapting

### 1. A staged, resumable discovery pipeline
Rohit's engine separates collection, cheap filtering, first-pass relevance/ownership classification, deeper extraction, deterministic rules, aggregation, and static export. This is stronger than sending every raw post directly to one large prompt.

**Urban Company adaptation**
1. Collect public evidence from app stores and public discussions.
2. Normalise and deduplicate while retaining a source URL and collection metadata.
3. Use deterministic keyword/metadata filters to reduce irrelevant records.
4. AI pass 1: determine relevance, first-hand status, brand context and whether it describes an actual service journey.
5. AI pass 2: extract need trigger, category, city (only if explicit), journey stage, expectation, outcome, friction, alternative/workaround, and explicit repeat evidence.
6. Apply deterministic evidence and date rules.
7. Aggregate counts with denominators and source breakdowns.
8. Export precomputed JSON for a fast public research site.

### 2. Evidence-backed fields, not sentiment-only tags
Rohit's pass 2 requires source text to support extracted fields and checks exact quotes. We should apply the same principle: every important extracted fact should have an evidence span that is an exact substring of the source. Unsupported fields become unknown.

Urban Company-specific fields should distinguish:
- app/booking experience from actual service delivery;
- first-hand experience from questions, advice and second-hand stories;
- explicit repeat / explicit non-repeat / no repeat evidence;
- platform booking from direct/off-platform professional contact;
- planned, reactive, recurring and avoided needs;
- customer expectation from observed outcome.

### 3. Code rules around model output
Use deterministic rules for URL validation, quote matching, date parsing, category mapping, deduplication, and denominator calculations. Never let an LLM invent a 90-day repeat outcome from a star rating or complaint.

### 4. Evaluation before shipping
Rohit's public evidence log reports a 30-item reviewed golden set, a 20-item holdout, field-level scores, quote checks, recall checks, and known misses. His report also honestly shows several holdout fields below the stated 80% bar. We should emulate the transparency, not copy his scores or imply that our own model meets the same bar.

For Urban Company:
- create a stratified human-labelled set across sources, languages, ratings and journey stages;
- keep a holdout untouched by prompt/rule changes;
- report field-level agreement, macro precision/recall/F1 where applicable, confusion matrices and exact-quote validity;
- publish disagreements, failed examples and limits.

### 5. Static evidence site, live AI only where useful
Rohit's site reads precomputed JSON rather than collecting or classifying on page load. This keeps the reviewer experience fast and avoids spending API tokens on page visits.

Urban Company adaptation: static dashboard for findings, journey map, source coverage, evidence browser and evaluation results. Optional question-answering should retrieve from the checked evidence and aggregate fact sheet, with citation/quote checks. It must not imply a booking integration.

### 6. MVP quality and user testing
The SIP MVP uses code for calculations and fixed templates for high-stakes explanations; AI is limited to bounded follow-up questions and guarded. It documents architecture, decisions, hand checks, test cases, eval gates and user testing.

Urban Company adaptation: deterministic workflow for structured home-service planning and safety/guardrails; AI can clarify user-entered context and explain options, but should not invent urgency, diagnose hazards, recommend unnecessary services, book, or contact professionals. Test the prototype on real tasks with target users and log failures/iterations.

## What not to copy blindly

- SIP-specific multi-stage rules, labels, metrics and fund-advice guardrails do not transfer to home services.
- The 312,157 count and Rohit's reported evaluation scores are not benchmarks we can claim to match.
- His Reddit, YouTube and TradingQ&A source mix may not be accessible or compliant for our project; every source must be checked independently.
- His MVP's 525 unit tests, 16 end-to-end tests and user-testing outcomes are his reported project results, not ours.
- A large dataset does not prove representativeness. Public complaints overrepresent dissatisfied users and reveal little about silent non-returners.

## Urban Company build order

1. Collect Google Play, Apple public RSS and Reddit only through an already-approved OAuth Data API app; preserve source URL, publication date, language and source type. Reddit's public RSS was discontinued in November 2026 and new public API access requests closed on October 31, 2026.
2. Audit a deterministic URL sample and report reachability separately from authorship/content validity.
3. Run a bounded, source-language-stratified two-pass AI pilot. The implementation now has a separate first-pass screening table and a second-pass detailed extractor, with deterministic enum and exact-quote validation. The two-pass code is implemented and unit-tested; live AI results are still pending because the previous Groq pilot hit the daily token quota.
4. Create a source-balanced human annotation candidate set with development and holdout splits. Freeze holdout labels before prompt changes and report per-field metrics.
5. Publish aggregate-only JSON and a fast read-only dashboard. Keep raw source text and the research database private.
6. Use primary interviews to test the candidate mechanisms and discover what public posts cannot reveal, especially silent satisfied customers and actual 90-day return behaviour.
7. Only after a problem is supported by triangulated evidence, build the AI-native MVP and run target-user task tests.

## Current verified status (9 December 2026)

The earlier 7,266-record snapshot described below has been superseded. The latest published inspectable dataset is 870 rows: 811 Google Play, 43 Apple App Store and 16 manually curated Reddit search-index excerpts. The historical 7,266-row snapshot (6,833 Google Play, 417 Apple App Store and 16 Reddit) was superseded by fresh bounded publication; the intervening 1,037-row snapshot had 210 Apple reviews. The CSV, manifest and aggregate snapshot agree; all 1,037 record IDs are unique and excerpts are capped at 25 words.

AI batch #49 completed successfully after a Groq output-token-budget fix:
- 54 records screened; 32 candidates received detailed labels.
- 32/32 detailed outputs passed schema validation.
- 32/32 evidence quotes passed exact-substring checks.
- 0 failed requests in that batch.
- The model is Groq `qwen/qwen3.8-27b`, with a 250-token screening cap and 900-token detailed extraction cap.
- A second bounded batch is being run to increase the labelled sample toward 40.

Human annotation remains the principal open validation gate. The latest successful run has 32 detailed labels, still below the 40-record target. Regenerate the source-balanced development/holdout artifact from this pool; a further batch is optional if quota permits. No agreement, precision, recall or F1 score is claimed before independent human annotations are imported.

The published URL audit sampled 30 links: Google Play 10/10 and Apple App Store 10/10 reachable; Reddit 10/10 access-restricted from the runner. Reddit remains a 16-record manually curated public search-index sample because OAuth collection requires approved Data API credentials.

The Streamlit dashboard code is present, includes integrity gates, evidence browsing, grounded retrieval and an AI evidence-log link. Deployment to Streamlit Community Cloud and a live evaluator smoke test are not yet verified.

The survey responses and five interview summaries mentioned by the project owner have not yet been added to the repository. They must be inspected and triangulated before finalising the problem definition or selecting the MVP opportunity.

