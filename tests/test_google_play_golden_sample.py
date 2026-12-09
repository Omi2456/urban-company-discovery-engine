import csv
from collections import Counter

from uc_discovery import cli
from uc_discovery.db import connect as real_connect


def test_golden_sample_round_robins_google_play_language_and_rating(tmp_path, monkeypatch):
    db_path = tmp_path / "reviews.db"
    conn = real_connect(db_path)
    for language in ("en", "hi"):
        for rating in ("1", "3", "5"):
            for index in range(4):
                record_id = f"{language}-{rating}-{index}"
                conn.execute(
                    """INSERT INTO evidence
                    (id,source,source_type,source_url,collected_at,rating,language,text,content_hash)
                    VALUES (?,?,?,?,?,?,?,?,?)""",
                    (record_id, "google_play", "review",
                     "https://play.google.com/store/apps/details?id=com.urbanclap.urbanclap",
                     "2026-12-08T00:00:00Z", rating, language,
                     "A public review with enough context for a human annotation sample.", record_id),
                )
    conn.commit()
    conn.close()
    monkeypatch.setattr(cli, "connect", lambda: real_connect(db_path))
    monkeypatch.setattr(cli, "EXPORT_DIR", tmp_path / "exports")

    cli.sample_golden(count=12, seed="balanced-test")

    with (tmp_path / "exports" / "golden_set_candidates.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 12
    assert Counter((row["language"], row["rating"]) for row in rows) == {
        (language, rating): 2 for language in ("en", "hi") for rating in ("1", "3", "5")
    }
    assert Counter(row["split"] for row in rows) == {"development": 6, "holdout": 6}
