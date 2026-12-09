# Human annotation guide

## Purpose

Independently check whether the two-pass AI pipeline correctly identifies relevant, first-hand Urban Company/home-services evidence and extracts only what the source explicitly supports. Human labels are the reference for evaluation; AI labels must remain hidden while annotating.

## Get the annotation file

1. Open the latest successful **Collect public evidence** workflow run in GitHub Actions.
2. Download the `uc-golden-annotation-sample` artifact.
3. Open `golden_set_candidates.csv` in Excel or Google Sheets.
4. Keep the columns `annotation_id`, `split`, `source`, `source_type`, `source_url`, `published_at`, `rating`, `title`, and `excerpt` unchanged. Do not remove or edit `annotation_id` or `split`; they connect your human labels to the correct evidence and holdout group.
5. Open `source_url` and read the original public source in context. The CSV excerpt is capped at 25 words and may not contain enough context on its own.

## What to annotate

Fill `annotator_code` and the following label fields. Do not view or infer the AI prediction.

| Field | Allowed values / guidance |
|---|---|
| `relevance` | `relevant`, `irrelevant`, `uncertain` |
| `first_hand` | `yes`, `no`, `unclear` |
| `brand_context` | `urban_company`, `competitor`, `general_market`, `unclear` |
| `category` | Use the controlled service taxonomy in `taxonomy/categories.yml`; otherwise `unknown` |
| `city` | Explicitly named city only; otherwise `unknown` |
| `journey_stage` | `need_recognition`, `information_search`, `provider_comparison`, `booking_decision`, `service_delivery`, `payment`, `issue_resolution`, `post_service`, `repeat_consideration`, `unknown` |
| `friction_theme` | Use the controlled friction taxonomy in the AI schema; otherwise `unknown` |
| `repeat_evidence` | `explicit_repeat`, `explicit_non_repeat`, `none` |
| `planned_reactive_or_avoided` | `planned`, `reactive`, `avoided`, `mixed`, `unknown` |
| `decision_factors` | Explicit choice factors; separate multiple values with semicolons |
| `need_or_trigger` | Short factual description, or `unknown` |
| `expectation` | Explicit expectation, or `unknown` |
| `outcome` | Explicit reported outcome, or `unknown` |
| `alternative_or_workaround` | Explicit alternative/workaround, or `unknown` |
| `recommendation_source` | `friends_family`, `society_neighbour`, `online_reviews`, `social_media_creator`, `professional_referral`, `brand_app_search`, `other`, `unknown` |
| `household_context` | `individual`, `family_household`, `shared_household`, `landlord_tenant`, `office_commercial`, `other`, `unknown` |
| `acquisition_channel` | `referral`, `organic_search`, `paid_ad`, `social_media`, `direct_brand`, `marketplace_browse`, `offline_discovery`, `other`, `unknown` |
| `evidence_quote` | Exact contiguous source quote, maximum 25 words; leave blank if none is safe/supportable |
| `notes` | Optional reason for uncertainty or a disagreement |

Use `unknown`, `unclear`, `none`, or blank as appropriate. Do not infer referral source, acquisition channel, household context, city, customer tenure or repeat behaviour from platform metadata, language, reviewer name, rating or service category. A complaint does not prove churn; a positive review does not prove repeat booking.

## Preserve the evaluation split

- `development` rows may be used to discuss taxonomy or prompt improvements.
- `holdout` rows must remain blind until the prompt and rules are frozen. Do not tune the model using holdout labels.
- The sample is a deterministic Google Play convenience sample, spread across available language/rating strata; it is not statistically representative.
- If only one person annotates, report single-annotator labels. Do not claim inter-annotator agreement.

## Submit completed labels

1. Save the completed CSV as `data/human_labels.csv`.
2. Commit that file to the repository. Keep the original candidate artifact as a private working copy.
3. Open **Actions → Collect public evidence → Run workflow**. Do not enable AI classification for this import-only run; the workflow will restore the published AI cache and import `data/human_labels.csv`.
4. After the workflow succeeds, check `public_data/public_insights.json` and the dashboard's AI evaluation section. Confirm the holdout count and per-field results are populated.
5. Keep the development and holdout scores separate. Report sample size, unknown exclusions, confusion matrices, quote validity and disagreements. A small holdout is a diagnostic, not a production accuracy estimate.

The importer matches records using `annotation_id`; do not rename or edit that column. Human labels are stored separately from AI predictions. If an ID cannot be matched to the newly collected evidence snapshot, that row is skipped and reported by the importer.

## Interpretation limits

- Public reviews and forum posts over-represent people motivated to post; they are not a representative customer sample.
- Public text cannot calculate Urban Company's 90-day repeat-booking rate.
- URL reachability does not prove authorship, uniqueness or continued visibility.
- A second AI model is not a substitute for independent human annotation.
