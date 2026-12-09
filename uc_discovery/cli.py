import csv
import hashlib
import json
import os
from pathlib import Path
import typer
from rich import print
from .db import connect
from .ingest import import_csv, ingest_records
from .config import DB_PATH, EXPORT_DIR
from .evaluation import evaluate
from .ai import analyse_pending, PROMPT_VERSION, SCREEN_PROMPT_VERSION, AI_MODEL
from .quality import audit_source_urls
from .privacy import redact_pii, redact_nested_pii

app = typer.Typer(no_args_is_help=True, help="Urban Company evidence-first discovery pipeline")


def _usable_public_labels(labels: object) -> bool:
    """Only promote detailed labels with a valid quote and clean schema to analysis."""
    return (
        isinstance(labels, dict)
        and labels.get("evidence_quote_valid") is True
        and not labels.get("schema_issues")
    )


@app.command()
def init():
    conn = connect()
    conn.close()
    print(f"[green]Database initialised:[/green] {DB_PATH}")


@app.command()
def stats():
    conn = connect()
    total = conn.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
    by_source = conn.execute("SELECT source,COUNT(*) n FROM evidence GROUP BY source ORDER BY n DESC").fetchall()
    labelled = conn.execute("SELECT COUNT(*) FROM ai_labels WHERE error = '' AND labels_json != '{}'").fetchone()[0]
    human = conn.execute("SELECT COUNT(*) FROM human_labels").fetchone()[0]
    print({"evidence_records": total, "ai_label_records": labelled, "human_label_records": human,
           "by_source": [dict(x) for x in by_source]})
    conn.close()


@app.command("import-csv")
def import_csv_cmd(path: Path):
    print(import_csv(path))


@app.command("collect-playstore")
def collect_playstore_cmd(
    app_id: str = typer.Option(..., help="Google Play app package ID"),
    count: int = typer.Option(3000, min=1, max=20000),
    lang: str = "en",
    country: str = "in",
    sort: str = typer.Option("newest", help="Review order: newest or relevant"),
):
    from .collectors.playstore import collect as collect_playstore
    rows = collect_playstore(app_id, country, count, lang, sort=sort)
    print(ingest_records(rows))
    print(f"Fetched {len(rows)} reviews for language={lang}, sort={sort}. Pagination stops when the source returns no next page.")


@app.command("collect-appstore")
def collect_appstore_cmd(
    app_id: str = typer.Option(..., help="Apple App Store numeric app ID"),
    country: str = "in",
    page: int = typer.Option(1, min=1, max=10),
):
    from .collectors.apple import collect as collect_apple
    rows = collect_apple(app_id, country, page)
    print(ingest_records(rows))
    print(f"Fetched {len(rows)} public RSS reviews. Feed availability and pagination are limited.")


@app.command("collect-reddit")
def collect_reddit_cmd(
    subreddit: str = typer.Option(..., help="Subreddit name without r/"),
    query: str = typer.Option(..., help="Search phrase"),
    count: int = typer.Option(300, min=1, max=1000),
):
    from .collectors.reddit import collect as collect_reddit
    rows = collect_reddit(subreddit, query, count)
    print(ingest_records(rows))
    print(f"Fetched {len(rows)} public posts from r/{subreddit}; Reddit may restrict unauthenticated access.")


@app.command()
def audit_urls(sample_per_source: int = typer.Option(10, min=1, max=100)):
    print(json.dumps(audit_source_urls(sample_per_source), indent=2))


