# Dataset adequacy assessment

**Snapshot assessed:** 9 December 2026
**Published corpus:** 1,966 public records
**Decision:** enough to deploy an exploratory, multi-source discovery dashboard and move into MVP hypothesis testing; not enough to validate model quality, select a final root cause, or estimate 90-day repeat booking.

## Current snapshot

| Source | Records | Date range | What it represents |
|---|---:|---|---|
| Google Play India | 1,533 | 22 Feb 2016–8 Dec 2026 | Public app reviews; 1,440 English, 93 Hindi |
| Apple App Store India | 417 | 23 Oct–7 Dec 2026 | Public app reviews; language not reliably available |
| Reddit | 16 | 2 Apr 2024–8 Dec 2026 | Curated public search excerpts; not a full discussion corpus |
| **Total** | **1,966** | — | Unique source records, not unique customers |

The latest collection workflow completed successfully. It increased the published corpus from 952 to 1,966 records. The manifest reports 46 detailed AI outputs: 44 pass quote/schema checks and 2 are excluded (44/1,966, about 2.2%). The latest automated URL audit sampled 30 Play and 30 Apple links, all reachable; it checked 16 Reddit links, all access-restricted. URL reachability does not prove that every individual item remains visible.

The labels are not human-validated. Independent human labels and blind holdout scores remain zero. The 16 Reddit records are too few to establish source triangulation or prevalence. Platform audiences, date windows and collection methods differ, so source counts are not directly comparable. Ratings describe people who chose to post, not customer satisfaction across all bookings.

## What this supports

- A searchable, source-linked evidence browser and exploratory journey/friction hypotheses.
- Interview probes and transparent comparison of what each public source does and does not say.
- A bounded model-labeling pilot with exact-quote and schema gates.
- Moving into MVP discovery while keeping hypotheses open for primary research.

It cannot establish a completed booking, customer identity, silent non-return, or 90-day repeat outcome. It cannot prove that the most frequent issue in this self-selected corpus is the most common customer problem.

## Next evaluation step

More raw rows alone will not validate the classifier. The practical next target is at least 100 quote- and schema-valid detailed labels across available source/language strata, followed by independent annotation of a frozen sample of about 40 (roughly 20 development and 20 holdout if the pool allows). These are project targets, not statistical guarantees. Report actual yielded counts, field-level scores and disagreements; do not claim the target was met until it is.

Reddit collection remains optional: authenticated API search requires an already-approved OAuth app and configured secrets. The existing Reddit sample is intentionally retained and clearly marked as sparse.

To claim a service-retention root cause, use real customer interviews across returners and non-returners and authorized booking-cohort data. Public sources cannot supply a person-level booking denominator or reveal silent non-returners.

## Interpretation rules

- Count a public record, not a person, household, booking or customer.
- Keep platform counts separate; coverage, audiences and collection methods differ.
- A complaint does not establish churn. Praise does not establish retention.
- Unknown or unstated fields stay unknown; do not infer city, household, referral or repeat behavior.
- Use evidence to form hypotheses, then test them with primary research before selecting an MVP problem.
