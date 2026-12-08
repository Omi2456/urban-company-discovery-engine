import json

from uc_discovery.db import connect
from uc_discovery.evaluation import add_human_label, evaluate


def test_evaluation_can_isolate_holdout_split(tmp_path, monkeypatch):
    db_path = tmp_path / "eval.db"
    monkeypatch.setattr("uc_discovery.evaluation.connect", lambda path=None: connect(db_path))
    conn = connect(db_path)
    for evidence_id in ("holdout-1", "development-1"):
        conn.execute(
            """INSERT INTO evidence
            (id,source,source_type,source_url,collected_at,text,content_hash)
            VALUES (?,?,?,?,?,?,?)""",
            (evidence_id, "google_play", "review", f"https://example.com/{evidence_id}",
             "2026-12-08T00:00:00Z", "Public evidence body for evaluation", f"hash-{evidence_id}"),
        )
        conn.execute(
            "INSERT INTO ai_labels VALUES (?,?,?,?,?,?,?)",
            (evidence_id, "groq", "model", "uc-discovery-v4",
             json.dumps({"relevance":"relevant"}), "2026-12-08T00:00:00Z", ""),
        )
    conn.commit()
    conn.close()
    add_human_label("holdout-1", "A1", {"relevance":"relevant","__split":"holdout"})
    add_human_label("development-1", "A1", {"relevance":"irrelevant","__split":"development"})

    report = evaluate(split="holdout")
    assert report["matched_items"] == 1
    assert report["split"] == "holdout"
    assert report["fields"]["relevance"]["agreement"] == 1.0