@app.command("sample-golden")
def sample_golden(
    count: int = typer.Option(40, min=10, max=200),
    seed: str = typer.Option("20261208"),
):
    """Create a source/language/rating-stratified annotation sample."""
    conn = connect()
    ai_labelled_ids = set()
    for record in conn.execute(
        """SELECT a.evidence_id,a.labels_json FROM ai_labels a
           WHERE COALESCE(a.error,'')='' AND a.labels_json!='{}'"""
    ):
        try:
            parsed = json.loads(record["labels_json"])
        except (TypeError, json.JSONDecodeError):
            continue
        if _usable_public_labels(parsed):
            ai_labelled_ids.add(record["evidence_id"])
    ai_labelled_total = len(ai_labelled_ids)
    sources = [r[0] for r in conn.execute("SELECT DISTINCT source FROM evidence ORDER BY source")]
    pools = {}
    for source in sources:
        if ai_labelled_total:
            pools[source] = [row for row in conn.execute(
                """SELECT e.id,e.source,e.source_type,e.source_url,e.published_at,e.rating,e.language,e.title,e.text
                   FROM evidence e JOIN ai_labels a ON a.evidence_id=e.id
                   WHERE e.source=? AND COALESCE(a.error,'')='' AND a.labels_json!='{}'""",
                (source,),
            ).fetchall() if row["id"] in ai_labelled_ids]
        else:
            pools[source] = conn.execute(
                "SELECT id,source,source_type,source_url,published_at,rating,language,title,text FROM evidence WHERE source=?",
                (source,),
            ).fetchall()
        pools[source] = sorted(
            pools[source],
            key=lambda row: hashlib.sha256(f"{seed}:{row['id']}".encode()).hexdigest(),
        )
    strata = {}
    for source in sources:
        for row in pools[source]:
            key = (source, row["language"] or "unknown", str(row["rating"] or "unknown"))
            strata.setdefault(key, []).append(row)
    selected = []
    cursor = 0
    while len(selected) < count:
        added = False
        for key in sorted(strata):
            if cursor < len(strata[key]) and len(selected) < count:
                selected.append(strata[key][cursor])
                added = True
        if not added:
            break
        cursor += 1
    conn.close()
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / "golden_set_candidates.csv"
    fields = ["split","annotation_id","source","source_type","source_url","published_at","rating","language",
              "title","excerpt","annotator_code","relevance","first_hand","brand_context",
              "category","city","journey_stage","friction_theme","repeat_evidence",
              "planned_reactive_or_avoided","decision_factors","need_or_trigger",
              "expectation","outcome","alternative_or_workaround",
              "recommendation_source","household_context","acquisition_channel",
              "evidence_quote","notes"]
    with path.open("w",encoding="utf-8-sig",newline="") as handle:
        writer = csv.DictWriter(handle,fieldnames=fields)
        writer.writeheader()
        for index,row in enumerate(selected):
            record = {key: row[key] for key in ("source","source_type","source_url","published_at","rating","language")}
            record["annotation_id"] = hashlib.sha256(row["id"].encode()).hexdigest()[:20]
            record["title"] = redact_pii(row["title"] or "")
            safe_text = redact_pii(row["text"] or "")
            record["excerpt"] = " ".join(safe_text.split()[:25])
            record["split"] = "development" if index % 2 == 0 else "holdout"
            record.update({key:"" for key in fields if key not in record})
            record["notes"] = "25-word excerpt only; open source_url for full context. Best-effort PII redaction applied."
            writer.writerow(record)
    print({"candidate_records":len(selected),
           "source_counts":{s:sum(r["source"]==s for r in selected) for s in sources},
           "development":sum(i%2==0 for i in range(len(selected))),
           "holdout":sum(i%2==1 for i in range(len(selected))),
           "path":str(path),
           "ai_labelled_pool":ai_labelled_total,
           "warning":("Candidates were sampled from successfully AI-labelled records, but AI predictions are intentionally omitted from the annotation file. " if ai_labelled_total else "No AI labels existed; this is a general evidence sample and will not overlap the model holdout. ") + "Best-effort PII redaction is not perfect. Human labels must be completed independently."})


@app.command()
def analyse(
    limit: int = typer.Option(50, min=1, max=3000),
    retry_failed: bool = typer.Option(False, help="Explicitly retry failed records after checking provider quota."),
):
    print(analyse_pending(limit, pause_seconds=8.0, retry_failed=retry_failed))



