# Urban Company AI Evidence Log

**Last verified:** 8 December 2026  
**Integrity status:** Collection verified for Google Play and Apple App Store. Reddit is currently unavailable without an already-approved Reddit Data API app. No human labels or successful AI labels are claimed.

## 1. Corpus provenance

Latest completed collection workflow: [GitHub Actions run 48058790106](https://github.com/Omi2456/urban-company-discovery-engine/actions/runs/48058790106)  
Commit: `7750d8516732f00d5a4a2c45bde5bed422abe672`  
Collection timestamp: 8 December 2026, approximately 12:12 UTC.

| Source | Raw records fetched/attempted | Inserted after deduplication | Excluded | Publication date range | Languages |
|---|---:|---:|---:|---|---|
| Google Play India | 10,213 | 6,833 | 3,380 | 2016-02-22 to 2026-12-07 | 6,740 English; 93 Hindi |
| Apple App Store India RSS | 500 feed entries | 417 | 83 | 2026-10-22 to 2026-12-06 | Feed language not reliably detected |
| Reddit | 1 search request attempted; HTTP 404 | 0 | Not applicable | Not applicable | Not applicable |
| **Total inserted** | **10,713** | **7,250** | **3,463** | — | — |

Counts are public source records, not unique people, customers, households, bookings or repeat events. Google Play and Apple reviews are app feedback, not verified completed home-service transactions. The Apple feed is a limited recent-review window and is not a complete historical archive.

### Reddit access limitation

The prior unauthenticated Reddit RSS collector returned HTTP 404. Reddit discontinued public RSS in November 2026. Unauthenticated JSON access is also restricted. The project now uses an OAuth-only collector that requires an already-approved Reddit Data API app; no unauthenticated scraping, browser cookies, proxy, CAPTCHA bypass or password-based workaround is attempted. No approved Reddit credentials are currently configured, so Reddit has **zero verified records** in the current corpus. New public Data API access requests closed on 31 October 2026; see [Reddit's developer registration guidance](https://developers.reddit.com/app-registration) and [Data API documentation](https://www.reddit.com/dev/api/).

## 2. Collection and URL quality

- Latest workflow run: `48057038720`
- Source URL audit: 20 records checked; 20 reachable (10 Google Play, 10 Apple App Store)
- Reddit URL audit: no records available to sample
- Sampling method: deterministic sample per source, not random or representative
- Caveat: URL reachability does not establish authorship, uniqueness, or continued visibility of the content

## 3. AI classification

### Latest implementation

- Provider: Groq-compatible OpenAI API
- Current workflow default model: `qwen/qwen3.8-27b` (not yet evaluated). The earlier failed pilot used `openai/gpt-oss-20b`.
- Pass 1 prompt: `uc-screen-v1` — relevance, first-hand status, brand context and candidate screening
- Pass 2 prompt: `uc-discovery-v5-two-pass` — detailed journey, need, category, expectation, outcome, friction, workaround and explicit repeat evidence
- Deterministic checks: controlled enums, exact source-substring quote validation (maximum 25 words), unknown-preserving rules
- Architecture: two-pass screening and detailed extraction are implemented and automated unit tests pass

### Live AI results

- Successful 10-record two-pass pilot: workflow run `48058790106` using `qwen/qwen3.8-27b`.
- Pass 1 screened: 10; candidates: 1.
- Pass 2 detailed labels: 1; failed requests: 0.
- Schema issue records: 0; exact evidence quotes: 1 checked, 1 valid.
- The one detailed label was in `google_play|en`; it was exploratory and not human-validated.
- Subsequent 40-record pilot: workflow run `48060758151`; 40 records selected, first screening request returned HTTP 429, 0 records screened, 0 detailed labels, 1 failed request and 39 not attempted. This is an API rate-limit/quota failure, not a classification error.
- Earlier GPT-OSS-20B pilot: 20 failed attempts due to HTTP 429; the observed daily token usage at that time was 199,337 / 200,000.
- The first successful Qwen pilot occurred before the persistent pseudonymous cache was added, so its row-level labels were not retained; only its aggregate result is documented here.

The successful 10-record pilot proves the two-pass path can run, but one detailed label is far too small for conclusions or model-accuracy claims. The later 40-record attempt was blocked by HTTP 429. Human holdout evaluation remains pending.

## 4. Human-labelled golden set

- Candidate sample generated in the latest run: 40 records
- Source split: 20 Apple App Store; 20 Google Play
- Development candidates: 20
- Blind holdout candidates: 20
- Independently human-labelled records: 0
- Human annotators: pending

The candidate sample is a deterministic, source-balanced convenience sample, not a statistically representative sample. Human labels must be completed without viewing AI predictions. If only one annotator is available, report single-annotator labels and do not claim inter-annotator agreement.

## 5. Holdout evaluation

No human labels have been imported. Therefore, agreement, macro precision, macro recall, macro F1 and confusion matrices are **not yet available**. No AI accuracy claim is made.

| Field | Human-labelled n | Agreement | Macro F1 |
|---|---:|---:|---:|
| Relevance | 0 | Not available | Not available |
| First-hand status | 0 | Not available | Not available |
| Brand context | 0 | Not available | Not available |
| Service category | 0 | Not available | Not available |
| Journey stage | 0 | Not available | Not available |
| Friction theme | 0 | Not available | Not available |
| Repeat evidence | 0 | Not available | Not available |

Unknown human labels must be excluded field-by-field and reported. Small-sample scores are diagnostic, not population accuracy.

## 6. AI errors and human corrections

No valid AI predictions exist yet, so no AI-vs-human error examples can honestly be reported. The previous 20 quota failures are operational failures, not classification examples.

Add 2–3 real examples only after a successful AI pilot and independent human annotation. Show the short evidence excerpt, AI output, human correction and reason. Do not invent examples or expose personal identifiers.

## 7. Limitations and interpretation

- Public reviews and forum posts are self-selected and over-represent people motivated to post.
- Public feedback cannot reveal the silent satisfied majority or establish the true booking denominator.
- A negative review does not prove non-repeat; a positive review does not prove repeat.
- The corpus cannot calculate the brief's 90-day repeat-booking metric.
- Reddit is currently absent pending approved API access; source mix is therefore Google Play and Apple only.
- City, household, referral and acquisition fields are sparse unless explicitly stated.
- AI insights remain unvalidated until a successful two-pass pilot and independent human holdout evaluation are complete.
- Primary interviews and user testing remain necessary to validate the customer problem and solution.

**Integrity rule:** Update this file only with verified workflow outputs and real human annotations. Preserve failed runs, unavailable sources, low agreement and counterexamples rather than hiding them.
