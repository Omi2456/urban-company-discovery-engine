# Urban Company AI Evidence Log

**Project:** Urban Company public-feedback discovery engine  
**Log prepared:** 13 December 2026  
**Evidence snapshot:** repository dataset and validation workflow completed 9 December 2026  
**Scope:** This edition documents the discovery engine only. Evidence from the later MVP phase can be added separately.

## Summary

The discovery engine turns permitted public app reviews and a small curated discussion sample into a searchable, source-linked evidence base for Urban Company home services. Its published snapshot contains **1,966 unique public records**: 1,533 Google Play reviews, 417 Apple App Store reviews and 16 curated Reddit excerpts.

A bounded AI pilot screened **83 records** and selected **46 candidates** for detailed extraction. Of the 46 detailed outputs, **44 passed the project’s quote and schema checks; 42 were marked relevant**. The dashboard uses those records to surface early customer-experience signals and lets a reviewer open the supporting public-source excerpts.

These are record counts and exploratory signals. They do not represent unique customers, completed bookings or the 90-day repeat-booking rate.

## Checks at a glance

| Check | What it demonstrates | How it was checked | Result in the current snapshot |
|---|---|---|---|
| Corpus integrity | Published data agrees with its recorded manifest | Compared row count, unique IDs, source totals, checksum and aggregate snapshot | 1,966 rows; 1,966 unique IDs; manifest and aggregate checks pass |
| Source coverage | The evidence base is multi-source, with actual returned volumes visible | Counted published records by source, date, language and record type | 1,533 Google Play; 417 Apple App Store; 16 Reddit excerpts |
| AI screening | Candidate selection is recorded by source and language | Versioned first-pass screen (uc-screen-v1) on a bounded sample | 83 screened; 46 candidates; 0 screening failures |
| Detailed AI extraction | Structured journey and experience fields were produced for selected records | Versioned extractor (uc-discovery-v6-token-capped) using Groq qwen/qwen3.8-27b | 46 outputs; 44 passed quote/schema checks; 2 excluded |
| Relevance | Relevant records are distinguishable from other returned text | Inspected the validated relevance field | 42 relevant among 44 valid outputs |
| Quote grounding | Accepted model quotes occur in the text supplied to the extractor | Exact substring checks, with a 25-word quote limit | 44 of 46 outputs passed the quote check; failed outputs are excluded |
| Source links | Link reachability was sampled rather than assumed | Automated audit of sampled public URLs | 30/30 Google Play and 30/30 Apple links reachable; 16/16 Reddit links access-restricted |
| Human-review readiness | A separate development/holdout review can be performed without mixing labels into AI outputs | Candidate annotation artifact and controlled-field guide | 40 candidates prepared as 20 development and 20 holdout; 0 human labels imported into the published evaluation |
| Open-ended chat | Reviewers can ask their own research questions and inspect linked excerpts | Production smoke check after the Groq key was configured | Owner confirmed custom questions returned source-linked answers; no formal transcript is stored |

## A1. Sources and volume

The collector uses bounded public endpoints and preserves the actual yielded records. Requested limits are ceilings, not promises of complete platform coverage.

| Source | Collection method in this project | Published records | Coverage in the published snapshot |
|---|---|---:|---|
| Google Play India | Public review feed for Urban Company package com.urbanclap.urbanclap; bounded English and Hindi newest/relevant collection | 1,533 | 22 Feb 2016–8 Dec 2026; 1,440 English and 93 Hindi |
| Apple App Store India | Public customer-review RSS feed for app ID 1032480595, using available pages | 417 | 23 Oct–7 Dec 2026; language recorded as unknown |
| Reddit | Existing curated public search excerpts | 16 | 2 Apr 2024–8 Dec 2026; English; not a complete discussion corpus |
| **Total** | Three source types represented in the published snapshot | **1,966** | Unique source records after deduplication |

The project does not count Trustpilot, YouTube, social media, shareholder letters or earnings calls in this snapshot. Those sources are not included in the published dataset.

### Link traceability

The audit reached all 30 sampled Google Play links and all 30 sampled Apple links. The Apple export currently uses the same app-listing URL where the feed did not provide an individual review permalink, so reachability of an Apple link does not mean the review itself is individually addressable. The 16 Reddit thread links were access-restricted during the automated check; those records remain identified as curated Reddit excerpts.

A successful URL check shows that a URL responded at audit time. It does not independently verify authorship, wording or continued availability of every source item.

## A2. How the engine works

