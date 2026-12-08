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

1. Finish the bounded 50-record AI pilot and inspect raw outputs.
2. Verify source URLs on a sample; report reachable, redirected, unavailable and malformed separately.
3. Add App Store and permitted public Reddit collection; record actual fetched/inserted/excluded counts.
4. Freeze a small human-labelled golden set and untouched holdout.
5. Tune extraction prompts and deterministic rules against disagreements.
6. Export precomputed aggregates and a reviewer-facing evidence browser.
7. Only after research identifies a validated problem, build the MVP and run target-user tests.

## Current known limitations (8 Dec 2026)

- The verified corpus before the current run contained 2,066 Google Play reviews.
- These records are not yet individually link-audited.
- The latest Groq pilot is running; no AI-label count or quality score is claimed here.
- Apple and Reddit collectors exist in code, but their current workflow coverage and live yield must be verified.
- No human golden set, primary interviews, or MVP user tests are claimed complete.
