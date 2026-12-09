import csv
from pathlib import Path
from urllib.parse import urlparse


def test_public_manual_seed_is_source_linked_and_excerpt_capped():
    path = Path(__file__).resolve().parents[1] / "data" / "public_review_seed.csv"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 7
    assert {row["source"] for row in rows} == {"trustpilot", "reddit"}
    for row in rows:
        parsed = urlparse(row["source_url"])
        assert parsed.scheme == "https"
        assert parsed.netloc in {"www.trustpilot.com", "www.reddit.com"}
        assert row["source_type"] == "manual_public_search_excerpt"
        assert len(row["text"].split()) <= 25
        assert row["id"]