@app.command("import-human-labels")
def import_human_labels(path: Path):
    """Import independently completed annotations using pseudonymous sample IDs."""
    from .evaluation import add_human_label
    conn = connect()
    id_map = {
        hashlib.sha256(row["id"].encode()).hexdigest()[:20]: row["id"]
        for row in conn.execute("SELECT id FROM evidence")
    }
    conn.close()
    label_fields = ["relevance","first_hand","brand_context","category","city",
                    "journey_stage","friction_theme","repeat_evidence",
                    "planned_reactive_or_avoided","decision_factors","need_or_trigger",
                    "expectation","outcome","alternative_or_workaround",
                    "recommendation_source","household_context","acquisition_channel",
                    "evidence_quote"]
    imported = skipped = 0
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            evidence_id = (row.get("evidence_id") or "").strip()
            if not evidence_id:
                annotation_id = (row.get("annotation_id") or "").strip()
                evidence_id = id_map.get(annotation_id, "")
            annotator = (row.get("annotator_code") or "").strip()
            if not evidence_id or not annotator:
                skipped += 1
                continue
            labels = {key:(row.get(key) or "").strip() for key in label_fields}
            labels = {key:value for key,value in labels.items() if value}
            labels["__split"] = (row.get("split") or "unspecified").strip()
            if not any(key != "__split" for key in labels):
                skipped += 1
                continue
            add_human_label(evidence_id, annotator, labels, (row.get("notes") or "").strip())
            imported += 1
    print({"human_labels_imported":imported,"rows_skipped":skipped,
           "note":"Human labels remain separate from AI predictions; annotate without viewing AI outputs."})


@app.command("evaluate")
def evaluate_cmd(split: str = typer.Option(None, help="Optional split filter: development or holdout")):
    print(json.dumps(evaluate(split=split), indent=2))


@app.command()
def export():
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    conn = connect()
    rows = conn.execute("""SELECT e.*,a.provider,a.model,a.prompt_version,a.labels_json,a.error AS ai_error
      FROM evidence e LEFT JOIN ai_labels a ON a.evidence_id=e.id""").fetchall()
    data = [dict(r) for r in rows]
    (EXPORT_DIR / "evidence.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "evidence_records": len(data),
        "sources": {r["source"]: r["n"] for r in conn.execute("SELECT source,COUNT(*) n FROM evidence GROUP BY source")},
        "ai_labelled": sum(bool(r["labels_json"]) and r["labels_json"] != "{}" and not r["ai_error"] for r in data),
        "ai_failed": sum(bool(r["ai_error"]) for r in data),
        "synthetic_examples_excluded": True,
    }
    (EXPORT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    conn.close()
    print(summary)


@app.command("export-ai-cache")
def export_ai_cache(path: Path = typer.Option(Path("public_data/ai_label_cache.json"))):
    """Export successful AI labels with pseudonymous IDs only; no text or URLs."""
    conn = connect()
    cache = {"schema_version":1,"screening":[],"detailed":[],"attempts":[]}
    for table, target in (("screening_labels","screening"),("ai_labels","detailed")):
        time_column = "screened_at" if table == "screening_labels" else "analysed_at"
        rows = conn.execute(
            f"""SELECT e.id,e.source,e.language,a.provider,a.model,a.prompt_version,
                       a.labels_json,a.{time_column} AS labelled_at,a.error
                FROM {table} a JOIN evidence e ON e.id=a.evidence_id
                WHERE COALESCE(a.error,'')='' AND a.labels_json!='{{}}'"""
        ).fetchall()
        for row in rows:
            try:
                labels = json.loads(row["labels_json"])
                original_quote = labels.get("evidence_quote", "")
                labels = redact_nested_pii(labels)
                if original_quote and labels.get("evidence_quote", "") != original_quote:
                    labels["evidence_quote"] = ""
                    labels["evidence_quote_valid"] = False
            except (TypeError,json.JSONDecodeError):
                continue
            cache[target].append({
                "annotation_id":hashlib.sha256(row["id"].encode()).hexdigest()[:20],
                "source":row["source"],"language":row["language"],
                "provider":row["provider"],"model":row["model"],
                "prompt_version":row["prompt_version"],"labels":labels,
                "labelled_at":row["labelled_at"],
            })
    for row in conn.execute(
        """SELECT evidence_id,pass_name,provider,model,prompt_version,raw_output,
                  normalized_output,error,created_at
           FROM ai_attempts ORDER BY id"""
    ):
        normalized_output = row["normalized_output"] or ""
        try:
            normalized = json.loads(normalized_output) if normalized_output else {}
            if isinstance(normalized, dict):
                original_quote = normalized.get("evidence_quote", "")
                normalized = redact_nested_pii(normalized)
                if original_quote and normalized.get("evidence_quote", "") != original_quote:
                    normalized["evidence_quote"] = ""
                    normalized["evidence_quote_valid"] = False
                normalized_output = json.dumps(normalized, ensure_ascii=False)
        except (TypeError, json.JSONDecodeError):
            normalized_output = ""
        cache["attempts"].append({
            "annotation_id":hashlib.sha256(row["evidence_id"].encode()).hexdigest()[:20],
            "pass_name":row["pass_name"],"provider":row["provider"],"model":row["model"],
            "prompt_version":row["prompt_version"],"normalized_output":normalized_output,"error":row["error"],
            "created_at":row["created_at"],
        })
    conn.close()
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding="utf-8")
    print({"screening_labels":len(cache["screening"]),
           "detailed_labels":len(cache["detailed"]),
           "attempt_history":len(cache["attempts"]),
           "failed_attempts":sum(bool(x["error"]) for x in cache["attempts"]),
           "pseudonymous_ids_only":True,"path":str(path)})


