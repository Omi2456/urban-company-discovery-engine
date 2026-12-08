# Urban Company AI Evidence Log

**Status:** Live collection/evaluation evidence pending verification. This document must be updated only from the private workflow artifact and independently completed human annotations. Blank values are not zeroes; do not replace them with estimates.

## 1. Corpus provenance

| Source | Raw records fetched | Inserted after deduplication | Duplicates | Excluded | Publication date range | Languages |
|---|---:|---:|---:|---:|---|---|
| Google Play (India) | Pending artifact | Pending artifact | Pending artifact | Pending artifact | Pending artifact | English / Hindi |
| Apple App Store RSS (India) | Pending artifact | Pending artifact | Pending artifact | Pending artifact | Pending artifact | Feed metadata |
| Reddit public search | Pending artifact | Pending artifact | Pending artifact | Pending artifact | Pending artifact | Not reliably detected |

The unit is a public source record, not a unique person, customer, household, booking or repeat event. Google Play and Apple reviews are app feedback, not verified completed service transactions. Reddit posts are public discussion records, not necessarily first-hand Urban Company customer experiences.

## 2. Collection and URL quality

- Collection run ID / commit: pending
- Collection timestamp (UTC): pending
- URL audit sample size: pending
- Reachable / redirected / unavailable / invalid-host: pending
- Sampling method: deterministic earliest-by-collection-time sample per source; not a random or representative sample
- Caveat: URL reachability does not establish authorship, uniqueness, or continued visibility of the content

## 3. AI classification

- Provider / model: pending workflow log
- Prompt version: `uc-discovery-v4`
- AI-labelled records: pending
- Coverage by source and language: pending
- Schema issue records: pending
- Exact quote checks: pending
- Invalid or missing exact quotes: pending

The AI is a conservative extraction assistant. It does not determine actual 90-day retention, infer churn from complaints, or infer household/acquisition context from subreddit or language.

## 4. Human-labelled golden set

- Candidate sample generated: pending
- Human-labelled records: pending
- Development records: pending
- Blind holdout records: pending
- Annotators: use anonymised codes only
- Adjudication process: pending

Human annotations must be completed without viewing AI predictions. If only one human annotator is available, report single-annotator labels and do not claim inter-annotator agreement.

## 5. Holdout evaluation

| Field | n (known human labels) | Exact agreement | Macro precision | Macro recall | Macro F1 |
|---|---:|---:|---:|---:|---:|
| Relevance | Pending | Pending | Pending | Pending | Pending |
| First-hand status | Pending | Pending | Pending | Pending | Pending |
| Brand context | Pending | Pending | Pending | Pending | Pending |
| Service category | Pending | Pending | Pending | Pending | Pending |
| Journey stage | Pending | Pending | Pending | Pending | Pending |
| Friction theme | Pending | Pending | Pending | Pending | Pending |
| Repeat evidence | Pending | Pending | Pending | Pending | Pending |
| Need context | Pending | Pending | Pending | Pending | Pending |
| Recommendation source | Pending | Pending | Pending | Pending | Pending |
| Household context | Pending | Pending | Pending | Pending | Pending |
| Acquisition channel | Pending | Pending | Pending | Pending | Pending |

Unknown human labels are excluded field-by-field and must be reported. Small-sample scores are diagnostic, not population accuracy.

## 6. AI errors and human corrections

Add 2–3 real examples after the golden set is annotated. Keep each example auditable and privacy-safe; paraphrase the source, link to the original public record, and show the AI label, human correction and reason. Do not invent examples or copy personal identifiers.

| Source link | Short paraphrase of evidence | AI output | Human correction | Why the AI was wrong |
|---|---|---|---|---|
| Pending | Pending | Pending | Pending | Pending |
| Pending | Pending | Pending | Pending | Pending |
| Pending | Pending | Pending | Pending | Pending |

## 7. Limitations and interpretation

- Public reviews and forum posts are self-selected and over-represent people motivated to post.
- Public feedback cannot reveal the silent satisfied majority or establish the true booking denominator.
- A negative review does not prove non-repeat; a positive review does not prove repeat.
- The current Reddit collector gathers posts, not comments; Apple RSS coverage is limited.
- City, household, referral and acquisition fields are sparse unless explicitly stated.
- Public evidence generates and prioritises hypotheses. Primary interviews and user testing are required before promoting a product problem or solution.

**Integrity rule:** Update this file only with verified run outputs and real human annotations. Preserve failed runs, missing sources, low agreement and counterexamples rather than hiding them.
