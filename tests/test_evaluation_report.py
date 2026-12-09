import json

from uc_discovery.db import connect
from uc_discovery.evaluation import add_human_label, evaluate


def test_evaluation_reports_per_label_disagreements_source_and_quotes(tmp_path, monkeypatch):
    db_path = tmp_path / "eval-report.db"
    monkeypatch.setattr("uc_discovery.evaluation.connect", lambda path=None: connect(db_path))
    conn = connect(db_path)
    examples = [
        ("good-1", "google_play", "Technician arrived on time and fixed the AC."),
        ("bad-1", "apple_app_store", "Payment failed and support did not respond."),
    ]
    for evidence_id, source, source_text in examples:
        conn.execute(
            """INSERT INTO evidence
            (id,source,source_type,source_url,collected_at,text,content_hash)
            VALUES (?,?,?,?,?,?,?)""",
            (evidence_id, source, "review", f"https://example.com/{evidence_id}",
             "2026-12-08T00:00:00Z", source_text, f"hash-{evidence_id}"),
        )
    conn.execute(
        "INSERT INTO ai_labels VALUES (?,?,?,?,?,?,?)",
        ("good-1", "groq", "model", "prompt-v1",
         json.dumps({"relevance":"relevant","friction_theme":"unknown"}),
         "2026-12-08T00:00:00Z", ""),
    )
    conn.execute(
        "INSERT INTO ai_labels VALUES (?,?,?,?,?,?,?)",
        ("bad-1", "groq", "model", "prompt-v1",
         json.dumps({"relevance":"relevant","friction_theme":"price_transparency"}),
         "2026-12-08T00:00:00Z", ""),
    )
    conn.commit()
    conn.close()

    add_human_label("good-1", "A1", {
        "relevance":"relevant", "friction_theme":"professional_quality",
        "evidence_quote":"Technician arrived on time", "__split":"holdout"
    })
    add_human_label("bad-1", "A1", {
        "relevance":"irrelevant", "friction_theme":"customer_support_and_recovery",
        "evidence_quote":"support did not respond", "__split":"holdout"
    })

    report = evaluate(split="holdout")
    assert report["matched_items"] == 2
    assert report["fields"]["relevance"]["agreement"] == 0.5
    assert report["fields"]["relevance"]["per_label"]["relevant"]["support"] == 1
    assert report["fields"]["friction_theme"]["n"] == 2
    assert len(report["disagreements"]) == 3
    assert report["by_source"]["google_play"]["matched_items"] == 1
    assert report["by_source"]["apple_app_store"]["matched_items"] == 1
    assert report["human_quote_checks"] == {
        "checked": 2, "valid": 2, "invalid": 0, "validity_rate": 1.0
    }


def test_evaluation_excludes_unknown_human_labels_from_field_metrics(tmp_path, monkeypatch):
    db_path = tmp_path / "eval-unknown.db"
    monkeypatch.setattr("uc_discovery.evaluation.connect", lambda path=None: connect(db_path))
    conn = connect(db_path)
    conn.execute(
        """INSERT INTO evidence
        (id,source,source_type,source_url,collected_at,text,content_hash)
        VALUES (?,?,?,?,?,?,?)""",
        ("one", "google_play", "review", "https://example.com/one",
         "2026-12-08T00:00:00Z", "Original source text", "hash-one"),
    )
    conn.execute(
        "INSERT INTO ai_labels VALUES (?,?,?,?,?,?,?)",
        ("one", "groq", "model", "prompt-v1",
         json.dumps({"relevance":"relevant"}), "2026-12-08T00:00:00Z", ""),
    )
    conn.commit()
    conn.close()
    add_human_label("one", "A1", {"relevance":"unknown", "__split":"holdout"})

    report = evaluate(split="holdout")
    assert report["fields"]["relevance"]["n"] == 0
    assert report["fields"]["relevance"]["human_unknown_excluded"] == 1
    assert report["fields"]["relevance"]["agreement"] is None
