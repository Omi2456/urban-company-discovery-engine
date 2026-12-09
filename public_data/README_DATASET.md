# Public Google Play evidence dataset

This folder contains the Google Play-only review snapshot used by the Urban Company discovery dashboard.

## Files

- `review_evidence.csv`: one row per published review, with a maximum 25-word PII-filtered excerpt, public source URL, date/rating/language metadata and pseudonymous record ID. Full review text and author handles are not included.
- `public_insights.json`: aggregate-only Google Play coverage, AI labels, validation diagnostics and URL-audit summary.
- `ai_label_cache.json`: hashed evidence IDs plus structured AI labels and attempt metadata; no source text or URLs.
- `dataset_manifest.json`: actual row count, Google Play source count, AI statuses, exact-quote checks and CSV SHA-256. The dashboard verifies these values before showing findings.

## How to read the CSV

- `record_id` is a hash-derived identifier, not a customer identifier.
- `source_url` is a traceability link. Reachability does not prove an individual review remains visible.
- `excerpt` is capped at 25 words and is not the complete review.
- `ai_status=labelled` means the detailed AI output passed exact-quote and schema gates; it does not mean a human validated it.
- `not_labelled` and `failed` are distinct. Failed outputs are excluded from findings.
- Missing category, city, household context, acquisition channel or repeat behaviour means the review did not establish it. Do not infer these fields.

## Provenance and limitations

The source is the public Google Play review feed for the Urban Company India app (`com.urbanclap.urbanclap`). The workflow combines bounded newest and relevant English pulls with a newest Hindi pull, then deduplicates. The input counts are maximum requests, not guaranteed yields. The current snapshot contains 812 records: 726 English and 86 Hindi, dated 26 August 2017–8 December 2026. There are 22 usable detailed AI labels from 23 returned outputs; zero independent human labels and zero holdout scores.

The corpus is not a customer panel, completed-booking dataset or measure of 90-day repeat booking. App reviews can discuss app reliability, support or an individual service incident. They do not establish a completed booking or later return unless explicitly stated. Reviewers are self-selected and may not represent all users. Expanding Google Play coverage helps app-friction analysis but cannot reveal silent non-returners or supply a booking denominator.

Raw review text and the SQLite database remain on the collection runner and are not published. Best-effort PII filtering is not perfect; report any personal information that remains.

## Reproducibility

- Collection code: `uc_discovery/collectors/playstore.py`
- Pipeline workflow: `.github/workflows/collect.yml`
- Taxonomy and annotation rules: `taxonomy/` and `docs/ANNOTATION_GUIDE.md`
- Golden-set protocol: `docs/GOLDEN_SET_PROTOCOL.md`
- AI evidence and known limitations: `AI_EVIDENCE_LOG.md`

**Do not report AI labels as validated insights until independent human annotation and a holdout evaluation are complete and documented.**
