import csv, json
from pathlib import Path
from .db import connect
from .normalise import clean_text, content_hash, stable_id, canonical_url, now_iso, json_dumps

REQUIRED = {"source", "source_type", "source_url", "text"}

def ingest_records(records: list[dict], db_path=None) -> dict:
    conn = connect(db_path)
    inserted = duplicates = excluded = 0
    for raw in records:
        row = dict(raw)
        missing = REQUIRED - set(row)
        if missing: excluded += 1; continue
        text = clean_text(str(row.get("text", "")))
        url = canonical_url(str(row.get("source_url", "")))
        source = str(row.get("source", "unknown")).strip()
        if len(text) < 20 or not url or not url.startswith(("http://", "https://")):
            excluded += 1; continue
        h = content_hash(source, text)
        eid = str(row.get("id") or stable_id(source, url, text))
        cur = conn.execute("""INSERT OR IGNORE INTO evidence
          (id,source,source_type,source_url,published_at,collected_at,title,text,rating,category,city,language,content_hash,metadata_json)
          VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (eid, source, str(row.get("source_type","public_web")), url,
           row.get("published_at"), now_iso(), str(row.get("title","")), text,
           row.get("rating"), str(row.get("category","unknown")), str(row.get("city","unknown")),
           str(row.get("language","unknown")), h, json_dumps(row.get("metadata",{}))))
        if cur.rowcount: inserted += 1
        else: duplicates += 1
    conn.commit(); conn.close()
    return {"attempted":len(records),"inserted":inserted,"duplicates":duplicates,"excluded":excluded}

def import_csv(path: Path, db_path=None):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return ingest_records(list(csv.DictReader(f)), db_path)
