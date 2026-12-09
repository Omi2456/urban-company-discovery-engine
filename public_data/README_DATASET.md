# Public Urban Company discovery evidence

This folder contains the privacy-filtered, multi-source evidence snapshot used by the discovery dashboard.

## Files

- `review_evidence.csv`: one row per source record, with a maximum 25-word PII-filtered excerpt, public URL, metadata and pseudonymous record ID. Full text and author handles are not published.
- `public_insights.json`: aggregate coverage, AI label counts, validation diagnostics and source URL audit.
- `ai_label_cache.json`: pseudonymous evidence IDs and structured AI labels/attempt metadata; no source text or URLs.
- `dataset_manifest.json`: actual row count, source counts, AI status, quote checks and CSV SHA-256. The dashboard verifies these against the published files.

## Snapshot and limitations

The checked snapshot contains 952 unique public records: 812 Google Play, 124 Apple App Store and 16 curated Reddit excerpts. The Reddit sample is small and not a complete automated corpus. Collection methods, date windows, languages and audiences differ by source, so source counts are not directly comparable.

The manifest contains 46 AI outputs: 44 passed exact-quote validation and 2 failed. Passing the quote/schema checks does not mean the labels were checked by a person. There are no independent human labels or blind holdout scores yet.

`record_id` is a hash-derived source-record identifier, not a customer identifier. `source_url` supports traceability but does not prove continued availability of a particular item. Excerpts are capped at 25 words. Best-effort PII filtering is not perfect; report personal information that remains.

Public posts are self-selected. They are not verified completed bookings, unique customers, or a customer panel, and cannot establish 90-day repeat booking. Missing city, household, acquisition or repeat fields must remain unknown.

## Reproducibility

- Collectors: `uc_discovery/collectors/`
- Workflow: `.github/workflows/collect.yml`
- Taxonomy and annotation: `taxonomy/` and `docs/ANNOTATION_GUIDE.md`
- Evaluation protocol: `docs/GOLDEN_SET_PROTOCOL.md`
- Source-mix adequacy: `docs/DATASET_ADEQUACY.md`

The workflow expands Play coverage, collects Apple RSS pages where available, and includes the existing curated Reddit sample. Reddit API collection is optional and requires an already-approved OAuth app. Raw text and the SQLite research database remain on the short-lived runner and are not published.
