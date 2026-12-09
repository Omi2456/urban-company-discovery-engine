# Urban Company AI Evidence Log

**Last verified:** 9 December 2026  
**Scope:** Part A — AI discovery engine and research evidence. The AI MVP is a separate next phase.  
**Current status:** The current Google Play-only publication is 812 reviews. Of 23 detailed model outputs on Google Play, 22 pass exact-quote and schema gates; 1 is excluded. Independent human annotation and holdout evaluation have not been completed; no model accuracy or human-agreement claim is made.

This log follows the evidence-led structure of the supplied Rohit reference: every check states what was tested, how it was tested, what happened, and what remains uncertain. It records Urban Company project outputs only; none of Rohit's metrics are transferred to this project.

## Executive summary

The engine collects a bounded public evidence corpus, applies two-pass AI screening and extraction, validates structured outputs and exact source quotes, and publishes a privacy-filtered evidence browser and precomputed dashboard snapshot.

The current published snapshot contains **812 Google Play India reviews**: 726 English and 86 Hindi. All records have unique pseudonymous IDs and excerpts capped at 25 words. The validator enforces the single-source scope and checks the CSV against the manifest and reconciled aggregate snapshot.

The current Play-only AI pool contains 22 usable detailed labels out of 23 returned outputs (2.7% of the corpus). The labels are exploratory and the source sample is self-selected. This establishes bounded pipeline operation, **not** label accuracy. The sample has no independent human annotations or holdout scores.

## Checks at a glance

| Check | What it tests | How it is checked | Latest result |
|---|---|---|---|
| Corpus integrity | Published rows match the manifest and aggregates | Play-only source check, row count, unique IDs, SHA-256 and excerpt cap | 812 Google Play reviews; aggregate snapshot matches |
| Source coverage | Platform and language scope are explicit | Count rows by source and language | Google Play only; 726 English and 86 Hindi |
| URL audit | Sampled Play links are reachable from the collection runner | Deterministic sample in the current audit | 10/10 Play links reachable in the prior sample; re-audit after the next run |
| AI pass 1 | Records can be screened for relevance, first-hand status and brand context | Language-balanced bounded batch | Current snapshot retains 55 screened; 23 candidates |
| AI pass 2 | Candidate records can be converted to structured evidence fields | Versioned prompt, controlled schema and deterministic validation | 23 Google Play outputs; 22 pass quote/schema gates; 1 excluded |
| Exact evidence quotes | AI quote field reproduces source wording | Exact substring check, then recheck after PII filtering | 22/23 valid in current published CSV |
| Human answer key | AI fields agree with independently labelled source records | Blind human annotations on development split | Not run yet; 0 human labels |
| Fair holdout | Prompt changes generalise to records not used for tuning | Freeze prompt, annotate holdout independently, score once | Not run yet; 0 holdout matches |
| Disagreement review | Errors and ambiguous cases are visible, not hidden | Field-level confusion matrices and pseudonymous disagreement rows | Code implemented; awaits human labels |
| Research chat | Answers remain grounded in retrieved evidence | Retrieval from published rows; AI citations restricted to retrieved IDs; fallback to excerpts | Implemented; no booking or retention inference allowed |

## 1. Sources, corpus and collection window

Latest published snapshot: [manifest](public_data/dataset_manifest.json), [inspectable evidence CSV](public_data/review_evidence.csv), [aggregate snapshot](public_data/public_insights.json). The published scope is Google Play only.

| Source | Published records | Date coverage in snapshot | Notes |
|---|---:|---|---|
| Google Play India | 812 | 26 Aug 2017 – 8 Dec 2026 | 726 English; 86 Hindi |
| **Total** | **812** | — | Current Google Play-only evidence snapshot |

The dataset has 812 unique record IDs. Each published excerpt is capped at 25 words. The public CSV contains source URLs and excerpts, not usernames or the private full-text research database.

The previous 959-row mixed-source snapshot and earlier 7,266/6,833 Play-only counts are historical and are not the current inspectable dataset. Do not quote them as current counts.

The repository also retains historical Actions artifacts with a 6,833-row Google Play export. Those rows were not merged: they are a separate historical collection, have no successful AI labels in that artifact, and would need privacy, deduplication and provenance review before reuse.

**Unit of analysis:** one public Google Play review. It is not a unique customer, household, booking, completed service or repeat-booking event. Reviews may describe the app rather than an actual home-service visit.

## 2. Collection and source quality

