# Public Urban Company discovery evidence

This folder contains the privacy-filtered, multi-source evidence snapshot used by the discovery dashboard.

## Files

- `review_evidence.csv`: one row per source record, with a maximum 25-word PII-filtered excerpt, public URL, metadata and pseudonymous record ID. Full text and author handles are not published.
- `public_insights.json`: aggregate coverage, AI label counts, validation diagnostics and source URL audit.
- `ai_label_cache.json`: pseudonymous evidence IDs and structured AI labels/attempt metadata; no source text or URLs.
- `dataset_manifest.json`: actual row count, source counts, AI status, quote checks and CSV SHA-256. The dashboard verifies these against the published files.

## Snapshot and limitations

The latest published corpus contains 1,966 unique public records: 1,533 Google Play, 417 Apple App Store and 16 curated Reddit excerpts. The Reddit sample is small and not a complete automated corpus. Collection methods, date windows, languages and audiences differ by source, so source counts are not directly comparable.

The manifest reports 46 AI outputs: 44 passed quote/schema checks and 2 failed. Passing deterministic checks does not mean a person validated a label. There are no independent human labels or blind holdout scores yet.

`record_id` is a hash-derived source-record identifier, not a customer identifier. `source_url` supports traceability but does not prove continued availability of an item. Excerpts are capped at 25 words. Best-effort PII filtering is not perfect; report personal information that remains.

Public posts are self-selected. They are not verified completed bookings, unique customers, or a customer panel, and cannot establish 90-day repeat booking. Missing city, household, acquisition or repeat fields must remain unknown.

## Latest URL audit

The latest GitHub Actions run checked 30 Google Play and 30 Apple links; all 60 were reachable. It checked 16 Reddit links; all were access-restricted. A 403 response is not proof that an item was deleted. A link check does not establish representativeness or the continued visibility of every review.

## Reproducibility

- Collectors: `uc_discovery/collectors/`
- Workflow: `.github/workflows/collect.yml`
- Taxonomy and annotation: `taxonomy/` and `docs/ANNOTATION_GUIDE.md`
- Evaluation protocol: `docs/GOLDEN_SET_PROTOCOL.md`
- Source-mix adequacy: `docs/DATASET_ADEQUACY.md`

The workflow expands Play coverage, collects Apple RSS pages where available, and includes the existing curated Reddit sample. Reddit API collection is optional and requires an already-approved OAuth app. Raw text and the SQLite research database remain on the short-lived runner and are not published.
