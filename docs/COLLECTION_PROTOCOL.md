# Collection protocol and source register

This project intentionally separates the ability to collect from the evidence that has actually been collected. A source is not counted as collected until a collector run has returned records, deduplication has completed and the run is recorded.

## Initial source plan

| Source | Method | Constraints / caveats |
|---|---|---|
| Google Play | Bounded public review collector using google-play-scraper | Confirm package ID; source terms and rate limits apply; collector currently requests a bounded newest-review page |
| Apple App Store | Public customer-review RSS feed | Feed has limited pagination/coverage; app ID must be verified |
| Reddit | Public, permitted search/API or manually curated public links | No login bypass, scraping private communities or evading rate limits |
| YouTube | Official YouTube Data API | API key and quota required; only collect public comments returned by the API |
| Consumer forums | Public pages/endpoints where access is permitted | Review site terms, robots and copyright; avoid bulk copying |
| Company disclosures | Public annual reports, investor presentations and earnings-call materials | Use for company-level context, not as individual customer evidence |

## Run log requirements

For every source/run, capture: start/end time, query or app ID, date window, attempted/fetched/unique/duplicate/excluded/error counts, pagination/limits, collector version, and reason for any source being skipped.

## Inclusion and exclusion

Include relevant first-hand accounts of home-service needs, selection, booking, service delivery, payment, issue resolution, post-service behaviour and alternatives/workarounds. Retain questions and second-hand posts in the raw corpus but label them separately; do not treat them as first-hand evidence.

Exclude spam, duplicate content, irrelevant meanings of terms, promotional content and content without sufficient context. Preserve exclusion counts and reasons.

## Privacy and rights

Do not store usernames or contact details. Avoid collecting sensitive personal information. Store only what is needed for analysis, source URL, dates and a short evidence excerpt. Respect platform terms, rate limits and robots rules. No scraping logged-in Urban Company pages or private customer/account data.