The current workflow collects bounded Google Play India reviews only. Publication filters, snapshot reconciliation and validation reject records from other sources.

### URL audit

A historical deterministic audit checked 10 links per source before the project moved to a Google Play-only scope.

| Historical source | Reachable | Access-restricted |
|---|---:|---:|
| Google Play | 10 | 0 |
| Apple App Store | 10 | 0 |
| Reddit | 0 | 10 |
| **Total** | **20** | **10** |

The Reddit HTTP 403 responses indicate access restriction from the GitHub runner; they are not automatically classified as broken URLs. These are historical results only. URL reachability does not prove that an individual review remains visible, that an author is genuine, or that the text is representative. Re-run the Play-only URL audit after the next collection.

## 3. How the AI discovery pipeline works

| Stage | Operation | Output / control |
|---|---|---|
| 1. Collect | Bounded public-source collection | Source URL, publication date, source type, language and rating where available |
| 2. Normalise | Text normalisation, stable IDs and deduplication | One record per deduplicated source item within the source |
| 3. Privacy | PII redaction for public excerpts and pseudonymous AI cache IDs | No usernames or raw full text in public dashboard exports |
| 4. Pass 1 | Screen relevance, first-hand status, brand context and candidate status | Cheap first-pass classification; uncertain cases are not forced into a positive label |
| 5. Pass 2 | Extract service category, journey stage, trigger, friction, expectations, outcome, workaround and explicit repeat evidence | Structured JSON with controlled values and concise free-text fields |
| 6. Deterministic validation | Validate enum values, quote substring and excerpt length | Invalid or unsupported fields are rejected/normalised; unknown is retained rather than guessed |
| 7. Human evaluation | Compare AI labels with blind independent annotations | Development and holdout splits; per-field and per-label metrics |
| 8. Publish | Aggregate-only JSON and excerpt-only CSV | Fast read-only dashboard; no live collection or classification on page load |

### Model configuration

- Provider: Groq, through an OpenAI-compatible API.
- Model: `qwen/qwen3.8-27b`.
- Screening prompt: `uc-screen-v1`.
- Detailed extraction prompt: `uc-discovery-v6-token-capped`.
- Temperature: 0.
- Screening output cap: 250 tokens.
- Detailed extraction output cap: 900 tokens.
- Detailed free-text fields are constrained to short phrases; evidence quotes are limited to 25 words.
- AI cache uses pseudonymous annotation IDs and structured labels; it does not publish original source text or source URLs.

The model extracts and classifies language. Deterministic code owns counts, integrity checks, controlled-value validation and exact-quote verification.

## 4. Historical AI batch #49