| Step | What happens | Evidence retained |
|---|---|---|
| 1. Collect | Gather bounded public Google Play and Apple RSS reviews, plus the existing curated Reddit sample | Source, URL, available date, rating, language and source type |
| 2. Normalize and deduplicate | Normalize records, apply stable hashed IDs and remove duplicate content | One published row per unique source record |
| 3. Audit links | Check a fixed sample of source URLs for reachability | Per-source sampled results and access failures |
| 4. Screen candidates | Apply the first-pass relevance, first-hand and brand-context screen to a source/language-balanced pilot | Versioned prompt and counts by source/language |
| 5. Extract detail | For candidates, extract controlled journey, friction, need, expectation, outcome, workaround and repeat-evidence fields | Versioned prompt, structured labels and exact quote |
| 6. Validate | Check controlled values, quote substrings and quote length | Invalid outputs are excluded from findings |
| 7. Publish | Export privacy-filtered excerpts and aggregates for the read-only dashboard | Maximum 25-word excerpts, pseudonymous record IDs and source links |
| 8. Explore | Let reviewers filter evidence, open source records and ask free-text questions | Answers are restricted to retrieved public excerpts and linked citations |

The discovery questions map to explicit fields. For example, service need and timing use need_or_trigger and planned_reactive_or_avoided; expectations and post-booking experience use expectation, outcome and journey_stage; recommendations and alternatives use recommendation_source and alternative_or_workaround; return evidence uses repeat_evidence.

## A3. What the pilot found

The 42 relevant records in the dashboard’s current discovery snapshot surface three leading experience signals:

| Discovery snapshot theme | Supporting relevant records |
|---|---:|
| Reliability and punctuality | 6 |
| Support and issue recovery | 6 |
| Price clarity | 5 |

These counts help reviewers locate source material and compare early opportunity signals. They describe labelled public records, not customers or the share of all Urban Company bookings.

Across the 44 quote/schema-valid detailed labels, journey-stage tags most often included service delivery (10), post-service (8) and issue resolution (8). Explicit repeat evidence was present in only three records: one explicit repeat and two explicit non-repeat labels. The remaining 41 were labelled as having no explicit repeat evidence.

Context fields are kept grounded in what each record says. Recommendation source was unknown in all 44 valid labels; household context was unknown in 42, and acquisition channel was unknown in 41. The engine leaves those fields unstated rather than filling them from ratings, language or assumptions.

## A4. AI and evidence quality

The workflow stores two separate model prompt versions: uc-screen-v1 for candidate screening and uc-discovery-v6-token-capped for detailed extraction. In this snapshot, the 44 usable label rows record Groq as provider and qwen/qwen3.8-27b as model.

The deterministic checks establish that the structured output uses allowed values and that accepted short quotes occur in the text supplied to the model. They are useful evidence-integrity gates. They are not a measure of whether the model interpreted every record correctly.

The human-evaluation workflow is prepared with a 40-row candidate sample and separate development/holdout splits. The published aggregate currently contains zero imported human labels and therefore no field-level human agreement or holdout score. The next validation step is to label the source records independently, freeze the holdout labels, and compare each field separately.

## A5. What this evidence can support

The current engine supports:

- tracing a discovery signal back to a short public excerpt and its source link;
- exploring stated needs, expectations, service delivery, friction, issue recovery and explicit alternatives;
- comparing the counts of labelled records across surfaced themes;
- producing interview prompts and testable MVP hypotheses based on public accounts; and
- allowing evaluators to ask custom questions beyond the suggested prompts.

The corpus cannot identify silent non-returners, verify a completed service booking, connect a public review to a later booking, or calculate the 90-day repeat-booking metric. That business outcome belongs in the later MVP/research phase using authorized booking-cohort data and customer interviews.

## A6. Bias, privacy and interpretation

- The unit counted is one public source record, not a person, household, customer or booking.
- Public reviewers and forum contributors are self-selected; their posts do not represent all Urban Company customers.
- The source types have different audiences, date ranges and collection methods; source totals should be read separately.
- App-store reviews can describe the app, customer support or a service incident.
- City, household, referral and acquisition fields remain unknown unless a source states them.
- Public excerpts are capped at 25 words and common personal identifiers are filtered from the published view. Reviewer usernames are not retained in the public dataset.
- No logged-in Urban Company account or app pages are scraped. Reddit API collection is only permitted when an already-approved OAuth app is available.

## Repository references

- [Published dataset and integrity manifest](public_data/README_DATASET.md)
- [Collection protocol](docs/COLLECTION_PROTOCOL.md)
- [Engine method and brief-question mapping](docs/ENGINE_METHOD.md)
- [Dataset coverage and adequacy](docs/DATASET_ADEQUACY.md)
- [Human annotation guide](docs/ANNOTATION_GUIDE.md)
- [Golden-set protocol](docs/GOLDEN_SET_PROTOCOL.md)
- [Audit findings](docs/AUDIT_FINDINGS.md)
