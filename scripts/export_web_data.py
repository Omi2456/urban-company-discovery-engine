"""Create compact, public-facing JSON for the read-only Next.js dashboard."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public_data"
DEST = ROOT / "src" / "data"
DEST.mkdir(parents=True, exist_ok=True)

with (PUBLIC / "review_evidence.csv").open(encoding="utf-8-sig", newline="") as handle:
    source_rows = list(csv.DictReader(handle))
insights = json.loads((PUBLIC / "public_insights.json").read_text(encoding="utf-8"))
manifest = json.loads((PUBLIC / "dataset_manifest.json").read_text(encoding="utf-8"))

# A static dashboard is only as trustworthy as the three published inputs.
# Refuse to build a new site snapshot if its CSV, manifest and aggregates drift.
csv_bytes = (PUBLIC / "review_evidence.csv").read_bytes()
record_ids = [row.get("record_id", "") for row in source_rows]
source_counts = Counter(row.get("source", "") for row in source_rows)
labelled_count = sum(row.get("ai_status") == "labelled" for row in source_rows)
if len(record_ids) != int(manifest.get("row_count", -1)):
    raise SystemExit("Dataset manifest row_count does not match review_evidence.csv")
if len(set(record_ids)) != int(manifest.get("unique_record_ids", -1)):
    raise SystemExit("Dataset manifest unique_record_ids does not match review_evidence.csv")
if hashlib.sha256(csv_bytes).hexdigest() != manifest.get("sha256"):
    raise SystemExit("Dataset manifest SHA-256 does not match review_evidence.csv")
if dict(source_counts) != manifest.get("source_counts"):
    raise SystemExit("Dataset manifest source_counts do not match review_evidence.csv")
if len(source_rows) != int(insights.get("corpus", {}).get("records", -1)):
    raise SystemExit("public_insights record count does not match review_evidence.csv")
if dict(source_counts) != insights.get("corpus", {}).get("by_source"):
    raise SystemExit("public_insights source counts do not match review_evidence.csv")
if labelled_count != int(insights.get("ai_pilot", {}).get("successfully_labelled", -1)):
    raise SystemExit("public_insights AI-label count does not match review_evidence.csv")

evidence = []
for row in source_rows:
    try:
        labels = json.loads(row.get("ai_labels_json") or "{}")
    except json.JSONDecodeError:
        labels = {}
    source = row["source"]
    url = row["source_url"]
    if source == "google_play" and "reviewId=" in url:
        link_kind = "item"
        link_label = "Open this Google Play review"
    elif source == "reddit":
        link_kind = "discussion"
        link_label = "Open source discussion"
    elif source == "apple_app_store":
        path = urlparse(url).path.rstrip("/")
        if re.fullmatch(r"/(?:[a-z]{2}/)?app/(?:[^/]+/)?id\d+", path):
            link_kind = "listing"
            link_label = "Open App Store listing · review is not individually linked"
        else:
            link_kind = "item"
            link_label = "Open Apple-provided review link"
    else:
        link_kind = "source"
        link_label = "Open source"
    evidence.append({
        "recordId": row["record_id"],
        "source": source,
        "sourceUrl": url,
        "linkKind": link_kind,
        "linkLabel": link_label,
        "itemLevelLink": link_kind in {"item", "discussion"},
        "date": row["published_at"],
        "rating": row["rating"],
        "language": row["language"],
        "excerpt": row["excerpt"],
        "status": row["ai_status"],
        "labels": labels,
    })

valid_outputs = [r for r in evidence if r["status"] == "labelled" and r["labels"].get("evidence_quote_valid") is True]
relevant = [r for r in valid_outputs if r["labels"].get("relevance") == "relevant"]
stages = Counter(r["labels"].get("journey_stage", "unknown") for r in relevant)
frictions = Counter(r["labels"].get("friction_theme", "unknown") for r in relevant)
triggers = Counter(r["labels"].get("planned_reactive_or_avoided", "unknown") for r in relevant)
repeat = Counter(r["labels"].get("repeat_evidence", "unknown") for r in relevant)
categories = Counter(r["labels"].get("category", "unknown") for r in relevant)
alternatives = [r for r in relevant if r["labels"].get("alternative_or_workaround") not in (None, "", "unknown")]

payload = {
    "generatedAt": insights.get("generated_at"),
    "manifest": manifest,
    "coverage": insights["corpus"]["source_coverage"],
    "pilot": insights["ai_pilot"],
    "humanAnnotation": insights["human_annotation"],
    "limitations": insights.get("limitations", []),
    "findings": {
        "validOutputs": len(valid_outputs),
        "relevantOutputs": len(relevant),
        "stageCounts": dict(stages),
        "frictionCounts": dict(frictions),
        "triggerCounts": dict(triggers),
        "repeatCounts": dict(repeat),
        "categoryCounts": dict(categories),
        "cityKnownCount": sum(r["labels"].get("city") not in (None, "", "unknown") for r in relevant),
        "householdKnownCount": sum(r["labels"].get("household_context") not in (None, "", "unknown") for r in relevant),
        "workaroundCount": len(alternatives),
        "workaroundEvidence": alternatives,
        "relevantEvidence": relevant,
    },
    "evidence": evidence,
}
(DEST / "dashboard.json").write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
print(f"Exported {len(evidence)} public evidence records; {len(valid_outputs)} valid model outputs; {len(relevant)} relevant.")
