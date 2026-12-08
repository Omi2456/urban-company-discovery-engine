import hashlib
import json

from uc_discovery import cli
from uc_discovery.ai import PROMPT_VERSION, SCREEN_PROMPT_VERSION
from uc_discovery.db import connect as real_connect


def test_ai_cache_round_trip_contains_only_pseudonymous_ids(tmp_path, monkeypatch):
    db_path = tmp_path / "cache.db"
    conn = real_connect(db_path)
    conn.execute(
        """INSERT INTO evidence
        (id,source,source_type,source_url,collected_at,text,content_hash,language)
        VALUES (?,?,?,?,?,?,?,?)""",
        ("evidence-1","google_play","app_review","https://example.com/review",
         "2026-12-08T00:00:00Z","private source text","hash-1","en"),
    )
    annotation_id = hashlib.sha256("evidence-1".encode()).hexdigest()[:20]
    conn.execute(
        "INSERT INTO screening_labels VALUES (?,?,?,?,?,?,?)",
        ("evidence-1","groq","qwen/qwen3.8-27b",SCREEN_PROMPT_VERSION,
         json.dumps({"candidate":True,"relevance":"relevant"}),
         "2026-12-08T00:01:00Z",""),
    )
    conn.execute(
        "INSERT INTO ai_labels VALUES (?,?,?,?,?,?,?)",
        ("evidence-1","groq","qwen/qwen3.8-27b",PROMPT_VERSION,
         json.dumps({"friction_theme":"price_transparency"}),
         "2026-12-08T00:02:00Z",""),
    )
    conn.commit()
    conn.close()
    monkeypatch.setattr(cli,"connect",lambda: real_connect(db_path))

    cache_path = tmp_path / "public_data" / "ai_label_cache.json"
    cli.export_ai_cache(path=cache_path)
    cache = json.loads(cache_path.read_text())
    serialized = json.dumps(cache)
    assert annotation_id in serialized
    assert "private source text" not in serialized
    assert "https://example.com/review" not in serialized

    conn = real_connect(db_path)
    conn.execute("DELETE FROM screening_labels")
    conn.execute("DELETE FROM ai_labels")
    conn.commit()
    conn.close()

    cli.import_ai_cache(path=cache_path)
    conn = real_connect(db_path)
    assert conn.execute("SELECT COUNT(*) FROM screening_labels").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM ai_labels").fetchone()[0] == 1
    conn.close()
