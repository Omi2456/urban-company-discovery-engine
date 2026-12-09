# Dataset adequacy assessment

**Snapshot assessed:** 9 December 2026
**Published corpus:** 952 public records
**Decision:** enough to deploy an exploratory, multi-source discovery dashboard; not enough to validate model quality, select a final root cause, or estimate 90-day repeat booking.

## Current snapshot

| Source | Records | What it represents |
|---|---:|---|
| Google Play India | 812 | Public app reviews; largest source, English and Hindi |
| Apple App Store India | 124 | Public app reviews; current available RSS pages |
| Reddit | 16 | Curated public search-index excerpts; not a full discussion corpus |
| **Total** | **952** | Unique source records, not unique customers |

The current manifest reports 46 AI label outputs, of which 44 pass the exact-quote check and 2 fail. These are exploratory model labels, not human-validated findings. There are zero independent human labels and zero blind holdout scores. AI coverage is low (44/952, about 4.6%), and the evidence is uneven across platforms, dates, languages and source methods.

The earlier 812 Play-only sample was a convenience sample, not a representative sample. Restoring Apple reviews adds a second app-store population; the 16 Reddit excerpts add a small source-type contrast. The tiny Reddit sample should not be used to claim triangulation or prevalence. Ratings describe reviewers who chose to post, not customer satisfaction across all bookings.

## What this can support

- A searchable, source-linked evidence browser and exploratory journey/friction hypotheses.
- Interview probes and a transparent comparison of what each public source does and does not say.
- A bounded model-labeling pilot, with exact-quote and schema gates.

It cannot establish a completed booking, customer identity, silent non-return, or 90-day repeat outcome. It cannot prove that the most frequent issue in this self-selected corpus is the most common customer problem.

## Next data/evaluation step

The GitHub Actions workflow now requests up to 2,500 Google Play reviews (newest and relevant English plus newest Hindi), collects available Apple RSS pages, and retains the existing curated Reddit sample. Unique yield depends on store pagination and deduplication. Reddit API collection runs only if an already-approved OAuth app and its secrets are configured; no access bypass is used.

More raw reviews improve coverage but do not validate the classifier. The practical next target is at least 100 quote- and schema-valid detailed labels across the available source/language strata, then independent annotation of a frozen sample of about 40 (roughly 20 development and 20 holdout if the pool allows). These are project targets, not statistical guarantees. Report actual yielded counts, field-level scores and disagreements; never describe AI outputs as validated before that work.

To claim a service-retention root cause, use real customer interviews across returners and non-returners and authorized booking-cohort data. Public reviews cannot supply the person-level booking denominator or reveal silent non-returners.

## Interpretation rules

- Count a public record, not a person, household, booking or customer.
- Keep platform counts separate; collection methods and audiences differ.
- A complaint does not establish churn. Praise does not establish retention.
- Unknown or unstated fields stay unknown; do not infer city, household, referral or repeat behavior.
- Use evidence to form hypotheses, then test them with primary research before selecting an MVP problem.
