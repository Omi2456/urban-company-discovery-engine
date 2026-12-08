# Urban Company Discovery Engine

An evidence-first research pipeline for analysing public conversations about Urban Company and the wider Indian home-services market.

## Project status

This repository is being built for the NextLeap Product Manager Fellowship graduation project. The system is designed to make its collection coverage, exclusions, AI labels, evaluation results and source evidence inspectable.

**Important:** the repository starts with an empty evidence corpus. No collection volume, model accuracy, customer finding or interview result is claimed until it has actually been collected and evaluated.

## Architecture

1. **Collect** permitted public data from configured sources (Google Play, Apple App Store, Reddit/public forums, YouTube when an API key is configured, and public company disclosures).
2. **Normalise** records into a common schema, remove duplicates and retain source URLs and collection metadata.
3. **Filter** for relevant first-hand home-service experiences without silently discarding excluded records.
4. **Analyse** records with a configurable AI provider. Model output is stored separately from source text and includes model/prompt metadata.
5. **Validate** evidence spans and exact quotes deterministically; compare model labels with a human-labelled golden set.
6. **Export** aggregate findings and evidence records for the public dashboard.

The collection/analysis pipeline runs separately from the dashboard. The dashboard must never need private API keys to display already-exported evidence.

## Quick start

Requirements: Python 3.11+

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python -m uc_discovery.cli init
python -m uc_discovery.cli stats
```

Optional integrations are configured through environment variables. Do not commit secrets.

## Commands

```bash
python -m uc_discovery.cli init
python -m uc_discovery.cli import-csv data/sample_evidence.csv
python -m uc_discovery.cli collect-playstore --help
python -m uc_discovery.cli analyse --help
python -m uc_discovery.cli evaluate --help
python -m uc_discovery.cli export
python -m uc_discovery.cli stats
```

Some collectors require network access and may be limited by source availability, terms, rate limits or API quotas. Each run records attempted, fetched, unique, excluded and failed counts. A missing source/API key is reported as skipped, not as zero customer demand.

## Responsible collection

- Only collect publicly accessible material through permitted endpoints/libraries.
- Respect source terms, robots rules, rate limits and API quotas. No login bypass, paywall bypass, CAPTCHA bypass or scraping of private Urban Company account/app surfaces.
- Do not store reviewer usernames, phone numbers, email addresses, addresses or other unnecessary personal data.
- Keep source URLs, dates, source type and short evidence excerpts so claims can be audited.
- Treat public reviews as a biased sample, not a representative estimate of all customers.
- Never infer a 90-day repeat booking unless the evidence explicitly supports it.

## AI and evaluation

AI labels are hypotheses, not ground truth. The project includes a human annotation template and evaluation scripts. Report sample sizes, per-field performance, failure cases and corrections. Do not present assistant-generated labels as independent human validation.

## Data policy

The repository contains code, schemas, documentation and synthetic examples only. Add collected data locally or through approved workflows; do not commit bulk copyrighted review text or personal data. Publish aggregate statistics and minimal evidence excerpts with links where appropriate.

## License

Code: MIT. Third-party source content remains subject to its original terms and rights.
