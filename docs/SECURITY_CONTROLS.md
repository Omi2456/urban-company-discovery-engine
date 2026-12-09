# Security and operational controls

## Data boundaries

- The public publication permits Google Play reviews, Apple App Store reviews and the existing curated Reddit sample. Automated Reddit collection is allowed only through an already-approved OAuth Data API app; never use access-control bypasses. The validator rejects unsupported source types.
- Do not use logged-in Urban Company accounts, private groups, paywalls, CAPTCHA bypasses, browser cookies, or unauthorised APIs.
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
- AI analysis is opt-in through a manual workflow dispatch or an explicitly marked `[run-ai]` workflow commit. The current bounded default is up to 100 records per run; actual detailed labels may be lower because pass-1 screening filters candidates and provider limits can stop a batch.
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

- Google Play pagination can return fewer reviews than the requested maximum. Ranking and language filters affect which reviews are returned.
- Public conversations are self-selected and cannot establish population-level booking or retention rates.
- A successful workflow run means the steps completed; it does not mean AI classification was accurate. Always report actual review counts, language/rating coverage, AI success/failure counts and exact quote validity.
