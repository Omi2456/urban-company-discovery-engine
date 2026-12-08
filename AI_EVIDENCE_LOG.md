# Urban Company AI Evidence Log

**Last verified:** 8 December 2026  
**Integrity status:** Google Play, Apple App Store and a small manual Reddit search-index excerpt sample are included. One small two-pass AI pilot succeeded; a later larger pilot was blocked by HTTP 429. No human labels or accuracy claims are made.

## 1. Corpus provenance

Latest completed collection workflow: [GitHub Actions run 48061336950](https://github.com/Omi2456/urban-company-discovery-engine/actions/runs/48061336950)  
Commit: `615012d1da54d6cceb99a0987ab9539868240d43`

| Source | Raw records fetched/attempted | Inserted after deduplication | Excluded | Publication date range | Languages |
|---|---:|---:|---:|---|---|
| Google Play India | 10,213 | 6,833 | 3,380 | 2016-02-22 to 2026-12-07 | 6,740 English; 93 Hindi |
| Apple App Store India RSS | 500 feed entries | 417 | 83 | 2026-10-22 to 2026-12-06 | Feed language not reliably detected |
| Reddit public search-index seed | 16 manually curated excerpts | 16 | 0 | 2024-04-02 to 2026-12-08 | English |
| **Total inserted** | **10,729** | **7,266** | **3,463** | — | — |

Counts are public source records, not unique people, customers, households, bookings or repeat events. Google Play and Apple reviews are app feedback, not verified completed home-service transactions. The Apple feed is a limited recent-review window and is not a complete historical archive.

### Reddit collection method and limitation

Reddit's public RSS returned HTTP 404 and public Reddit pages returned HTTP 403 to the GitHub runner. Reddit discontinued public RSS in November 2026; the automated collector therefore uses OAuth only when an already-approved Data API app is available. No approved credentials are configured.

To include a transparent third-source signal without bypassing access controls, 16 short, source-linked excerpts were manually curated from public search-indexed Reddit threads. Each excerpt is at most 25 words, is marked `manual_public_search_excerpt`, and is not a full post or a representative sample. The 10 Reddit URLs in the deterministic URL audit returned HTTP 403 from the GitHub runner; this indicates automated access restriction, not necessarily a broken URL. New public Data API access requests closed on 31 October 2026; see [Reddit's developer registration guidance](https://developers.reddit.com/app-registration) and [Data API documentation](https://www.reddit.com/dev/api/).

## 2. Collection and URL quality

- Latest workflow run: `48061336950`
- URL audit sample: 30 records (10 Google Play, 10 Apple App Store, 10 Reddit)
- Google Play and Apple: 20/20 reachable
- Reddit: 10/10 returned HTTP 403 to the GitHub runner (access restricted, not classified as broken links)
- Sampling method: deterministic sample per source, not random or representative
- Caveat: URL reachability does not establish authorship, uniqueness, or continued visibility of the content

## 3. AI classification

### Latest implementation

- Provider: Groq-compatible OpenAI API
- Workflow default model: `qwen/qwen3.8-27b`
- Pass 1 prompt: `uc-screen-v1` — relevance, first-hand status, brand context and candidate screening
- Pass 2 prompt: `uc-discovery-v5-two-pass` — detailed journey, need, category, expectation, outcome, friction, workaround and explicit repeat evidence
- Deterministic checks: controlled enums, exact input-substring quote validation (maximum 25 words), unknown-preserving rules
- Architecture: two-pass screening and detailed extraction are implemented and automated unit tests pass
- Persistence: successful pass-1 and pass-2 labels are stored in a pseudonymous cache keyed by hashed annotation IDs; no raw text or URLs are stored in the cache

### Live AI results

- Successful 10-record two-pass pilot: workflow run `48058790106`, using `qwen/qwen3.8-27b`.
- Pass 1 screened: 10; candidates: 1.
- Pass 2 detailed labels: 1; failed requests: 0.
- Schema issue records: 0; exact evidence quotes: 1 checked, 1 valid.
- The one detailed label was in `google_play|en`; it was exploratory and not human-validated.
- Subsequent 40-record pilot: workflow run `48060758151`; 40 records selected, first screening request returned HTTP 429, 0 records screened, 0 detailed labels, 1 failed request and 39 not attempted. This is an API rate-limit/quota failure, not a classification error.
- Earlier GPT-OSS-20B pilot: 20 failed attempts due to HTTP 429; reported daily token usage at that time was 199,337 / 200,000.
- The first successful Qwen pilot occurred before the persistent pseudonymous cache was added, so its row-level labels were not retained; only its aggregate result is documented here.

The successful 10-record pilot proves the two-pass path can run, but one detailed label is far too small for conclusions or model-accuracy claims. The later 40-record attempt was blocked by HTTP 429. Human holdout evaluation remains pending.

## 4. Human-labelled golden set

- Candidate sample generated in the latest run: 40 records
- Source split: 14 Apple App Store; 13 Google Play; 13 Reddit manual excerpts
- Development candidates: 20
- Blind holdout candidates: 20
- Independently human-labelled records: 0
- Human annotators: pending
- Artifact: `uc-golden-annotation-sample` from run `48061336950`; best-effort PII redaction, pseudonymous IDs, no source URLs or author metadata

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

No valid AI-vs-human error examples exist yet because human labels have not been imported. The previous HTTP 429 failures are operational failures, not classification examples.

Add 2–3 real examples only after successful AI classification and independent human annotation. Show the short evidence excerpt, AI output, human correction and reason. Do not invent examples or expose personal identifiers.

## 7. Limitations and interpretation

- Public reviews and forum posts are self-selected and over-represent people motivated to post.
- Public feedback cannot reveal the silent satisfied majority or establish the true booking denominator.
- A negative review does not prove non-repeat; a positive review does not prove repeat.
- The corpus cannot calculate the brief's 90-day repeat-booking metric.
- Reddit evidence is a small manual search-index excerpt sample, not a full automated post/comment corpus; automated runner URL checks are blocked by HTTP 403.
- City, household, referral and acquisition fields are sparse unless explicitly stated.
- AI insights remain unvalidated until a successful larger two-pass pilot and independent human holdout evaluation are complete.
- Primary interviews and user testing remain necessary to validate the customer problem and solution.

**Integrity rule:** Update this file only with verified workflow outputs and real human annotations. Preserve failed runs, unavailable sources, low agreement and counterexamples rather than hiding them.
