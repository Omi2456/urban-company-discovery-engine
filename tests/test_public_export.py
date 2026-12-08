import json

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
    conn.commit()
    conn.close()
    monkeypatch.setattr(cli, "connect", lambda: real_connect(db_path))
    monkeypatch.setattr(cli, "EXPORT_DIR", tmp_path / "exports")

    cli.export_public()
    payload = json.loads((tmp_path / "exports" / "public_insights.json").read_text())
    serialised = json.dumps(payload)
    assert payload["corpus"]["records"] == 1
    assert payload["ai_pilot"]["successfully_labelled"] == 1
    assert payload["ai_pilot"]["counts"]["category"]["cleaning"] == 1
    assert "private-id" not in serialised
    assert "private review body" not in serialised
    assert "https://play.google.com/store/apps/details?id=x" not in serialised
