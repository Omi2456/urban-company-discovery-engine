"""Validate the public evidence CSV against the aggregate snapshot and write a manifest.

This script does not fabricate or repair counts. It fails the workflow when the
CSV and aggregate corpus disagree, or when the public export violates its schema.
"""
import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

csv_path = Path(sys.argv[1] if len(sys.argv) > 1 else "exports/review_evidence.csv")
insights_path = Path(sys.argv[2] if len(sys.argv) > 2 else "exports/public_insights.json")
manifest_path = Path(sys.argv[3] if len(sys.argv) > 3 else "exports/dataset_manifest.json")

required = {"record_id", "source", "source_type", "source_url", "excerpt",
            "excerpt_word_count", "ai_status", "ai_labels_json"}
with csv_path.open(encoding="utf-8-sig", newline="") as handle:
    reader = csv.DictReader(handle)
    missing = required - set(reader.fieldnames or [])
    if missing:
        raise SystemExit(f"CSV schema missing required columns: {sorted(missing)}")
    rows = list(reader)

ids = [row["record_id"] for row in rows]
if len(ids) != len(set(ids)):
    raise SystemExit("Duplicate record_id values found in public CSV.")

source_counts = Counter(row["source"] for row in rows)
status_counts = Counter(row["ai_status"] for row in rows)
quote_checks = Counter()
bad_urls = []
overlong = []
malformed_labels = []
for row in rows:
    parsed = urlparse(row["source_url"])
    if parsed.scheme != "https" or not parsed.netloc:
        bad_urls.append(row["record_id"])
    try:
        word_count = int(row["excerpt_word_count"] or 0)
    except ValueError:
        word_count = 999
    if word_count > 25:
        overlong.append(row["record_id"])
    if row["ai_labels_json"]:
        try:
            labels = json.loads(row["ai_labels_json"])
            if not isinstance(labels, dict):
                raise ValueError("labels must be an object")
            if "evidence_quote_valid" in labels:
                quote_checks["checked"] += 1
                quote_checks["valid"] += bool(labels["evidence_quote_valid"])
        except (json.JSONDecodeError, ValueError):
            malformed_labels.append(row["record_id"])

if bad_urls or overlong or malformed_labels:
    raise SystemExit(json.dumps({
        "invalid_https_urls": len(bad_urls),
        "excerpts_over_25_words": len(overlong),
        "malformed_ai_labels": len(malformed_labels),
    }))

insights = json.loads(insights_path.read_text(encoding="utf-8"))
aggregate_count = int(insights.get("corpus", {}).get("records", -1))
if aggregate_count != len(rows):
    raise SystemExit(
        f"CSV/aggregate mismatch: CSV has {len(rows)} rows; "
        f"aggregate snapshot says {aggregate_count}."
    )
aggregate_sources = insights.get("corpus", {}).get("by_source", {})
if {k: int(v) for k, v in aggregate_sources.items()} != dict(source_counts):
    raise SystemExit(
        "CSV/aggregate source mismatch: "
        + json.dumps({"csv": dict(source_counts), "aggregate": aggregate_sources})
    )

digest = hashlib.sha256(csv_path.read_bytes()).hexdigest()
manifest = {
    "schema_version": 1,
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "csv_file": "review_evidence.csv",
    "row_count": len(rows),
    "unique_record_ids": len(set(ids)),
    "source_counts": dict(sorted(source_counts.items())),
    "ai_status_counts": dict(sorted(status_counts.items())),
    "exact_quote_checks": {
        "checked": quote_checks["checked"],
        "valid": quote_checks["valid"],
        "invalid": quote_checks["checked"] - quote_checks["valid"],
    },
    "excerpt_word_limit": 25,
    "sha256": digest,
    "aggregate_snapshot_matches_csv": True,
    "limitations": [
        "Rows are public-source records, not unique customers or bookings.",
        "AI labels are not human-validated unless a separate holdout evaluation says so.",
        "A source URL does not prove continued visibility of the individual item.",
    ],
}
manifest_path.parent.mkdir(parents=True, exist_ok=True)
manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(json.dumps(manifest, indent=2))
