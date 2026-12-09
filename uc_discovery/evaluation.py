import json
from collections import Counter
from .db import connect

FIELDS = ["relevance", "first_hand", "brand_context", "category", "city", "journey_stage",
          "friction_theme", "repeat_evidence", "planned_reactive_or_avoided",
          "recommendation_source", "household_context", "acquisition_channel"]
QUALITATIVE_FIELDS = ["decision_factors", "need_or_trigger", "expectation", "outcome",
                      "alternative_or_workaround"]
UNKNOWN = {"", "unknown", "unclear", "not_stated", "none", "null"}


def _normalise(value):
    if value is None:
        return "unknown"
    return str(value).strip().lower().replace(" ", "_")


def _field_metrics(pairs):
    if not pairs:
        return {"n": 0, "agreement": None, "macro_precision": None,
                "macro_recall": None, "macro_f1": None, "confusion": {}}
    labels = sorted({x for pair in pairs for x in pair})
    confusion = {label: {pred: 0 for pred in labels} for label in labels}
    for actual, predicted in pairs:
        confusion.setdefault(actual, {}).setdefault(predicted, 0)
        confusion[actual][predicted] += 1
    precisions, recalls, f1s = [], [], []
    for label in labels:
        tp = sum(a == label and p == label for a, p in pairs)
        fp = sum(a != label and p == label for a, p in pairs)
        fn = sum(a == label and p != label for a, p in pairs)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        precisions.append(precision)
        recalls.append(recall)
        f1s.append(f1)
    correct = sum(a == p for a, p in pairs)
    return {
        "n": len(pairs),
        "agreement": round(correct / len(pairs), 4),
        "macro_precision": round(sum(precisions) / len(precisions), 4),
        "macro_recall": round(sum(recalls) / len(recalls), 4),
        "macro_f1": round(sum(f1s) / len(f1s), 4),
        "confusion": confusion,
    }


def evaluate(db_path=None, split: str | None = None) -> dict:
    conn = connect(db_path)
    rows = conn.execute("""SELECT h.evidence_id,h.labels_json AS human,a.labels_json AS ai
      FROM human_labels h JOIN ai_labels a ON a.evidence_id=h.evidence_id
      WHERE COALESCE(a.error,'') = '' AND a.labels_json != '{}'""").fetchall()
    if split:
        rows = [row for row in rows if json.loads(row["human"]).get("__split") == split]
    report = {"matched_items": len(rows), "split": split or "all_annotated_rows", "fields": {}}
    for field in FIELDS:
        pairs = []
        excluded_unknown = 0
        for row in rows:
            human = json.loads(row["human"])
            predicted = json.loads(row["ai"])
            actual = _normalise(human.get(field))
            model = _normalise(predicted.get(field))
            if actual in UNKNOWN:
                excluded_unknown += 1
                continue
            pairs.append((actual, model))
        report["fields"][field] = {
            **_field_metrics(pairs),
            "human_unknown_excluded": excluded_unknown,
        }
    report["qualitative_fields"] = {}
    for field in QUALITATIVE_FIELDS:
        annotated_n = 0
        for row in rows:
            human = json.loads(row["human"])
            value = human.get(field)
            if value not in (None, "", "unknown", "not_stated", "none", [], {}):
                annotated_n += 1
        report["qualitative_fields"][field] = {
            "human_annotated_n": annotated_n,
            "scoring": "Qualitative review only; excluded from exact-match macro F1 because values are free-text or multi-label.",
        }
    report["interpretation"] = (
        "Agreement is measured only on human-labelled, non-unknown categorical values. "
        "Free-text and multi-label fields are counted for qualitative review, not exact-match scoring. "
        "This is a small-sample diagnostic, not a population accuracy estimate."
    )
    conn.close()
    return report


def add_human_label(evidence_id: str, annotator_code: str, labels: dict, notes: str = ""):
    from datetime import datetime, timezone
    conn = connect()
    conn.execute("INSERT OR REPLACE INTO human_labels VALUES (?,?,?,?,?)",
      (evidence_id, annotator_code, json.dumps(labels, ensure_ascii=False),
       datetime.now(timezone.utc).isoformat(), notes))
    conn.commit()
    conn.close()
