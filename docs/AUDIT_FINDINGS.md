# Repository audit and repairs

**Scope:** local Urban Company repository at `Omi2456/urban-company-discovery-engine`; public benchmark `Rohit9252/sip-discovery-engine`; current published snapshot generated 9 December 2026. The attached NextLeap statement and six screenshots were named in the referenced chat but their contents were not included, and no copies are present under the project's synced `sources/` folder. This audit therefore uses the repository's committed brief-derived method and dashboard artifacts; visual matching to the missing references remains unverified.

## Current data and what it proves

- The published CSV and manifest contain 1,966 source records: 1,533 Google Play, 417 Apple App Store and 16 curated Reddit excerpts. Those are records, not customers, bookings or a representative sample.
- Google Play dates span 2016–2026; 1,454 of the 1,533 records are dated 2026. Apple dates span 23 October–7 December 2026. Reddit dates span 2 April 2024–8 December 2026. These ranges describe the stored sample, not complete platform coverage.
- The snapshot has 46 detailed model outputs; 44 pass the stored schema and exact-substring quote checks, and 42 of those are marked relevant. The 44 labels are only 2.2% of the corpus and none has independent human validation. Human-label and blind holdout counts are both zero.
- Exact-substring validation proves that a model quote occurs in the text that was imported. It does not independently prove that the imported text came from the stated source or that the source item is still visible.
- The 1,533 Google Play links include review IDs. All 417 current Apple rows use the same app-listing URL, which cannot identify an individual review. The 16 Reddit links point to individual threads, but the logged URL audit reports all 16 as access-restricted. No Reddit item in this sample is independently readable through that audit.
- The exact wording of existing reviews cannot be certified from the public export alone: the full source text is not published, and the Apple rows have no item-level links. No review wording or URL has been reconstructed in this repair. The collector now preserves an HTTPS item URL supplied directly by Apple's feed when available; it falls back to the app listing when Apple's feed supplies no usable URL.

## Defects found in the current Next.js path

1. It was a static page with seven prewritten answers and no free-text question input, retrieval route or model-backed discovery workflow. The separate Streamlit dashboard has a research-chat path, but it was not part of the Next.js experience.
2. The fixed answers and opportunity cards included literal denominators such as `42` and validation counts such as `46`; those could drift from the checked-in data.
3. `scripts/export_web_data.py` previously built `src/data/dashboard.json` without checking the source CSV checksum or reconciling it with the manifest and aggregate snapshot. A stale or mismatched static dashboard could therefore be built.
4. The public CSV contains short excerpts only. The previous page did not make this boundary clear for question answering because it had no retrieval interaction.
5. The available evidence is much smaller and less evaluated than the SIP reference. Its multi-pass labels and its evaluation results do not transfer to Urban Company; its investment/retention content is not a model or metric for Urban Company's 90-day repeat completed-booking problem.

## Repairs in this branch

- Added open-ended retrieval over the public excerpt snapshot. With `GROQ_API_KEY`, the server can summarize retrieved excerpts; it accepts only claims with retrieved record IDs and exact quote substrings, and falls back to retrieval on provider errors or invalid output. Without a key, search and the evidence links still work.
- Added a deterministic refusal for questions asking for repeat-booking or retention measurement. Public posts are not linked to anchor bookings; the business metric requires authorized booking-cohort data.
- Replaced brittle denominator text with snapshot-derived counts.
- Made the data exporter fail closed when CSV hash, row count, unique IDs, source counts or AI-label counts do not reconcile with the manifest and aggregate JSON.
- Updated Apple collection to preserve a valid HTTPS review URL exactly as supplied in the RSS entry. It does not manufacture a permalink from a numeric ID. Existing Apple rows remain listing-only until a permitted recollection yields source-supplied item links.
- Kept the source, date, excerpt and limitation visible in the new question results. The model receives only the published excerpt (at most 25 words), not hidden full-text records.

## Benchmark review

The benchmark's public tree and architecture were inspected, including its staged source collectors, screening and detailed label passes, exact quote checks, evidence retrieval, open-ended chat, fixed counted answers, and separate development/golden/holdout workflows. Its larger corpus, labels and human-evaluation artifacts are project-specific. This implementation borrows the evidence-first workflow pattern only; it does not copy SIP material or reuse SIP retention logic.

## Remaining validation

- Reattach the problem statement and screenshots to check every required question and visual reference.
- Recollect Apple reviews through the permitted public feed if available, and retain only the actual source-provided item URLs. Manually open a sample of Google Play and Apple links before describing wording as source-verified.
- Resolve the current Reddit access restrictions or keep Reddit labeled as inaccessible source links; do not supplement it with guessed URLs or padded records.
- Independently annotate a frozen development/holdout sample and report field-level scores and disagreements. Do not claim model accuracy before that work.
- Interview verified Urban Company returners and non-returners, then use authorized cohort events to evaluate 90-day repeat booking. Public feedback cannot reveal silent non-returners or calculate that rate.
- Configure `GROQ_API_KEY` and `GROQ_MODEL` in the deployment provider only if model summaries are wanted. Confirm provider limits and manually exercise the deployed page; no production deployment or production-readiness claim is made here.
