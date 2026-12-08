import csv
from pathlib import Path


def test_reddit_manual_seed_uses_short_source_linked_excerpts():
    path = Path(__file__).parents[1] / "data" / "reddit_manual_seed.csv"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 16
    for row in rows:
        assert row["source"] == "reddit"
        assert row["source_url"].startswith("https://www.reddit.com/")
        words = len((row["text"] or "").split())
        assert words <= 25
