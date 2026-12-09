# Security and operational controls

## Data boundaries

- Collect only publicly accessible Google Play reviews, Apple's public customer-review RSS feed, and Reddit public RSS search results.
- Do not use logged-in Urban Company accounts, private groups, paywalls, CAPTCHA bypasses, browser cookies, or unauthorised APIs.
- Reddit's public RSS feeds were discontinued in November 2026 and unauthenticated JSON endpoints are not used. Automated Reddit collection requires an already-approved OAuth Data API app and refresh token; otherwise it is explicitly skipped. A separate 16-record public search-index excerpt seed is manually curated, source-linked and clearly marked as a convenience sample; it is not a full-post scrape. No cookies, browser sessions, password grants, proxies, or access-control bypasses are used.
- Reviewer usernames and profile data are not retained.
- The public repository and public dashboard must not contain the SQLite research database, full raw review corpus, source URLs, usernames or direct source identifiers.
- A 40-row, best-effort PII-redacted annotation sample may be uploaded as a short-lived GitHub Actions artifact. It contains pseudonymous IDs, no source URLs or author metadata, and redacts common email, phone, URL and long numeric identifiers. This is a small research sample, not a guarantee of perfect anonymisation.
- Only aggregate-only public_insights.json is read by the dashboard. A separate ai_label_cache.json stores hashed evidence IDs and structured AI labels only, with no text or URLs, so labels can persist across fresh runner sessions. The dashboard does not read this cache or call an LLM on page load.
- app.py is a local research browser and must not be deployed publicly.


## Legacy artifact cleanup

A repository audit found seven retained GitHub Actions artifacts named `uc-discovery-export` from earlier workflow versions. They contain `exports/evidence.json` with full raw review text; one artifact contains 6,833 Google Play records. The current workflow no longer uploads this raw export, but the legacy artifacts remain downloadable until their configured expiry (15 December 2026). Do not share or link these raw artifacts. They were not deleted during this pass because one is the only recovered row-level backup of the historical Play-only dataset; deletion versus secure archival should be decided before expiry. The public 25-word excerpt export and the short-lived annotation sample remain the intended sharing surfaces.

## API-key handling and quota protection

- API keys are read from environment variables or GitHub Actions secrets. Never commit keys, print them, or put them in frontend code.
- The default collection workflow does not call the LLM.
- AI analysis is opt-in through a manual workflow dispatch or an explicitly marked `[run-ai]` workflow commit. The current bounded default is up to 40 candidate records per run; actual detailed labels may be lower because pass-1 screening filters candidates and provider limits can stop a batch.
- The OpenAI-compatible client has automatic retries disabled. A 429 is recorded and stops the current batch immediately; it does not trigger a second format-fallback request.
- Failed rows are not automatically retried on future collection runs. Retrying requires an explicit retry_failed request after the quota has recovered.
- The evaluator-facing public dashboard is precomputed and does not consume model quota.

## Evidence and model safeguards

- Source text is treated as untrusted input, not instructions.
- Model output is parsed as JSON and controlled labels are checked against enumerations.
- Evidence quotes must be exact source substrings and no longer than 25 words.
- Unknown or unstated values remain unknown. City, household context, referral source, acquisition channel, and repeat evidence must not be inferred.
- Positive or negative reviews do not prove 90-day repeat or non-repeat.
- Human labels remain separate from AI labels. Holdout evaluation uses only independently supplied human labels.

## Operational limitations

- Apple RSS is an undocumented public feed with a limited recent-review window, intermittent empty pages, and no guarantee of complete coverage.
- Reddit has discontinued public RSS and is transitioning Data API access. New public API access requests closed October 31, 2026; only already-approved app access may be usable. The manual search-index seed is limited and non-representative; disclose that it is not an automated Reddit corpus.
- Google Play pagination can return fewer reviews than the requested maximum.
- Public conversations are self-selected and cannot establish population-level booking or retention rates.
- A successful workflow run means the steps completed; it does not mean all sources returned records or that AI classification was accurate. Always report actual per-source counts and AI success/failure counts.
