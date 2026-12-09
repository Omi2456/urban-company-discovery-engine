# Dataset adequacy assessment

**Snapshot assessed:** 9 December 2026  
**Current published corpus:** 870 public-source records  
**Decision:** suitable for exploratory discovery and interview-question generation; not sufficient for a defensible final root-cause selection or any estimate of 90-day repeat booking.

## 1. What is actually in the published CSV?

| Source | Records | Share |
|---|---:|---:|
| Google Play India | 811 | 93.2% |
| Apple App Store India | 43 | 4.9% |
| Reddit | 16 | 1.8% |
| **Total** | **870** | **100%** |

The 854 app-store records represent 98.2% of the corpus. Reddit's 16 records are manually curated public search-index excerpts, not a complete automated discussion corpus. The published source-type breakdown is 854 app reviews and 16 manual Reddit excerpts.

Date coverage is uneven: Google Play spans 26 Aug 2017–8 Dec 2026; Apple records span 19–25 Nov 2026; Reddit excerpts span 2 Apr 2024–8 Dec 2026. The published language counts are 741 English, 86 Hindi and 43 unknown (all Apple rows currently have unknown language). Among the 854 rated app reviews, 487 are 1-star, 43 are 2-star, 54 are 3-star, 41 are 4-star and 229 are 5-star; the 16 Reddit excerpts have no rating. This is a strongly self-selected, polarized review sample—not a satisfaction distribution for all customers.

The URL audit checked 30 links: 10/10 Google Play and 10/10 Apple links were reachable from the runner; 10/10 Reddit links were access-restricted (HTTP 403). A URL audit is not a content-validity or representativeness check.

## 2. How much of the corpus has detailed AI analysis?

- Detailed AI labels: 32/870 (3.7%).
- Schema issue records: 0/32.
- Exact source quote checks: 32/32 valid.
- Independent human labels: 0.
- Blind holdout matches: 0; no human agreement, precision, recall or F1 can yet be reported.

Within the 32-record AI pilot, brand context was labelled Urban Company for 13 records, unclear for 12, general market for 5 and competitor for 2. Explicit repeat evidence appeared in only 3 records: 2 explicit repeat and 1 explicit non-repeat. The remaining 29 records do not state a later booking outcome. The value none means no explicit repeat statement; it does not mean non-return.

These labels are pilot diagnostics, not prevalence estimates. They must not be promoted as validated findings.

## 3. What the corpus can support

**Reasonably useful now**
- Finding candidate app/service journey friction to investigate.
- Discovering customer language and generating interview probes.
- Seeing whether a theme appears in more than one public-source type, with strong caveats.
- Identifying what the public evidence does not tell us (e.g., household context, discovery channel, explicit repeat behaviour).

**Not supported now**
- Estimating the 90-day repeat-booking rate or the share of non-returners.
- Explaining why silent customers did not return.
- Treating app-store reviewers as verified completed-service customers.
- Comparing city, household or acquisition cohorts with confidence.
- Claiming a root cause, causal effect or opportunity prevalence.
- Selecting a final product opportunity without primary research.

## 4. Why more rows alone will not solve this

Public feedback is self-selected. People who post are not a random sample of completed-booking customers; strong negative experiences can be overrepresented, while satisfied silent users and people who simply never book again are invisible. App-store reviews may concern app reliability, payment or customer support without describing a completed home service.

The current corpus is also highly concentrated in app-store reviews. Adding thousands more Play Store reviews would increase the volume of app feedback but would not automatically add evidence about household need triggers, off-platform alternatives, service planning, repeat decisions or silent non-returners.

The engine must keep the following units separate:
1. **Public source record** — what the current CSV counts.
2. **Person/customer** — not identifiable or deduplicated across sources.
3. **Completed booking** — not verified by a public app review.
4. **90-day repeat outcome** — requires linked booking-cohort data unavailable in public sources.

## 5. Historical 7,266 snapshot investigation

The earlier historical aggregate was reported as 6,833 Google Play + 417 Apple App Store + 16 Reddit = 7,266. An inspected retained Actions artifact contains 6,833 row-level Google Play records, but no Apple or Reddit rows. In that artifact, all 6,833 rows had category, city, first-hand status and relevance unreviewed/unknown, and no successful AI labels. It does not recover the full 7,266 multi-source snapshot.

The historical Play-only artifact may be useful as a collection backup or for a separate exploratory archive after privacy filtering and deduplication. It should not be merged blindly into the current public corpus or represented as validated evidence. Its rating mix was also polarised: 3,288 one-star and 2,537 five-star reviews (85.2% combined), with 6,740 English and 93 Hindi records. This reinforces that the historical volume is not a balanced sample of all customers.

## 6. What would improve decision quality

1. Broaden source diversity using only permitted public sources: public complaint/review forums, relevant public city/household discussions, YouTube comments where access is permitted, public social conversations, and public shareholder/earnings materials. Record sources that are unavailable rather than silently implying coverage.
2. Prioritise actual home-service journey descriptions over generic app feedback. Keep app/booking friction separate from service-delivery and post-service evidence.
3. Expand the detailed AI sample to at least 40 records, balanced across source and language strata where available. Keep schema and exact-quote checks.
4. Independently label the candidate set, preserve development/holdout IDs, and report field-level agreement, per-label metrics, confusion and disagreement examples. A small golden set is a diagnostic, not population accuracy.
5. Triangulate with 5–6 qualifying Urban Company customers, including returners and non-returners across multiple service categories. Record total bookings, without collecting private booking documents.
6. Treat the silent non-returner population as unobserved in public data. Only internal cohort/booking data could quantify the business metric and its denominator.

## Product-manager conclusion

The 870-row corpus is enough to start a discovery conversation, not enough to end one. The strongest next move is not an indiscriminate scrape for a bigger count. It is to diversify evidence, complete a human-checked golden set, and use primary research to test mechanisms that public reviews cannot reveal. The final opportunity must be supported by converging evidence and documented counterexamples—not by the largest complaint cluster.