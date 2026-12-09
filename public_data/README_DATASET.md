# Public evidence dataset

This folder contains the inspectable, source-linked evidence snapshot used by the Urban Company discovery pipeline.

## Files
- `review_evidence.csv`: one row per collected public evidence item. The repository version contains a maximum 25-word excerpt, a source URL, publication date, rating where available, language, and pseudonymous record ID. It does not contain author handles or the full raw review text.
- `public_insights.json`: aggregate-only source coverage, label counts, validation diagnostics and URL-audit summary.
- `ai_label_cache.json`: pseudonymous structured AI label cache and attempt/failure metadata. Raw model payloads and full source text are not published here.
- `dataset_manifest.json`: actual CSV row count, per-source counts, AI status counts, exact-quote validation counts and SHA-256 checksum. The dashboard verifies the CSV against this manifest.

## How to read the CSV
- `record_id` is a one-way hash-derived identifier; it is not a customer identifier.
- `source_url` points to the public source/listing used by the collector. A reachable listing does not prove that every individual item remains visible.
- `excerpt` is a short, PII-filtered extract capped at 25 words per item. It is not the complete original review.
- `ai_status=labelled` means an AI label exists for that record; it does not mean a human validated it.
- `not_labelled` and `failed` are deliberately distinct. Failed AI requests are not silently counted as screened or labelled.
- Missing category, city, household context, acquisition channel or repeat behaviour means the source did not establish it. Do not infer these attributes.

## Provenance and limitations
The primary automated source is public Google Play app reviews for Urban Company (India, package `com.urbanclap.urbanclap`). The bounded collection target is 500 newest English reviews, 300 relevant English reviews and 200 newest Hindi reviews; duplicates across sort orders are removed during ingestion. Actual rows may be lower and are recorded in the manifest. The collector uses the public review feed through `google-play-scraper`. Apple App Store RSS and Reddit OAuth collectors are implemented, but availability depends on source pagination/access and configured credentials. Curated Reddit search excerpts are separately identified as manual public-search excerpts; they are not full posts and are not a representative sample.

The collection is an observational public-discussion corpus, not a customer panel, booking dataset or measure of Urban Company's 90-day repeat-booking rate. Reviews over-represent people motivated to post. App-store review text cannot establish the reviewer's household, city, booking history, whether they rebooked within 90 days, or whether a service was completed unless the author explicitly says so.

The collector's full raw text and SQLite database remain only in the ephemeral GitHub Actions runner workspace and are not uploaded as artifacts or committed. The public repository contains short excerpts and metadata to make the evidence inspectable while limiting unnecessary republication of full user-generated text. Best-effort PII filtering is not perfect; please report any personal information that remains.

## Reproducibility
Collection code: `uc_discovery/collectors/`
Pipeline workflow: `.github/workflows/collect.yml`
Taxonomy and annotation rules: `taxonomy/` and `docs/ANNOTATION_GUIDE.md`
Golden-set protocol: `docs/GOLDEN_SET_PROTOCOL.md`
AI evidence and known limitations: `AI_EVIDENCE_LOG.md`

**Do not report AI labels as validated insights until independent human annotation and a holdout evaluation have been completed and documented.**
