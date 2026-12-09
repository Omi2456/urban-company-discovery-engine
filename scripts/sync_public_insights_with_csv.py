"""Reconcile public aggregate evidence with the privacy-filtered published CSV."""

import csv
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

COUNT_FIELDS = (
    "category", "journey_stage", "friction_theme", "brand_context", "first_hand",
    "relevance", "repeat_evidence", "planned_reactive_or_avoided",
    "recommendation_source", "household_context", "acquisition_channel",
)


def sync_snapshot(csv_path: Path, insights_path: Path) -> dict:
    with csv_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    payload = json.loads(insights_path.read_text(encoding="utf-8"))

    by_source: Counter = Counter()
    coverage: dict[str, dict] = {}
    usable: list[tuple[dict, dict]] = []
    returned = quote_checked = quote_valid = excluded = schema_issues = 0
    for row in rows:
        source = row.get("source", "unknown") or "unknown"
        if source != "google_play":
            raise ValueError(f"Google Play-only snapshot received source {source!r}")
        by_source[source] += 1
        item = coverage.setdefault(source, {
            "source": source, "records": 0, "first_published": None, "last_published": None,
            "records_with_rating": 0, "source_types": {}, "languages": {},
        })
        item["records"] += 1
        date = row.get("published_at", "") or ""
        if date and (item["first_published"] is None or date < item["first_published"]):
            item["first_published"] = date
        if date and (item["last_published"] is None or date > item["last_published"]):
            item["last_published"] = date
        item["records_with_rating"] += bool(row.get("rating", ""))
        source_type = row.get("source_type", "unknown") or "unknown"
        language = row.get("language", "unknown") or "unknown"
        item["source_types"][source_type] = item["source_types"].get(source_type, 0) + 1
        item["languages"][language] = item["languages"].get(language, 0) + 1

        raw_labels = row.get("ai_labels_json", "") or ""
        if not raw_labels:
            continue
        try:
            labels = json.loads(raw_labels)
        except json.JSONDecodeError:
            continue
        if not isinstance(labels, dict):
            continue
        if "evidence_quote_valid" in labels:
            returned += 1
            quote_checked += 1
            quote_valid += bool(labels["evidence_quote_valid"])
        excluded += bool(labels.get("excluded_from_analysis"))
        schema_issues += bool(labels.get("schema_issues"))
        if row.get("ai_status") == "labelled":
            usable.append((row, labels))

    counters = {field: Counter() for field in COUNT_FIELDS}
    strata: Counter = Counter()
    for row, labels in usable:
        strata[f"{row.get('source', 'unknown')}|{row.get('language') or 'unknown'}"] += 1
        for field in COUNT_FIELDS:
            value = labels.get(field, "unknown")
            if isinstance(value, list):
                for entry in value:
                    counters[field][str(entry or "unknown").strip() or "unknown"] += 1
            else:
                counters[field][str(value or "unknown").strip() or "unknown"] += 1

    payload["generated_at"] = datetime.now(timezone.utc).isoformat()
    payload.setdefault("corpus", {})["records"] = len(rows)
    payload["corpus"]["by_source"] = dict(sorted(by_source.items()))
    payload["corpus"]["source_coverage"] = [coverage[key] for key in sorted(coverage)]
    pilot = payload.setdefault("ai_pilot", {})
    pilot["successfully_labelled"] = len(usable)
    pilot["analysis_usable_records"] = len(usable)
    pilot["detailed_outputs_returned"] = returned
    pilot["excluded_from_analysis"] = excluded
    pilot["records_with_schema_issues"] = schema_issues
    pilot["labelled_by_source_language"] = dict(sorted(strata.items()))
    pilot["counts"] = {field: dict(counter.most_common()) for field, counter in counters.items()}
    pilot["exact_quote_checks"] = {"checked": quote_checked, "valid": quote_valid}
    screening = pilot.get("screening", {})
    screened_strata = {
        key: value for key, value in screening.get("by_source_language", {}).items()
        if key.startswith("google_play|")
    }
    screening["by_source_language"] = screened_strata
    screening["successfully_screened"] = sum(int(value.get("screened", 0)) for value in screened_strata.values())
    screening["candidate_records"] = sum(int(value.get("candidates", 0)) for value in screened_strata.values())
    screening["failed"] = sum(int(value.get("failed", 0)) for value in screened_strata.values())
    pilot["screening"] = screening
    audit = payload.setdefault("source_url_audit", {})
    audit_by_source = audit.get("by_source", {})
    audit_by_source = {"google_play": audit_by_source["google_play"]} if "google_play" in audit_by_source else {}
    audit["by_source"] = audit_by_source
    audit["sampled_records"] = sum(sum(int(v) for v in stats.values()) for stats in audit_by_source.values())
    audit["counts"] = dict(Counter(
        key for stats in audit_by_source.values() for key, count in stats.items()
        for _ in range(int(count))
    ))
    payload["limitations"] = [
        "The dataset contains public Google Play app reviews only; it does not cover iOS users or conversations outside the app store.",
        "A Google Play review is not a verified completed home-service booking or a unique customer.",
        "Public reviews are self-selected and overrepresent people motivated to leave feedback.",
        "Review text cannot establish whether a customer booked again within 90 days; that requires linked booking-cohort data.",
        "AI labels are exploratory until independently checked against a human-labelled holdout set.",
        "URL reachability does not prove authorship or continued visibility of an individual review.",
    ]
    insights_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "records": len(rows), "sources": dict(sorted(by_source.items())),
        "usable_labels": len(usable), "returned_labels": returned,
        "excluded_labels": excluded, "valid_quotes": f"{quote_valid}/{quote_checked}",
    }


if __name__ == "__main__":
    csv_file = Path(sys.argv[1] if len(sys.argv) > 1 else "exports/review_evidence.csv")
    insights_file = Path(sys.argv[2] if len(sys.argv) > 2 else "exports/public_insights.json")
    print(json.dumps(sync_snapshot(csv_file, insights_file), indent=2))
