# Data dictionary

## Evidence record
- `id`: stable record identifier.
- `source`, `source_type`: platform and content type.
- `source_url`: canonical public URL for audit.
- `published_at`, `collected_at`: source publication and pipeline collection timestamps.
- `title`, `text`: short title and available text. Avoid collecting unnecessary personal data.
- `rating`: platform rating where available.
- `category`, `city`, `language`: explicit metadata or unknown.
- `content_hash`: duplicate detection hash.
- `metadata_json`: limited non-identifying source metadata.

## AI labels
Stored separately with provider, model, prompt version, analysis timestamp and error. Invalid exact quote spans are flagged and cleared.

## Human labels
Stored separately with annotator code, labels, timestamp and notes. Do not mix human labels and AI predictions.
