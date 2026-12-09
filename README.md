# Urban Company Discovery Engine

An evidence-first discovery pipeline for public conversations about Urban Company and the wider Indian home-services market.

## Honest project status

This repository contains a running bounded collection and analysis pipeline. The latest verified corpus volume and AI pilot results are documented in `AI_EVIDENCE_LOG.md`. **No AI accuracy or human-agreement claim is made until independent annotations and a blind holdout evaluation are complete.** Synthetic examples are not evidence.

## Public AI Evidence Log

See [`AI_EVIDENCE_LOG.md`](AI_EVIDENCE_LOG.md) for collection provenance, AI pilot diagnostics, human golden-set results, holdout evaluation and documented failure examples. It intentionally marks unverified fields as pending rather than inventing numbers.

## Evaluator walkthrough

Use [docs/EVALUATOR_TEST_PLAN.md](docs/EVALUATOR_TEST_PLAN.md) for a PM/mentor test script covering read-only fallback, integrity, evidence traceability, opportunity comparison, AI guardrails and unsupported retention questions.

## Dataset adequacy

See [docs/DATASET_ADEQUACY.md](docs/DATASET_ADEQUACY.md) for the evidence-based assessment of source mix, AI coverage, missingness, public-feedback bias and whether the current corpus can support the 90-day repeat-booking question. See [docs/PROJECT_TRACKER.md](docs/PROJECT_TRACKER.md) for execution status; pending work is deliberately kept out of the AI Evidence Log.

## Method and evaluator traceability

See [`docs/ENGINE_METHOD.md`](docs/ENGINE_METHOD.md) for a question-by-question mapping from the project brief to engine fields, unit of analysis, pipeline, quality gates and limitations. The AI pipeline uses a first-pass relevance screen (`uc-screen-v1`) followed by a detailed extractor (`uc-discovery-v6-token-capped`) for candidate records. Deterministic validation checks controlled labels and exact evidence quotes; results remain exploratory until independently human-validated.

## Architecture

1. Collect public Google Play reviews with continuation-token pagination, Apple's public customer-review RSS feed, and Reddit evidence through an already-approved OAuth Data API app when available. A small, source-linked manual Reddit search-index excerpt seed is also imported; it contains short excerpts, not full posts.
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
python -m uc_discovery.cli collect-playstore --app-id com.urbanclap.urbanclap --count 500 --lang en --country in --sort newest
python -m uc_discovery.cli collect-playstore --app-id com.urbanclap.urbanclap --count 300 --lang en --country in --sort relevant
python -m uc_discovery.cli collect-playstore --app-id com.urbanclap.urbanclap --count 200 --lang hi --country in --sort newest
python -m uc_discovery.cli collect-reddit --subreddit india --query "Urban Company" --count 100
python -m uc_discovery.cli stats
```

Play Store count is a per-language maximum, not a guarantee. Pagination may end early. Reddit discontinued public RSS in November 2026 and unauthenticated JSON access is restricted. The collector therefore requires an already-approved OAuth Data API app; it skips Reddit rather than attempting unauthenticated access. New Data API access requests closed on October 31, 2026, so this may not be obtainable for a new project. Apple's public RSS feed is limited to a small recent-review window and can return empty cached pages; the collector tries alternate feed representations and records actual yield.

### GitHub Actions collection

Open **Actions → Collect public evidence → Run workflow**. The workflow targets up to 500 newest English, 300 relevant English and 200 newest Hindi Play Store reviews (actual pagination yield may be lower; duplicate reviews across sort orders are deduplicated), collects from the public Apple RSS feed and uses Reddit OAuth only when approved credentials are configured, audits a deterministic sample of source URLs, and creates up to 40 human-annotation candidate rows from the successfully AI-labelled pool on the runner. The current workflow does not upload the raw corpus or research database. A repository audit found legacy `uc-discovery-export` Actions artifacts from earlier workflow versions that contain full raw review text and expire on 15 December 2026; do not share those artifacts. See `docs/SECURITY_CONTROLS.md` for the cleanup decision. The workflow publishes `public_data/review_evidence.csv` to the repository: one source-linked row per collected item, with a best-effort PII-filtered excerpt capped at 25 words, rating/date/language metadata and a pseudonymous record ID. Full raw review text and the SQLite research database remain only on the ephemeral GitHub Actions runner and are not uploaded as artifacts or committed. Dataset field definitions, provenance and limitations are documented in `public_data/README_DATASET.md`. The workflow also creates an annotation candidate artifact of up to 40 successfully AI-labelled records for independent human labelling; the actual row count depends on how many detailed labels exist, and the candidates are not ground truth. The AI pilot is opt-in (`run_ai=true`) and source-balanced across available source/language strata; the default collection run does not consume LLM quota. The current workflow default is up to 40 candidate records, adjustable through `ai_limit`; the number of detailed labels may be lower after pass-1 screening and provider limits. Each successful detailed label retains the raw model JSON, validated labels and exact quote check; an append-only attempt log preserves model failures and retries by pseudonymous evidence ID. Never place API keys or OAuth credentials in source code, commit history, logs, or chat. Reddit secrets, if you already have approved access, are `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, and `REDDIT_REFRESH_TOKEN` in GitHub Actions secrets. The workflow publishes aggregate dashboard data plus a separate pseudonymous AI-label cache (`public_data/ai_label_cache.json`) containing hashed IDs and labels only—no review text, source URLs or usernames. This allows later collection runs to restore prior labels and continue incrementally.


