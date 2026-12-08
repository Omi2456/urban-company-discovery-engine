from uc_discovery import ai
from uc_discovery.db import connect as real_connect


def test_ai_pilot_round_robins_across_source_language_strata(tmp_path, monkeypatch):
    db_path = tmp_path / "sample.db"
    conn = real_connect(db_path)
    records = [
        ("g1", "google_play", "en"),
        ("g2", "google_play", "en"),
        ("g3", "google_play", "hi"),
        ("a1", "apple_app_store", "en"),
        ("r1", "reddit", "unknown"),
        ("r2", "reddit", "unknown"),
    ]
    for evidence_id, source, language in records:
        conn.execute(
            """INSERT INTO evidence
            (id,source,source_type,source_url,published_at,collected_at,text,language,content_hash)
            VALUES (?,?,?,?,?,?,?,?,?)""",
            (evidence_id, source, "review", f"https://example.com/{evidence_id}",
             "2026-12-01T00:00:00Z", "2026-12-08T00:00:00Z",
             f"Evidence body {evidence_id}", language, f"hash-{evidence_id}"),
        )
    conn.commit()
    conn.close()
    monkeypatch.setattr(ai, "connect", lambda: real_connect(db_path))

    def fake_classify(text):
        return {
            "relevance": "relevant", "first_hand": "yes",
            "brand_context": "urban_company", "category": "cleaning",
            "city": "unknown", "journey_stage": "service_delivery",
            "need_or_trigger": "unknown", "planned_reactive_or_avoided": "unknown",
            "decision_factors": [], "expectation": "unknown", "outcome": "unknown",
            "friction_theme": "unknown", "alternative_or_workaround": "unknown",
            "recommendation_source": "unknown", "household_context": "unknown",
            "acquisition_channel": "unknown", "repeat_evidence": "none",
            "evidence_quote": text, "confidence": "medium", "uncertainty_note": "",
        }
    def fake_screen(text):
        return {"relevance": "relevant", "first_hand": "yes",
                "brand_context": "urban_company", "candidate": True,
                "reason": "Direct first-hand service experience"}

    monkeypatch.setattr(ai, "screen", fake_screen)
    monkeypatch.setattr(ai, "classify", fake_classify)

    result = ai.analyse_pending(limit=4, pause_seconds=0)
    assert result["attempted"] == 4
    assert result["analysed"] == 4
    assert len(result["sampled_strata"]) == 4
    assert set(result["sampled_strata"].values()) == {1}
