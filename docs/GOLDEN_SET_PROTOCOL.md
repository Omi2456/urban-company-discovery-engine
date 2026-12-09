# Golden-set protocol

## Purpose
The golden set checks whether the AI can extract explicit evidence from public home-service conversations. It is not a survey of Urban Company customers and cannot estimate the 90-day repeat-booking rate.

## Candidate generation
After a collection run, execute:

```bash
python -m uc_discovery.cli sample-golden --count 40 --seed 20261208
```

The command writes `exports/golden_set_candidates.csv`. When successful Google Play AI labels exist, it samples from those records so blind human labels can be matched to model predictions for holdout evaluation; AI predictions are not included in the annotation file. If no AI labels exist, it falls back to a general Google Play sample and prints a warning that it cannot support AI holdout evaluation yet. It round-robins across available language/rating strata using a deterministic hash order, records those strata in the annotation file and assigns alternating rows to development and holdout. The sample is reproducible for a fixed database and seed; it is not statistically representative.

## Annotation procedure
1. Hide or ignore any AI outputs while annotating.
2. Open the supplied `source_url` and read the full source in its original context. The annotation artifact itself contains only a PII-redacted excerpt of at most 25 words, not the full review/post text.
3. Complete every field only when the source supports it. Use `unknown`, `unclear`, or `none` when evidence is absent.
4. Preserve an exact evidence quote for key claims; keep it to 25 words or fewer.
5. Record an annotator code, not a person's name.
6. If two annotators are available, annotate independently before adjudicating disagreements. If only one annotator is available, disclose that limitation; do not call it inter-annotator agreement.
7. Freeze the holdout labels before inspecting model predictions. Do not tune prompts on holdout rows.

## Split use
- Development rows: use to refine the taxonomy and prompt. Record every prompt change.
- Holdout rows: use once for final diagnostic evaluation after the prompt is frozen.
- Report field-level n, exact agreement, macro precision/recall/F1, and confusion matrices for categorical fields. Do not collapse fields into a single accuracy score.
- Count free-text and multi-label fields (need/trigger, expectations, outcomes, alternatives/workarounds and decision factors) for qualitative review; do not score them with exact-match F1.
- Report unknown-label exclusions and exact-quote validity separately.
- With 20 holdout rows, results are directional diagnostics, not a robust estimate of production accuracy.

## Important interpretation limits
- Public app reviews and public forum posts over-represent people motivated to post; positive/negative ratings are not representative of all bookings.
- A complaint is not evidence of churn. A positive review is not evidence of repeat booking.
- Public text generally cannot establish whether a later booking happened within 90 days.
- Do not infer city, household composition, income, customer tenure, or acquisition channel unless explicitly stated.
- A reachable URL validates a link check, not authorship, uniqueness, or continued visibility of the underlying content.
- Do not publish full raw review text or personal identifiers. The public evidence log should contain aggregate counts, limited paraphrased examples, and source links where appropriate.


## Import and evaluate annotations

After annotating the CSV offline, keep the original candidate file private. Import the completed labels into the same local database used for the collection:

```bash
python -m uc_discovery.cli import-human-labels exports/golden_set_candidates.csv
python -m uc_discovery.cli evaluate --split holdout
# Development diagnostic, if needed:
python -m uc_discovery.cli evaluate --split development
```

The import stores human labels separately from AI labels. Do not add model predictions to the human-label columns. For the final report, evaluate the frozen holdout split separately; do not use development rows as the headline score. The import preserves the split in the human-label record. Use `--split holdout` for the final diagnostic; use `--split development` only while iterating. Do not use the all-rows score as the headline result.


The `recommendation_source`, `household_context`, and `acquisition_channel` fields directly support the brief's questions about who customers turn to and differences by household/acquisition source. Expect substantial unknowns in app reviews; do not fill gaps using language, ratings or demographics. Validate these dimensions in primary interviews.
