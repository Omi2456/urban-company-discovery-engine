import csv
from pathlib import Path

from uc_discovery import cli
from uc_discovery.db import connect as real_connect


def test_golden_sample_is_source_balanced_and_reproducible(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    conn = real_connect(db_path)
    for index in range(12):
        source = "google_play" if index < 6 else "reddit"
        conn.execute(
            """INSERT INTO evidence
            (id,source,source_type,source_url,collected_at,text,content_hash)
            VALUES (?,?,?,?,?,?,?)""",
            (f"id-{index}", source, "review", f"https://example.com/{index}",
             f"2026-12-0{(index % 8) + 1}T00:00:00Z",
             f"Public home service evidence text {index}", f"hash-{index}"),
        )
    conn.commit()
    conn.close()
    monkeypatch.setattr(cli, "connect", lambda: real_connect(db_path))
    monkeypatch.setattr(cli, "EXPORT_DIR", tmp_path / "exports")

    cli.sample_golden(count=8, seed="fixed")
    first = (tmp_path / "exports" / "golden_set_candidates.csv").read_text(encoding="utf-8-sig")
    cli.sample_golden(count=8, seed="fixed")
    second = (tmp_path / "exports" / "golden_set_candidates.csv").read_text(encoding="utf-8-sig")

    assert first == second
    rows = list(csv.DictReader(first.splitlines()))
    assert len(rows) == 8
    assert {row["source"] for row in rows} == {"google_play", "reddit"}
    assert {row["split"] for row in rows} == {"development", "holdout"}
    assert all(row["annotator_code"] == "" for row in rows)
    assert all(len(row["annotation_id"]) == 20 for row in rows)
    assert "evidence_id" not in rows[0]
    assert "text" not in rows[0]
    assert "excerpt" in rows[0]
    assert len(rows[0]["excerpt"].split()) <= 25
    assert rows[0]["source_url"].startswith("https://example.com/")


def test_golden_sample_prefers_ai_labelled_rows_without_exposing_predictions(tmp_path, monkeypatch):
    import hashlib
    import json

    db_path = tmp_path / "ai-golden.db"
    conn = real_connect(db_path)
    for evidence_id, source in (("g1", "google_play"), ("g2", "google_play"),
                                ("a1", "apple_app_store"), ("r1", "reddit")):
        conn.execute(
            """INSERT INTO evidence
            (id,source,source_type,source_url,collected_at,text,content_hash)
            VALUES (?,?,?,?,?,?,?)""",
            (evidence_id, source, "review", f"https://example.com/{evidence_id}",
             "2026-12-08T00:00:00Z", f"Public evidence text for {evidence_id}", f"hash-{evidence_id}"),
        )
    for evidence_id in ("g1", "g2", "r1"):
        quote = f"Public evidence text for {evidence_id}"
        conn.execute(
            "INSERT INTO ai_labels VALUES (?,?,?,?,?,?,?)",
            (evidence_id, "groq", "test-model", "prompt-v1",
             json.dumps({"category": "cleaning", "evidence_quote": quote,
                         "evidence_quote_valid": True, "schema_issues": []}),
             "2026-12-08T00:00:00Z", ""),
        )
    conn.commit()
    conn.close()
    monkeypatch.setattr(cli, "connect", lambda: real_connect(db_path))
    monkeypatch.setattr(cli, "EXPORT_DIR", tmp_path / "exports")

    cli.sample_golden(count=10, seed="test-seed")
    with (tmp_path / "exports" / "golden_set_candidates.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert {row["annotation_id"] for row in rows} == {
        hashlib.sha256(value.encode()).hexdigest()[:20] for value in ("g1", "g2", "r1")
    }
    assert all(not row["relevance"] and not row["category"] for row in rows)
    assert {row["split"] for row in rows} == {"development", "holdout"}
