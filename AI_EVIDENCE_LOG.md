# Urban Company AI Evidence Log

**Last verified:** 9 December 2026  
**Current integrity status:** The published evidence CSV, aggregate snapshot and manifest agree. The latest source-balanced AI run hit a provider output-token limit during detailed extraction. The code has been corrected with a token cap; a fresh run is still required. No human labels or accuracy claims are made.

## 1. Current published corpus

Latest successful collection and publication workflow: [GitHub Actions run 48257215891](https://github.com/Omi2456/urban-company-discovery-engine/actions/runs/48257215891)

| Source | Published records | Notes |
|---|---:|---|
| Google Play India | 812 | 726 English; 86 Hindi |
| Apple App Store India | 209 | Limited RSS review window |
| Reddit | 16 | Manually curated public search-index excerpts |
| **Total** | **1,037** | Fresh bounded snapshot |

The previous 7,266-record figure came from an older aggregate-only snapshot. The new workflow performs a fresh bounded collection and publishes the corresponding row-level CSV. The current inspectable dataset is 1,037 records; it should not be described as 7,266.

The CSV has 1,037 unique pseudonymous record IDs, a 25-word excerpt cap and a SHA-256 manifest. The collection workflow validated CSV row counts and source counts against the aggregate snapshot before publication. The public repository contains excerpts and source links, not the raw full-text corpus or usernames.

Counts are public source records, not unique customers, households, bookings or repeat events. Google Play and Apple reviews are app feedback, not verified completed home-service transactions.

## 2. Collection and URL quality

- Latest collection run: `48257215891`
- URL audit sample: 30 records (10 Google Play, 10 Apple App Store, 10 Reddit)
- Google Play and Apple: 20/20 reachable
- Reddit: 10/10 access-restricted (HTTP 403 to the GitHub runner)
- Reddit corpus: 16 manually curated public search-index excerpts, not a full automated post/comment corpus
- Sampling is bounded and deterministic, not random or representative

A Reddit HTTP 403 indicates automated access restriction, not necessarily a broken source URL. Automated Reddit collection remains disabled unless already-approved OAuth Data API credentials are configured.

## 3. AI classification

### Architecture

- Provider: Groq-compatible OpenAI API
- Model: `qwen/qwen3.8-27b`
- Pass 1: relevance, first-hand status, brand context and candidate screening
- Pass 2: structured extraction of category, journey stage, need/trigger, friction, expectations, outcomes, workarounds, decision factors and explicit repeat evidence
- Deterministic validation: controlled enums, unknown-preserving rules, exact input-substring quote validation, and prompt/model version tracking
- Cache: pseudonymous IDs and structured labels only; no raw review text or source URLs in the AI cache

### Latest run result

Run `48257215891` selected 30 source-balanced records:

| Measure | Result |
|---|---:|
| Selected | 30 |
| Pass 1 attempted | 1 |
| Pass 1 screened successfully | 1 |
| Pass 1 candidates | 1 |
| Pass 2 detailed labels | 0 |
| Failed requests | 1 |
| Not attempted after rate limit | 29 |

The screening call succeeded. The detailed extraction call was rejected by Groq with HTTP 429 because the request expected 1,348 output tokens, exceeding the account's 1,000 output-tokens-per-minute request limit. This is an operational token-budget failure, not a classification disagreement. The failed attempt is preserved in the pseudonymous cache.

### Code correction

The detailed extraction request now sets `max_tokens=900`, and the prompt asks for concise free-text fields. The prompt version is `uc-discovery-v6-token-capped`. An automated test checks that the output-token cap is sent. The code/test change passed CI.

A new source-balanced AI run must still confirm that detailed extraction succeeds under the 900-token cap. Until that run succeeds, current published detailed AI labels remain zero. Do not treat a screening-only label as a completed detailed classification.

## 4. Human-labelled golden set and holdout

- Independently human-labelled records: 0
- Holdout matches: 0
- Agreement, macro precision, macro recall and macro F1: not available
- The latest annotation artifact was generated when the AI-labelled pool was empty. It is a general evidence sample, not a valid AI-vs-human holdout. Do not use it to claim model accuracy.
- After a successful AI run, regenerate the blind annotation artifact from successfully AI-labelled records. Preserve its development/holdout split and annotate without viewing AI predictions.

Human annotation is a manual task. If only one annotator is available, report single-annotator labels; do not claim inter-annotator agreement. A small holdout is a diagnostic, not a population accuracy estimate.

## 5. Evaluation rules

- Keep development and holdout records separate.
- Never tune prompts or taxonomies using holdout labels.
- Report per-field sample sizes and unknown exclusions.
- Use agreement, precision, recall, macro F1 and confusion matrices for categorical fields where sample sizes permit.
- Review free-text and multi-label fields qualitatively; do not force exact-match F1 on them.
- Preserve counterexamples, failed requests, quote failures and disagreements.

## 6. Interpretation limitations

- Public reviews and forum posts are self-selected and are not representative of all customers.
- Public complaints and praise do not establish whether a customer booked again within 90 days.
- A negative review does not prove churn; a positive review does not prove repeat booking.
- The public corpus cannot calculate Urban Company's 90-day repeat-booking metric. That requires internal booking/cohort data.
- City, household, referral and acquisition fields are sparse unless explicitly stated.
- Reddit evidence is a small manually curated search-index excerpt sample, not a full automated corpus.
- URL reachability does not prove authorship, uniqueness or continued visibility of source content.

**Integrity rule:** Update this file only with verified workflow outputs and genuine human annotations. Preserve failures, unavailable sources, low agreement and counterexamples rather than hiding them.