## Public dashboard deployment

Deploy the read-only dashboard on **Streamlit Community Cloud** from this repository, using branch `main` and entrypoint `public_dashboard.py`. The dashboard reads only the precomputed files in `public_data/`; it does not open the private SQLite research database or run classification on page load. The root `requirements.txt` is intentionally slim for faster deployment. Add `GROQ_API_KEY` under the app's Streamlit secrets to enable the grounded research chat; without the key, the evidence browser and keyword retrieval fallback still work. Never commit the key. The chat retrieves a small set of matching, already-published evidence excerpts and requires citations to the retrieved pseudonymous record IDs; it must not infer customer counts or 90-day repeat behaviour.

Before sharing the deployed URL, verify that `public_data/review_evidence.csv` and `public_data/public_insights.json` are present on the default branch, test the app in a private browser window, and confirm that every displayed source link opens. Streamlit Community Cloud may sleep an inactive app, so open the URL once shortly before evaluator testing.

## AI configuration

```bash
AI_PROVIDER=groq
AI_BASE_URL=https://api.groq.com/openai/v1
AI_API_KEY=your_key_in_environment_only
AI_MODEL=your_enabled_groq_model
```

The model is a labelling assistant, not ground truth. Preserve unknown/not-stated values. Do not infer 90-day repeat behaviour from a review. Exact quotes must be substrings of source text. Record prompt/model version and report errors and per-field evaluation.

## Golden set and evaluation protocol

After a collection run, the workflow creates `exports/golden_set_candidates.csv` on the ephemeral runner. The same sample can be reproduced locally when the local research database is available with:

```bash
python -m uc_discovery.cli sample-golden --count 40 --seed 20261208
```

The candidate file is source-balanced and split into development and holdout rows. The workflow uploads a short-lived PII-redacted annotation sample artifact only; the full database and raw corpus remain ephemeral and unpublished. It is a convenience sample, not a statistically representative sample. Follow `docs/GOLDEN_SET_PROTOCOL.md`; annotate independently without seeing AI predictions and freeze holdout labels before evaluation.



- Independently annotate the available AI-labelled sample (target 40 records: approximately 20 development and 20 holdout, if available).
- Keep a separate blind holdout; never tune prompts on it.
- Report sample size and per-field agreement/precision/recall/F1 where meaningful.
- Include disagreements, rejected AI labels, quote failures and examples of uncertainty.
- Do not call an AI-generated label "human validated". A second model is not an independent human annotator.

## Read-only public dashboard and deployment

The public dashboard entry point is `public_dashboard.py`. It reads only these published files:

- `public_data/review_evidence.csv`: excerpt-only, source-linked records (maximum 25 words per record).
- `public_data/public_insights.json`: aggregate source coverage, AI status, human evaluation and URL-audit results.
- `public_data/dataset_manifest.json`: actual CSV row count, source counts, SHA-256 checksum and export-integrity checks.
- `public_data/ai_label_cache.json`: pseudonymous structured labels and attempt/failure metadata; no raw review text or usernames.

The dashboard checks the CSV row count against the manifest and aggregate snapshot before presenting evidence-based findings. Research-question sections show numerators, known denominators, full labelled-record denominators, unknown counts and supporting source links. The evidence browser exposes exact validated model quotes where safe to publish. Research chat retrieves only precomputed CSV evidence; any model answer must cite retrieved record IDs, otherwise the app falls back to showing the evidence records.

Deploy on Streamlit Community Cloud using:
- Repository: `Omi2456/urban-company-discovery-engine`
- Branch: `main`
- Main file path: `public_dashboard.py`

Add `GROQ_API_KEY` under Streamlit secrets only if model-generated research-chat answers are desired. The evidence browser and deterministic retrieval fallback work without a key. Never commit API credentials. Do not deploy `app.py` publicly; it is the local research browser and can display full source text.

Before sharing the deployed URL, confirm that the CSV, aggregate JSON and manifest exist on the default branch, that the integrity check passes, and that source links open. Streamlit Community Cloud may sleep an inactive app; open it shortly before evaluator testing.

## Security controls\n\nSee [`docs/SECURITY_CONTROLS.md`](docs/SECURITY_CONTROLS.md) for API-key handling, Reddit access restrictions, privacy boundaries, quota protection and evidence safeguards.\n\n## Responsible collection and interpretation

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