@app.command("import-ai-cache")
def import_ai_cache(path: Path = typer.Option(Path("public_data/ai_label_cache.json"))):
    """Restore prior AI labels by pseudonymous ID after a fresh source collection."""
    if not path.exists():
        print({"imported_screening":0,"imported_detailed":0,"status":"cache_not_found"})
        return
    from .ai import SCREEN_PROMPT_VERSION
    conn = connect()
    id_map = {
        hashlib.sha256(row["id"].encode()).hexdigest()[:20]:row["id"]
        for row in conn.execute("SELECT id FROM evidence")
    }
    cache = json.loads(path.read_text(encoding="utf-8"))
    imported_screening = imported_detailed = skipped = 0
    for target, table, expected_prompt in (
        ("screening","screening_labels",SCREEN_PROMPT_VERSION),
        ("detailed","ai_labels",PROMPT_VERSION),
    ):
        for item in cache.get(target,[]):
            evidence_id = id_map.get(item.get("annotation_id",""))
            if not evidence_id or item.get("prompt_version") != expected_prompt:
                skipped += 1
                continue
            labels_json = json.dumps(item.get("labels",{}),ensure_ascii=False)
            conn.execute(
                f"INSERT OR REPLACE INTO {table} VALUES (?,?,?,?,?,?,?)",
                (evidence_id,item.get("provider","unknown"),item.get("model","unknown"),
                 expected_prompt,labels_json,item.get("labelled_at") or "", ""),
            )
            if target == "screening":
                imported_screening += 1
            else:
                imported_detailed += 1
    imported_attempts = 0
    for item in cache.get("attempts",[]):
        evidence_id = id_map.get(item.get("annotation_id",""))
        if not evidence_id:
            skipped += 1
            continue
        attempt_time = item.get("created_at","")
        attempt_error = item.get("error","")
        exists = conn.execute(
            """SELECT 1 FROM ai_attempts
               WHERE evidence_id=? AND pass_name=? AND created_at=? AND error=? LIMIT 1""",
            (evidence_id,item.get("pass_name","unknown"),attempt_time,attempt_error),
        ).fetchone()
        if exists:
            continue
        conn.execute(
            """INSERT INTO ai_attempts
               (evidence_id,pass_name,provider,model,prompt_version,raw_output,normalized_output,error,created_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (evidence_id,item.get("pass_name","unknown"),item.get("provider","unknown"),
             item.get("model","unknown"),item.get("prompt_version","unknown"),
             item.get("raw_output",""),item.get("normalized_output",""),
             attempt_error,attempt_time),
        )
        imported_attempts += 1
    conn.commit()
    conn.close()
    print({"imported_screening":imported_screening,
           "imported_detailed":imported_detailed,"imported_attempts":imported_attempts,
           "skipped":skipped,"prompt_version_matched":True})


@app.command("export-public")
def export_public():
    """Export aggregate-only public evidence for the dashboard."""
    from collections import Counter
    from datetime import datetime, timezone
    conn = connect()
    total = conn.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
    sources = {r["source"]: r["n"] for r in conn.execute(
        "SELECT source,COUNT(*) n FROM evidence GROUP BY source ORDER BY source")}
    coverage = []
    for source_row in conn.execute("SELECT DISTINCT source FROM evidence ORDER BY source"):
        source = source_row["source"]
        dates = conn.execute(
            "SELECT MIN(published_at) first_published,MAX(published_at) last_published,COUNT(*) records,SUM(CASE WHEN rating IS NOT NULL THEN 1 ELSE 0 END) rated FROM evidence WHERE source=?",
            (source,),
        ).fetchone()
        source_types = {r["source_type"]:r["n"] for r in conn.execute(
            "SELECT source_type,COUNT(*) n FROM evidence WHERE source=? GROUP BY source_type ORDER BY source_type",(source,))}
        languages = {r["language"]:r["n"] for r in conn.execute(
            "SELECT language,COUNT(*) n FROM evidence WHERE source=? GROUP BY language ORDER BY language",(source,))}
        coverage.append({"source":source,"records":dates["records"],
                         "first_published":dates["first_published"],"last_published":dates["last_published"],
                         "records_with_rating":dates["rated"],"source_types":source_types,"languages":languages})
    detailed_rows = conn.execute(
        """SELECT a.labels_json,e.source,e.language FROM ai_labels a
           JOIN evidence e ON e.id=a.evidence_id
           WHERE COALESCE(a.error,'')='' AND a.labels_json!='{}'""").fetchall()
    ai_rows = []
    excluded_label_records = 0
    quote_valid = quote_total = 0
    schema_issue_records = 0
    for row in detailed_rows:
        try:
            labels = json.loads(row["labels_json"])
        except (TypeError, json.JSONDecodeError):
            excluded_label_records += 1
            continue
        if not isinstance(labels, dict):
            excluded_label_records += 1
            continue
        if "evidence_quote_valid" in labels:
            quote_total += 1
            quote_valid += bool(labels["evidence_quote_valid"])
        schema_issue_records += bool(labels.get("schema_issues"))
        if _usable_public_labels(labels):
            ai_rows.append(row)
        else:
            excluded_label_records += 1
    screened_success = 0
    screened_candidates = 0
    screened_failed = 0
    screening_by_stratum = {}
    for screen_row in conn.execute(
        """SELECT s.labels_json,s.error,e.source,e.language
           FROM screening_labels s JOIN evidence e ON e.id=s.evidence_id
           """
    ):
        stratum = str(screen_row["source"]) + "|" + str(screen_row["language"] or "unknown")
        bucket = screening_by_stratum.setdefault(stratum, {"screened":0,"candidates":0,"failed":0})
        if screen_row["error"]:
            screened_failed += 1
            bucket["failed"] += 1
            continue
        try:
            screen_labels = json.loads(screen_row["labels_json"] or "{}")
        except (TypeError, json.JSONDecodeError):
            screen_labels = {}
        if screen_labels:
            screened_success += 1
            bucket["screened"] += 1
            if screen_labels.get("candidate"):
                screened_candidates += 1
                bucket["candidates"] += 1
    ai_by_stratum = {}
    counters = {key: Counter() for key in (
        "category","journey_stage","friction_theme","brand_context",
        "first_hand","relevance","repeat_evidence","planned_reactive_or_avoided",
        "recommendation_source","household_context","acquisition_channel")}
    for row in ai_rows:
        try:
            labels = json.loads(row["labels_json"])
            stratum = str(row["source"]) + "|" + str(row["language"] or "unknown")
            ai_by_stratum[stratum] = ai_by_stratum.get(stratum,0) + 1
        except (TypeError, json.JSONDecodeError):
            continue
        for key,counter in counters.items():
            value = str(labels.get(key,"unknown") or "unknown").strip()
            counter[value if value else "unknown"] += 1
    human_rows = conn.execute("SELECT labels_json FROM human_labels").fetchall()
    human_by_split = {}
    for human_row in human_rows:
        try:
            split_name = json.loads(human_row["labels_json"]).get("__split","unspecified")
        except (TypeError,json.JSONDecodeError):
            split_name = "unspecified"
        human_by_split[split_name] = human_by_split.get(split_name,0) + 1
    holdout_evaluation = evaluate(split="holdout")
    audit_path = EXPORT_DIR / "source_url_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else {}
    public_snapshot_path = Path("public_data/public_insights.json")
    historical_ai_pilots = []
    if public_snapshot_path.exists():
        try:
            previous_snapshot = json.loads(public_snapshot_path.read_text(encoding="utf-8"))
            historical_ai_pilots = previous_snapshot.get("historical_ai_pilots", [])
        except (OSError, json.JSONDecodeError):
            historical_ai_pilots = []
    current_run_id = os.getenv("GITHUB_RUN_ID", "")
    if screened_success or screened_failed or len(ai_rows):
        if not any(str(item.get("run_id","")) == current_run_id and current_run_id
                   for item in historical_ai_pilots):
            historical_ai_pilots.append({
                "run_id": current_run_id or None,
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "model": AI_MODEL,
                "screened": screened_success,
                "candidates": screened_candidates,
                "screening_failures": screened_failed,
                "detailed_labels": len(detailed_rows),
                "usable_detailed_labels": len(ai_rows),
                "excluded_detailed_labels": excluded_label_records,
                "schema_issue_records": schema_issue_records,
                "exact_quote_checks": {"checked": quote_total, "valid": quote_valid},
            })
    attempt_rows = conn.execute(
        """SELECT pass_name,COUNT(*) AS attempts,
                  SUM(CASE WHEN COALESCE(error,'')!='' THEN 1 ELSE 0 END) AS failures
           FROM ai_attempts GROUP BY pass_name ORDER BY pass_name"""
    ).fetchall()
    attempt_history = {
        "total_attempts": conn.execute("SELECT COUNT(*) FROM ai_attempts").fetchone()[0],
        "failed_attempts": conn.execute("SELECT COUNT(*) FROM ai_attempts WHERE COALESCE(error,'')!=''").fetchone()[0],
        "by_pass": {r["pass_name"]:{"attempts":r["attempts"],"failures":r["failures"] or 0} for r in attempt_rows},
    }
    limitations = [
        "Public reviews and forum posts are self-selected and are not representative of all customers.",
        "Public complaints and praise do not establish whether a customer booked again within 90 days.",
        "AI labels are exploratory until checked against an independently human-labelled holdout set.",
        "URL reachability does not prove authorship or continued visibility of source content.",
        "Counts describe collected public records, not unique Urban Company customers or bookings.",
    ]
    if sources.get("reddit", 0) > 0:
        limitations.append(
            "Reddit includes a small manually curated public search-index excerpt sample, not a full automated post/comment corpus."
        )
    else:
        limitations.append(
            "Reddit is not represented in this snapshot: public RSS was discontinued in November 2026; "
            "automated collection requires an already-approved OAuth Data API app."
        )
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "corpus": {"records": total, "by_source": sources, "source_coverage": coverage},
        "historical_ai_pilots": historical_ai_pilots,
        "ai_attempt_history": attempt_history,
        "ai_pilot": {
            "screening": {
                "successfully_screened": screened_success,
                "candidate_records": screened_candidates,
                "failed": screened_failed,
                "prompt_version": SCREEN_PROMPT_VERSION,
                "by_source_language": screening_by_stratum,
            },
            "successfully_labelled": len(ai_rows),
            "detailed_outputs_returned": len(detailed_rows),
            "excluded_from_analysis": excluded_label_records,
            "labelled_by_source_language": ai_by_stratum,
            "records_with_schema_issues": schema_issue_records,
            "prompt_version": PROMPT_VERSION,
            "counts": {key: dict(value.most_common()) for key,value in counters.items()},
            "exact_quote_checks": {"checked": quote_total, "valid": quote_valid},
        },
        "human_annotation": {"labelled_records": len(human_rows), "by_split": human_by_split, "holdout_evaluation": holdout_evaluation},
        "source_url_audit": {
            "sampled_records": audit.get("sampled_records",0),
            "counts": audit.get("counts",{}),
            "by_source": audit.get("by_source",{}),
        },
        "limitations": limitations,
    }
    EXPORT_DIR.mkdir(parents=True,exist_ok=True)
    path=EXPORT_DIR / "public_insights.json"
    path.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")
    conn.close()
    print({"path":str(path),"corpus_records":total,"ai_labelled":len(ai_rows),
           "raw_text_or_usernames_published":False})




@app.command("export-review-dataset")
def export_review_dataset():
    """Publish a reviewable, privacy-filtered public evidence CSV.

    Excerpts are capped at 25 words per source item. Raw full-text evidence
    remains in the short-lived private workflow artifact, not the repository.
    """
    import re
    conn = connect()
    rows = conn.execute("""SELECT e.*,a.provider,a.model,a.prompt_version,a.labels_json,
                                  a.error AS ai_error
                           FROM evidence e LEFT JOIN ai_labels a ON a.evidence_id=e.id
                           ORDER BY e.source,e.published_at,e.id""").fetchall()
    conn.close()
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / "review_evidence.csv"
    fields = ["record_id","source","source_type","source_url","published_at",
              "rating","language","excerpt","excerpt_word_count","app_version",
              "thumbs_up","ai_provider","ai_model","ai_prompt_version","ai_labels_json",
              "ai_status"]
    with path.open("w",encoding="utf-8-sig",newline="") as handle:
        writer = csv.DictWriter(handle,fieldnames=fields)
        writer.writeheader()
        for row in rows:
            safe_text = redact_pii(row["text"] or "")
            words = re.findall(r"\S+", safe_text)
            excerpt = " ".join(words[:25])
            try:
                metadata = json.loads(row["metadata_json"] or "{}")
            except (TypeError,json.JSONDecodeError):
                metadata = {}
            labels = ""
            label_usable = False
            if row["labels_json"] and row["labels_json"] != "{}" and not row["ai_error"]:
                try:
                    parsed_labels = json.loads(row["labels_json"])
                    original_quote = parsed_labels.get("evidence_quote", "")
                    parsed_labels = redact_nested_pii(parsed_labels)
                    if original_quote and parsed_labels.get("evidence_quote", "") != original_quote:
                        parsed_labels["evidence_quote"] = ""
                        parsed_labels["evidence_quote_valid"] = False
                    label_usable = _usable_public_labels(parsed_labels)
                    if label_usable:
                        labels = json.dumps(parsed_labels, ensure_ascii=False)
                    else:
                        labels = json.dumps({
                            "evidence_quote_valid": bool(parsed_labels.get("evidence_quote_valid")),
                            "schema_issues": parsed_labels.get("schema_issues", []),
                            "excluded_from_analysis": True,
                        }, ensure_ascii=False)
                except (TypeError, json.JSONDecodeError):
                    labels = ""
            writer.writerow({
                "record_id":hashlib.sha256(row["id"].encode()).hexdigest()[:20],
                "source":row["source"],"source_type":row["source_type"],
                "source_url":row["source_url"],"published_at":row["published_at"],
                "rating":row["rating"],"language":row["language"],
                "excerpt":excerpt,"excerpt_word_count":len(words[:25]),
                "app_version":metadata.get("app_version",""),
                "thumbs_up":metadata.get("thumbs_up",""),
                "ai_provider":row["provider"] if label_usable else "",
                "ai_model":row["model"] if label_usable else "",
                "ai_prompt_version":row["prompt_version"] if label_usable else "",
                "ai_labels_json":labels,
                "ai_status":"labelled" if label_usable else ("failed" if labels or row["ai_error"] else "not_labelled"),
            })
    print({"public_rows":len(rows),"path":str(path),
           "excerpt_limit_words":25,"raw_full_text_published":False,
           "ai_labelled_rows":sum(
               bool(r["labels_json"] and r["labels_json"] != "{}" and not r["ai_error"]
                    and _usable_public_labels(json.loads(r["labels_json"])))
               for r in rows)})


if __name__ == "__main__":
    app()
