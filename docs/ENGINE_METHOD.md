# Discovery engine method and question coverage

## Why this engine exists
The business outcome in the project brief is repeat completed booking within 90 days of an anchor completed booking. Public conversations cannot calculate that metric: posts are not linked to customer booking histories, and a review does not reveal whether another booking happened later. This engine therefore uses public evidence to discover candidate mechanisms and unmet needs, not to estimate retention.

## Research questions and evidence fields

| Brief question | Evidence fields | What the engine can and cannot conclude |
|---|---|---|
| How do needs emerge? | `need_or_trigger`, `planned_reactive_or_avoided`, `category`, `journey_stage` | Can code explicitly described triggers and planned/reactive/avoided context. Cannot infer a household's full maintenance calendar from a single post. |
| How do people choose? | `decision_factors`, `journey_stage`, `recommendation_source` | Can extract stated selection factors and explicit influencers. Cannot rank all customers' preferences from self-selected reviews. |
| What do they expect after booking? | `expectation`, `journey_stage`, `outcome`, `friction_theme` | Can compare stated expectations with reported outcomes when both are present. |
| Who do they turn to? | `recommendation_source`, `alternative_or_workaround` | Captures only explicitly stated friends/family, society/neighbour, online reviews, social creators, professional referrals or brand/app search. |
| Why return or not return? | `repeat_evidence`, `outcome`, `friction_theme` | Captures explicit statements about later use only. It does not treat sentiment, rating or complaints as repeat/churn labels. |
| What workarounds happen outside the app? | `alternative_or_workaround`, `friction_theme` | Captures stated local providers, direct contact, DIY or other alternatives when explicitly mentioned. |
| How does this differ by category/city/household/acquisition? | `category`, `city`, `household_context`, `acquisition_channel` | Supports subgroup cuts only where the source explicitly states the dimension. Missingness must be shown; no inference from language or rating. |

## Unit of analysis
One collected public source record. It is not a unique person, household, completed booking, or customer. Duplicate records are deduplicated during ingestion.

## Pipeline
1. Bounded Google Play and Apple App Store collection, plus a small curated Reddit sample and optional authorized Reddit API collection.
2. Normalisation, minimum-text filtering, stable identifiers and content-hash deduplication.
3. Deterministic URL host/reachability audit on a fixed sample.
4. Two-pass AI analysis: first-pass relevance/first-hand/brand-context screening, then detailed extraction for candidate records using a versioned prompt and controlled enums.
5. Deterministic output validation: enum fallbacks, exact quote substring check and 25-word quote cap.
6. Rating/language-aware human annotation candidates with separate development and holdout splits.
7. Per-field agreement, macro precision/recall/F1 and confusion matrices against human labels.
8. Aggregate-only JSON snapshot for the read-only dashboard. Raw review text and the research database are not uploaded as public workflow artifacts or committed to the public repository.

## Quality gates before an insight is promoted
- Evidence is relevant to Urban Company or clearly tagged as general-market/competitor context.
- The claim is supported by one or more exact source spans and source URLs.
- First-hand status is explicit or marked unclear.
- The AI output passes schema and exact-quote validation.
- The pattern is checked across rating/language strata and categories where enough evidence exists.
- Contradictory evidence and counterexamples are reviewed.
- A primary-research interview is used to test the mechanism before making a product recommendation.
- A single public post or a high-frequency complaint is never described as a population-level insight.

## Bias and limitations
Public reviews and discussions skew toward people motivated to post. App-store reviews may focus on the app; Reddit is a small, non-comprehensive sample. Methods, audiences and time windows differ, so source counts are not directly comparable. No public record verifies a service transaction, reveals silent satisfied customers, or supplies the completed-booking denominator. The source audit verifies URL reachability only. AI output is a hypothesis until independently checked by humans.

## How to report
Always show raw records by source, date coverage, language, AI-labelled count, URL-audit sample and result, human-labelled count, holdout n, field-level scores, quote-validation rate, known failure examples and unknown rates. Separate collection volume from relevant first-hand UC evidence. Do not claim a 90-day retention rate from this corpus.
