# Google Play collection protocol

The current published scope is Google Play reviews for the Urban Company India app. Other collectors may remain in the research CLI, but the publication exporter, reconciler and validator reject non-Play evidence. A source is counted only after a run returns records, deduplication completes and the run is recorded.

## Initial source plan

| Source | Method | Constraints / caveats |
|---|---|---|
| Google Play India | Bounded public review feed via `google-play-scraper` for package `com.urbanclap.urbanclap` | Count is a maximum, not a guaranteed yield; pagination/ranking and language affect coverage; respect source terms and rate limits |

## Run log requirements

For every run, capture: start/end time, package, sort/language/country, date window, attempted/fetched/unique/duplicate/excluded/error counts, pagination/limits and collector version.

## Inclusion and exclusion

Include relevant first-hand accounts of home-service needs, selection, booking, service delivery, payment, issue resolution, post-service behaviour and alternatives/workarounds. Retain questions and second-hand posts in the raw corpus but label them separately; do not treat them as first-hand evidence.

Exclude spam, duplicate content, irrelevant meanings of terms, promotional content and content without sufficient context. Preserve exclusion counts and reasons.

## Privacy and rights

Do not store usernames or contact details. Avoid collecting sensitive personal information. Store only what is needed for analysis, source URL, dates and a short evidence excerpt. Respect platform terms, rate limits and robots rules. No scraping logged-in Urban Company pages or private customer/account data.
