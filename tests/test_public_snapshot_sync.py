import csv
import json

from scripts.sync_public_insights_with_csv import sync_snapshot


def test_public_aggregate_sync_uses_only_quote_verified_labels(tmp_path):
    csv_path = tmp_path / "review_evidence.csv"
    columns = ["source", "source_type", "published_at", "rating", "language", "ai_status", "ai_labels_json"]
    rows = [
        {"source": "google_play", "source_type": "app_review", "published_at": "2026-12-08", "rating": "5",
         "language": "en", "ai_status": "labelled",
         "ai_labels_json": json.dumps({"category": "cleaning", "brand_context": "urban_company",
                                        "evidence_quote_valid": True, "schema_issues": []})},
        {"source": "google_play", "source_type": "app_review", "published_at": "2026-12-07", "rating": "1",
         "language": "en", "ai_status": "failed",
         "ai_labels_json": json.dumps({"evidence_quote_valid": False,
                                        "schema_issues": ["evidence_quote"], "excluded_from_analysis": True})},
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    insights_path = tmp_path / "public_insights.json"
    insights_path.write_text(json.dumps({"corpus": {}, "ai_pilot": {"screening": {"candidate_records": 2}}}), encoding="utf-8")

    summary = sync_snapshot(csv_path, insights_path)
    payload = json.loads(insights_path.read_text(encoding="utf-8"))

    assert summary == {
        "records": 2,
        "sources": {"google_play": 2},
        "usable_labels": 1,
        "returned_labels": 2,
        "excluded_labels": 1,
        "valid_quotes": "1/2",
    }
    assert payload["corpus"]["records"] == 2
    assert payload["ai_pilot"]["successfully_labelled"] == 1
    assert payload["ai_pilot"]["counts"]["category"] == {"cleaning": 1}
    assert payload["ai_pilot"]["exact_quote_checks"] == {"checked": 2, "valid": 1}


def test_public_aggregate_sync_accepts_supported_mixed_sources(tmp_path):
    csv_path = tmp_path / "review_evidence.csv"
    csv_path.write_text("source,source_type,published_at,rating,language,ai_status,ai_labels_json\nreddit,post,2026-12-08,,,not_labelled,\n", encoding="utf-8")
    insights_path = tmp_path / "public_insights.json"
    insights_path.write_text(json.dumps({}), encoding="utf-8")
    summary = sync_snapshot(csv_path, insights_path)
    payload = json.loads(insights_path.read_text(encoding="utf-8"))
    assert summary["sources"] == {"reddit": 1}
    assert payload["corpus"]["by_source"] == {"reddit": 1}
