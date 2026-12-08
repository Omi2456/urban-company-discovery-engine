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
    assert sum(row["source"] == "google_play" for row in rows) == 4
    assert sum(row["source"] == "reddit" for row in rows) == 4
    assert {row["split"] for row in rows} == {"development", "holdout"}
    assert all(row["annotator_code"] == "" for row in rows)
    assert all(len(row["annotation_id"]) == 20 for row in rows)
    assert "evidence_id" not in rows[0]
    assert "source_url" not in rows[0]
