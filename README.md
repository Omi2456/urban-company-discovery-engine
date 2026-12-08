# Urban Company Discovery Engine

An evidence-first discovery pipeline for public conversations about Urban Company and the wider Indian home-services market.

## Honest project status

This repository contains collection and analysis code. **No real corpus volume, AI accuracy, customer insight, or user research result is claimed until a collection/evaluation run has completed.** Synthetic examples are not evidence.

## Public AI Evidence Log

See [`AI_EVIDENCE_LOG.md`](AI_EVIDENCE_LOG.md) for collection provenance, AI pilot diagnostics, human golden-set results, holdout evaluation and documented failure examples. It intentionally marks unverified fields as pending rather than inventing numbers.

## Method and evaluator traceability

See [`docs/ENGINE_METHOD.md`](docs/ENGINE_METHOD.md) for a question-by-question mapping from the project brief to engine fields, unit of analysis, pipeline, quality gates and limitations. The AI schema uses a versioned prompt (`uc-discovery-v4`) and deterministic validation; results remain exploratory until independently human-validated.

## Architecture

1. Collect public Google Play reviews with continuation-token pagination; optionally collect public Reddit search results and Apple's public review RSS feed.
2. Normalise and deduplicate records while preserving source URL, date, rating, language and source metadata. Do not retain reviewer usernames.
3. Run relevance and journey analysis with a configurable OpenAI-compatible model (Groq supported).
4. Validate exact evidence quotes and compare predictions against a human-labelled golden set and blind holdout.
5. Export precomputed JSON and aggregates for a fast read-only research dashboard. The public dashboard should not collect data or call an LLM at page load.

## Quick start

Python 3.11+:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[collectors,ai,dev]"
cp .env.example .env
python -m uc_discovery.cli init
```

## Collection

Urban Company India Play Store package used by the workflow: `com.urbanclap.urbanclap`.

```bash
python -m uc_discovery.cli collect-playstore --app-id com.urbanclap.urbanclap --count 10000 --lang en --country in
python -m uc_discovery.cli collect-playstore --app-id com.urbanclap.urbanclap --count 10000 --lang hi --country in
python -m uc_discovery.cli collect-reddit --subreddit india --query "Urban Company" --count 100
python -m uc_discovery.cli stats
```

Play Store count is a per-language maximum, not a guarantee. Pagination may end early. Reddit's unauthenticated public endpoint may return 403/429 or limited results; the collector stops rather than bypassing restrictions. Expand to relevant subreddits only after checking actual availability and relevance. Apple RSS is optional and limited.

### GitHub Actions collection

Open **Actions → Collect public evidence → Run workflow**. The workflow targets up to 10,000 English and 10,000 Hindi Play Store reviews (actual pagination yield may be lower), attempts the public Apple RSS feed and public Reddit search, audits a deterministic sample of source URLs, builds a 40-row human-annotation candidate file, and uploads the private raw-data artifact. When `GROQ_API_KEY` is configured, it runs a bounded 20-record source/language-stratified AI pilot. Never place the key in source code, commit history, or chat. The private research artifact expires after seven days. The workflow also publishes only aggregate counts to `public_data/public_insights.json` for the read-only dashboard; it does not publish raw review text, usernames, or evidence IDs.

## AI configuration

```bash
AI_PROVIDER=groq
AI_BASE_URL=https://api.groq.com/openai/v1
AI_API_KEY=your_key_in_environment_only
AI_MODEL=your_enabled_groq_model
```

The model is a labelling assistant, not ground truth. Preserve unknown/not-stated values. Do not infer 90-day repeat behaviour from a review. Exact quotes must be substrings of source text. Record prompt/model version and report errors and per-field evaluation.

## Golden set and evaluation protocol

After a collection run, the workflow creates `exports/golden_set_candidates.csv` in the private artifact. The same sample can be reproduced locally with:

```bash
python -m uc_discovery.cli sample-golden --count 40 --seed 20261208
```

The candidate file is source-balanced and split into development and holdout rows. It is a convenience sample, not a statistically representative sample. Follow `docs/GOLDEN_SET_PROTOCOL.md`; annotate independently without seeing AI predictions and freeze holdout labels before evaluation.



- Build a human-labelled sample before looking at model predictions (target at least 20 records; 30 is preferable if time permits).
- Keep a separate blind holdout; never tune prompts on it.
- Report sample size and per-field agreement/precision/recall/F1 where meaningful.
- Include disagreements, rejected AI labels, quote failures and examples of uncertainty.
- Do not call an AI-generated label "human validated". A second model is not an independent human annotator.

## Read-only public dashboard

`public_dashboard.py` reads only the aggregate file `public_data/public_insights.json`; it does not read the SQLite research database, show raw review text, or call an LLM on page load. Deploy this file as the Streamlit app entry point after the first aggregate snapshot has been published. Do **not** deploy `app.py` publicly: it is a local research browser that displays source text.

## Responsible collection and interpretation

- Only use publicly accessible sources and permitted endpoints/libraries.
- Respect source terms, rate limits, quotas and robots rules. No login, paywall or CAPTCHA bypass; no logged-in UC account/app scraping.
- Do not collect usernames, phone numbers, email addresses, home addresses or other unnecessary personal data.
- Public reviews over-represent people motivated to post and cannot establish population-level repeat rates. Silence is not evidence of non-repeat.
- Do not infer customer identity, household details, city or repeat booking unless explicitly supported.
- Keep collection volumes by source, date range, language, query and exclusions visible.

## Repository contents

Code, schemas, annotation guidance and synthetic examples only. Bulk copyrighted review text should not be committed to the public repository. Publish aggregate findings and minimal auditable excerpts with source links where appropriate.

## License

Code: MIT. Third-party source content remains subject to original terms and rights.
