import csv
import json

from uc_discovery.ingest import import_csv
from uc_discovery.db import connect


def test_import_csv_parses_metadata_json(tmp_path):
    db_path = tmp_path / "import.db"
    csv_path = tmp_path / "seed.csv"
    with csv_path.open("w",encoding="utf-8",newline="") as handle:
        writer = csv.DictWriter(handle,fieldnames=[
            "id","source","source_type","source_url","published_at","title",
            "text","rating","language","city","metadata_json"])
        writer.writeheader()
        writer.writerow({
            "id":"reddit-seed-1","source":"reddit","source_type":"manual_public_search_excerpt",
            "source_url":"https://www.reddit.com/r/example/comments/abc/",
            "published_at":"2026-12-08","title":"A short title",
            "text":"A sufficiently long public excerpt for ingestion.",
            "rating":"","language":"en","city":"Mumbai",
            "metadata_json":json.dumps({"collection_method":"manual_public_search_excerpt"}),
        })
    result = import_csv(csv_path,db_path=db_path)
    assert result["inserted"] == 1
    conn = connect(db_path)
    row = conn.execute("SELECT metadata_json FROM evidence WHERE id='reddit-seed-1'").fetchone()
    conn.close()
    assert json.loads(row["metadata_json"])["collection_method"] == "manual_public_search_excerpt"
