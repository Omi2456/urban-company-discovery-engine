# Human annotation guide

Annotate only what the source explicitly supports. Use `unknown` or `unclear` rather than guessing.

For each evidence item, label:
- `relevance`: relevant / irrelevant / uncertain
- `first_hand`: yes / no / unclear
- `brand_context`: urban_company / competitor / general_market / unclear
- `category`: use the controlled taxonomy, or unknown
- `city`: only when explicitly stated
- `journey_stage`: use the controlled taxonomy, or unknown
- `friction_theme`: use the controlled taxonomy, or other / unknown
- `repeat_evidence`: explicit_repeat / explicit_non_repeat / none
- `recommendation_source`: explicit source of recommendation (friends/family, society/neighbour, online reviews, social creator, professional referral, brand/app search, other, unknown)
- `household_context`: only explicit household context (individual, family, shared, landlord/tenant, office/commercial, other, unknown)
- `acquisition_channel`: only explicit discovery channel (referral, organic search, paid ad, social media, direct brand, marketplace browse, offline discovery, other, unknown)

Do not infer whether a customer returned within 90 days from a complaint or review. A user may have repeated despite a negative review, or not repeated despite a positive one.

Annotators should work independently before adjudication. Record annotator codes, disagreements and the reason for final decisions. An AI-generated label is not an independent human annotation.


Do not infer referral source, acquisition channel or household context from the source platform, subreddit, language, city, name, or service category. Use unknown unless the author states it. These fields may be sparse in public reviews; sparse evidence is a limitation to disclose, not a reason to guess.
