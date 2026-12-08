import json
from .db import connect

FIELDS = ["relevance","first_hand","category","journey_stage","friction_theme","repeat_evidence"]

def evaluate(db_path=None) -> dict:
    conn=connect(db_path)
    rows=conn.execute("""SELECT h.evidence_id,h.labels_json AS human,a.labels_json AS ai
      FROM human_labels h JOIN ai_labels a ON a.evidence_id=h.evidence_id""").fetchall()
    report={"matched_items":len(rows),"fields":{}}
    for field in FIELDS:
      comparable=[]
      for row in rows:
        h=json.loads(row["human"]); a=json.loads(row["ai"])
        if field in h and field in a and h[field] not in ("",None,"unknown"):
          comparable.append((str(h[field]).lower(),str(a[field]).lower()))
      correct=sum(x==y for x,y in comparable)
      report["fields"][field]={"n":len(comparable),"correct":correct,
        "agreement":round(correct/len(comparable),4) if comparable else None}
    conn.close()
    return report

def add_human_label(evidence_id: str, annotator_code: str, labels: dict, notes: str=""):
    from datetime import datetime, timezone
    conn=connect()
    conn.execute("INSERT OR REPLACE INTO human_labels VALUES (?,?,?,?,?)",
      (evidence_id,annotator_code,json.dumps(labels,ensure_ascii=False),datetime.now(timezone.utc).isoformat(),notes))
    conn.commit(); conn.close()