Run: [GitHub Actions #49](https://github.com/Omi2456/urban-company-discovery-engine/actions/runs/48260544039)  
Prompt: `uc-discovery-v6-token-capped`

| Measure | Result |
|---|---:|
| Records selected | 54 |
| Pass 1 successfully screened | 54 |
| Pass 1 candidates | 32 |
| Detailed labels produced | 32 |
| Failed requests in this run | 0 |
| Records with schema issues | 0 |
| Exact evidence quotes checked | 32 |
| Exact evidence quotes valid | 32 |

Detailed labels by source/language:

| Source / language | Detailed labels |
|---|---:|
| Apple App Store / language unknown | 6 |
| Google Play / English | 8 |
| Google Play / Hindi | 5 |
| Reddit / English | 13 |
| **Total** | **32** |

### Descriptive output counts (pilot only)

These are counts among the 32 AI-labelled records, not customer prevalence estimates or validated research findings.

| Field | Pilot distribution |
|---|---|
| Relevance | 30 relevant; 2 irrelevant |
| First-hand status | 26 yes; 3 unclear; 3 no |
| Brand context | 13 Urban Company; 2 competitor; 5 general market; 12 unclear |
| Journey stage | 7 post-service; 7 service delivery; 5 issue resolution; 4 need recognition; 3 booking decision; 2 information search; 1 provider comparison; 1 payment; 2 unknown |
| Friction | 5 professional quality; 4 customer support/recovery; 4 reliability/punctuality; 3 price transparency; 2 convenience/effort; 2 scope/expectation mismatch; remaining labels are sparse or unknown |
| Explicit repeat evidence | 2 explicit repeat; 1 explicit non-repeat; 29 with no explicit repeat statement |

The small sample and 12 unclear brand-context labels mean these distributions should not be promoted as Urban Company customer insights. A record tagged `none` for repeat evidence means the source did not explicitly state a later booking outcome; it does not mean the person did not return.

## 5. Token-limit failure and correction

An earlier run (#47) attempted detailed extraction with an output budget that exceeded the configured Groq request limit. The provider returned HTTP 429 before a detailed label was produced. This was an operational request-budget failure, not a classification error and not evidence of a missing API key.

The code was changed to cap screening at 250 output tokens and detailed extraction at 900, shorten free-text instructions, preserve the failed attempt in the run audit, and stop retrying a request after a 429 response. The next run (#48) completed 22 detailed extractions with zero failed requests. The token-cap regression test also passes in CI.

The later recorded run increased the output pool to 46; 44 records pass the public quote and schema gates. This remains a small convenience sample and must not be treated as representative.

## 6. Human answer key, development split and fair holdout

The annotation workflow is implemented and the latest artifact is generated from AI-labelled records only. AI predictions are deliberately omitted from the annotator's CSV so the human labels can be independent.

The current published pool contains 22 usable detailed labels. The annotation sample is split deterministically into development and holdout records. Generate a sample of up to 40 usable records, then have the project owner annotate it without viewing AI predictions. With 22 labels, the actual candidate set is smaller than 40.

**Current status:** 0 independent human labels; 0 holdout matches; no agreement, precision, recall or F1 results yet. Human annotation is not automated and must be completed by the project owner.

After annotations are imported, the evaluation report will show:
- matched record count and human-unknown exclusions for each field;
- agreement, macro precision, macro recall and macro F1;
- per-label support, precision, recall and F1;
- confusion matrices;
- pseudonymous human–AI disagreement examples;
- results broken down by source;
- exact-substring validation of human-provided evidence quotes;
- qualitative annotation counts for free-text and multi-label fields.

A single annotator does not establish inter-annotator agreement. A small holdout is a diagnostic, not a production accuracy estimate. Do not tune prompts on holdout labels.

## 7. Research questions and evidence discipline

The engine is designed to investigate:
1. What needs or triggers bring people into the home-services journey?
2. What shapes provider choice and discovery?
3. What friction appears before, during and after service?
4. What expectations and outcomes are explicitly reported?
5. Which alternatives or workarounds are mentioned?
6. What do people explicitly say about repeat behaviour?

Each finding must show the numerator, its actual denominator, the number of AI-labelled records supporting it, source examples and source links. Multi-label fields must state that percentages can exceed 100%. Unknown values must remain visible rather than being silently removed from the denominator.

A complaint does not prove churn. A positive review does not prove retention. Public records cannot calculate the brief's 90-day repeat completed-booking metric; that requires internal booking/cohort data.

## 8. Dashboard and deployment readiness

The Streamlit dashboard is precomputed and read-only by default. It includes:
- Overview and source coverage;
- research questions with counts and evidence examples;
- source-linked evidence browser;
- retrieval-grounded research chat with a no-key fallback;
- method and limitations;
- AI run history, model-attempt audit and human-evaluation reporting.

The dashboard checks the published CSV against the manifest and aggregate snapshot before enabling evidence browsing or research chat. It verifies row count, SHA-256, source counts, unique IDs and excerpt length. If integrity checks fail, evidence features are withheld.

**Deployment status:** the app entry point and slim requirements are present. Run the Google Play-only browser smoke test, then deploy from the updated default branch. The app remains useful without a Groq key; the key only enables model-generated research-chat wording over retrieved evidence.

## 9. Known limitations and unresolved risks

- Google Play reviews are self-selected and are not representative of all customers.
- App reviews are not verified service transactions; they may describe app experience only.
- The single-platform scope does not cover iOS users or conversations outside Google Play.
- The URL audit establishes reachability only, not source authenticity or continued visibility.
- AI labels have not yet been checked against independent human labels.
- City, household, recommendation and acquisition fields are sparse unless explicitly stated.
- Public text cannot establish unique customers, completed bookings, churn, causal drivers or 90-day repeat behaviour.
- The 22-record usable AI-labelled sample is too small and unvalidated for population-level claims.

## Evidence integrity rule

This log records completed, reproducible evidence checks only. Human validation, deployment, primary-research triangulation and insight promotion are reported only after the underlying work has actually happened. Pending execution work is tracked separately in [`docs/PROJECT_TRACKER.md`](docs/PROJECT_TRACKER.md). Preserve low scores, errors, missing sources, counterexamples and limitations. Never copy Rohit's data volumes, findings or evaluation scores into the Urban Company project.
