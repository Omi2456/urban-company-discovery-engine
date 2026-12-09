import hashlib
import json
from collections import defaultdict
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
                "macro_recall": None, "macro_f1": None, "confusion": {}, "per_label": {}}
    labels = sorted({x for pair in pairs for x in pair})
    confusion = {label: {pred: 0 for pred in labels} for label in labels}
    for actual, predicted in pairs:
        confusion.setdefault(actual, {}).setdefault(predicted, 0)
        confusion[actual][predicted] += 1
    per_label = {}
    precisions, recalls, f1s = [], [], []
    for label in labels:
        tp = sum(a == label and p == label for a, p in pairs)
        fp = sum(a != label and p == label for a, p in pairs)
        fn = sum(a == label and p != label for a, p in pairs)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        support = tp + fn
        per_label[label] = {
            "support": support,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        }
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
        "per_label": per_label,
    }


def _score_rows(rows, include_disagreements=False):
    report = {"matched_items": len(rows), "fields": {}, "qualitative_fields": {}}
    disagreements = []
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
            if include_disagreements and actual != model and len(disagreements) < 100:
                disagreements.append({
                    "annotation_id": hashlib.sha256(row["evidence_id"].encode()).hexdigest()[:20],
                    "source": row["source"],
                    "field": field,
                    "human": actual,
                    "ai": model,
                })
        report["fields"][field] = {
            **_field_metrics(pairs),
            "human_unknown_excluded": excluded_unknown,
        }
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
    if include_disagreements:
        report["disagreements"] = disagreements
        report["disagreements_truncated"] = sum(
            1 for field in FIELDS for row in rows
            if _normalise(json.loads(row["human"]).get(field)) not in UNKNOWN
            and _normalise(json.loads(row["human"]).get(field)) != _normalise(json.loads(row["ai"]).get(field))
        ) > len(disagreements)
    return report


def evaluate(db_path=None, split: str | None = None) -> dict:
    conn = connect(db_path)
    rows = conn.execute("""SELECT h.evidence_id,h.labels_json AS human,a.labels_json AS ai,
                                  e.source,e.text
      FROM human_labels h
      JOIN ai_labels a ON a.evidence_id=h.evidence_id
      JOIN evidence e ON e.id=h.evidence_id
      WHERE COALESCE(a.error,'') = '' AND a.labels_json != '{}'""").fetchall()
    if split:
        rows = [row for row in rows if json.loads(row["human"]).get("__split") == split]
    report = _score_rows(rows, include_disagreements=True)
    report["split"] = split or "all_annotated_rows"

    by_source = defaultdict(list)
    for row in rows:
        by_source[row["source"]].append(row)
    report["by_source"] = {
        source: _score_rows(source_rows, include_disagreements=False)
        for source, source_rows in sorted(by_source.items())
    }

    quote_checked = quote_valid = 0
    for row in rows:
        human = json.loads(row["human"])
        quote = str(human.get("evidence_quote") or "").strip()
        if quote:
            quote_checked += 1
            quote_valid += quote in str(row["text"] or "")
    report["human_quote_checks"] = {
        "checked": quote_checked,
        "valid": quote_valid,
        "invalid": quote_checked - quote_valid,
        "validity_rate": round(quote_valid / quote_checked, 4) if quote_checked else None,
    }
    report["interpretation"] = (
        "Agreement is measured only on human-labelled, non-unknown categorical values. "
        "Per-label precision, recall, F1 and confusion matrices are reported for each field. "
        "Free-text and multi-label fields are counted for qualitative review, not exact-match F1. "
        "Human evidence quotes are checked as exact substrings of the collected source text. "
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
