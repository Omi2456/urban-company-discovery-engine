import json
import csv
import hashlib

from uc_discovery import cli
from uc_discovery.db import connect as real_connect


def test_public_export_contains_aggregates_only(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    conn = real_connect(db_path)
    conn.execute(
        """INSERT INTO evidence
        (id,source,source_type,source_url,collected_at,text,content_hash)
        VALUES (?,?,?,?,?,?,?)""",
        ("private-id", "google_play", "review", "https://play.google.com/store/apps/details?id=x",
         "2026-12-08T00:00:00Z", "A private review body that must never be published", "hash"),
    )
    conn.execute(
        "INSERT INTO ai_labels VALUES (?,?,?,?,?,?,?)",
        ("private-id", "groq", "test-model", "uc-discovery-v2",
         json.dumps({"category":"cleaning","friction_theme":"price_transparency",
                     "evidence_quote":"A private review body","evidence_quote_valid":True}),
         "2026-12-08T00:00:00Z", ""),
    )
    conn.execute(
        """INSERT INTO evidence
        (id,source,source_type,source_url,collected_at,text,content_hash)
        VALUES (?,?,?,?,?,?,?)""",
        ("other-source", "apple_app_store", "app_review", "https://apps.apple.com/app/id1",
         "2026-12-08T00:00:00Z", "Must stay out of Google Play publication.", "other-hash"),
    )
    conn.execute(
        """INSERT INTO evidence
        (id,source,source_type,source_url,collected_at,text,content_hash)
        VALUES (?,?,?,?,?,?,?)""",
        ("invalid-id", "google_play", "review", "https://play.google.com/store/apps/details?id=x",
         "2026-12-08T00:00:00Z", "A review with a mismatched model quote", "invalid-hash"),
    )
    conn.execute(
        "INSERT INTO ai_labels VALUES (?,?,?,?,?,?,?)",
        ("invalid-id", "groq", "test-model", "uc-discovery-v2",
         json.dumps({"category":"plumbing","friction_theme":"trust_and_safety",
                     "evidence_quote":"This quote is invented","evidence_quote_valid":False,
                     "schema_issues":["evidence_quote"]}),
         "2026-12-08T00:00:00Z", ""),
    )
    conn.commit()
    conn.close()
    monkeypatch.setattr(cli, "connect", lambda: real_connect(db_path))
    monkeypatch.setattr(cli, "EXPORT_DIR", tmp_path / "exports")

    cli.export_public()
    payload = json.loads((tmp_path / "exports" / "public_insights.json").read_text())
    serialised = json.dumps(payload)
    assert payload["corpus"]["records"] == 3
    assert payload["corpus"]["by_source"] == {"apple_app_store": 1, "google_play": 2}
    assert payload["ai_pilot"]["successfully_labelled"] == 1
    assert payload["ai_pilot"]["detailed_outputs_returned"] == 2
    assert payload["ai_pilot"]["excluded_from_analysis"] == 1
    assert payload["ai_pilot"]["exact_quote_checks"] == {"checked": 2, "valid": 1}
    assert payload["ai_pilot"]["counts"]["category"]["cleaning"] == 1
    assert "plumbing" not in payload["ai_pilot"]["counts"]["category"]
    assert "private-id" not in serialised
    assert "private review body" not in serialised
    assert "https://play.google.com/store/apps/details?id=x" not in serialised


def test_public_review_export_excludes_labels_without_valid_quotes(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    conn = real_connect(db_path)
    rows = [
            ("good-id", "A technician arrived on time and fixed the tap.",
         {"category": "plumbing", "evidence_quote": "arrived on time", "evidence_quote_valid": True, "schema_issues": []}),
        ("bad-id", "The service took too long.",
         {"category": "cleaning", "evidence_quote": "It was excellent", "evidence_quote_valid": False, "schema_issues": ["evidence_quote"]}),
    ]
    for record_id, text, labels in rows:
        conn.execute(
            """INSERT INTO evidence
            (id,source,source_type,source_url,collected_at,text,content_hash)
            VALUES (?,?,?,?,?,?,?)""",
            (record_id, "google_play", "review", "https://play.google.com/store/apps/details?id=x",
             "2026-12-08T00:00:00Z", text, record_id),
        )
        conn.execute(
            "INSERT INTO ai_labels VALUES (?,?,?,?,?,?,?)",
            (record_id, "groq", "test-model", "uc-discovery-v6-token-capped",
             json.dumps(labels), "2026-12-08T00:00:00Z", ""),
        )
    conn.execute(
        """INSERT INTO evidence
        (id,source,source_type,source_url,collected_at,text,content_hash)
        VALUES (?,?,?,?,?,?,?)""",
        ("apple-id", "apple_app_store", "app_review", "https://apps.apple.com/app/id1",
         "2026-12-08T00:00:00Z", "Apple reviews are part of the public evidence snapshot.", "apple-hash"),
    )
    conn.commit()
    conn.close()
    monkeypatch.setattr(cli, "connect", lambda: real_connect(db_path))
    monkeypatch.setattr(cli, "EXPORT_DIR", tmp_path / "exports")

    cli.export_review_dataset()

    with (tmp_path / "exports" / "review_evidence.csv").open(encoding="utf-8-sig", newline="") as handle:
        exported = {row["record_id"]: row for row in csv.DictReader(handle)}
    good_id = hashlib.sha256(b"good-id").hexdigest()[:20]
    bad_id = hashlib.sha256(b"bad-id").hexdigest()[:20]
    assert exported[good_id]["ai_status"] == "labelled"
    assert json.loads(exported[good_id]["ai_labels_json"])["category"] == "plumbing"
    assert exported[bad_id]["ai_status"] == "failed"
    assert len(exported) == 3
    assert json.loads(exported[bad_id]["ai_labels_json"]) == {
        "evidence_quote_valid": False,
        "schema_issues": ["evidence_quote"],
        "excluded_from_analysis": True,
    }
