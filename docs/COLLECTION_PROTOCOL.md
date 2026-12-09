# Multi-source collection protocol

The published evidence combines Google Play and Apple App Store reviews with a small curated Reddit sample. The workflow targets up to 2,500 Google Play reviews, fetches available Apple RSS pages, and can query Reddit only through an already-approved OAuth Data API app. The existing curated Reddit sample remains a separate, explicitly described input. A source is counted only after records return, deduplication completes and the dataset validator passes.

## Initial source plan

| Source | Method | Constraints / caveats |
|---|---|---|
| Google Play India | Bounded public review feed via `google-play-scraper` for package `com.urbanclap.urbanclap` | Count is a maximum, not a guaranteed yield; pagination/ranking and language affect coverage; respect source terms and rate limits |
| Apple App Store India | Public customer-review RSS feed for Urban Company app ID `1032480595` | At most 10 available pages; feed may be intermittent and language may be unknown |
| Reddit | Existing curated public search excerpts; optional OAuth Data API search | Current curated sample is small; automated search requires an already-approved app and credentials; no unauthenticated fallback or access bypass |

## Run log requirements

For every run, capture: start/end time, package, sort/language/country, date window, attempted/fetched/unique/duplicate/excluded/error counts, pagination/limits and collector version.

## Inclusion and exclusion

Include relevant first-hand accounts of home-service needs, selection, booking, service delivery, payment, issue resolution, post-service behaviour and alternatives/workarounds. Retain questions and second-hand posts in the raw corpus but label them separately; do not treat them as first-hand evidence.

Exclude spam, duplicate content, irrelevant meanings of terms, promotional content and content without sufficient context. Preserve exclusion counts and reasons.

## Privacy and rights

Do not store usernames or contact details. Avoid collecting sensitive personal information. Store only what is needed for analysis, source URL, dates and a short evidence excerpt. Respect platform terms, rate limits and robots rules. No scraping logged-in Urban Company pages or private customer/account data.
