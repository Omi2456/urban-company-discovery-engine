import json
from pathlib import Path
import typer
from rich import print
from .db import connect
from .ingest import import_csv, ingest_records
from .config import DB_PATH, EXPORT_DIR
from .evaluation import evaluate
from .ai import analyse_pending
from .collectors.playstore import collect as collect_playstore
from .collectors.apple import collect as collect_apple

app=typer.Typer(no_args_is_help=True, help="Urban Company evidence-first discovery pipeline")

@app.command()
def init():
    conn=connect(); conn.close()
    print(f"[green]Database initialised:[/green] {DB_PATH}")

@app.command()
def stats():
    conn=connect()
    total=conn.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
    by_source=conn.execute("SELECT source,COUNT(*) n FROM evidence GROUP BY source ORDER BY n DESC").fetchall()
    labelled=conn.execute("SELECT COUNT(*) FROM ai_labels").fetchone()[0]
    human=conn.execute("SELECT COUNT(*) FROM human_labels").fetchone()[0]
    print({"evidence_records":total,"ai_label_records":labelled,"human_label_records":human,
      "by_source":[dict(x) for x in by_source]})
    conn.close()

@app.command("import-csv")
def import_csv_cmd(path: Path):
    print(import_csv(path))

@app.command("collect-playstore")
def collect_playstore_cmd(app_id: str=typer.Option(...,help="Google Play app package ID"),
                          count: int=typer.Option(100,min=1,max=200),
                          lang: str="en", country: str="in"):
    rows=collect_playstore(app_id,country,count,lang)
    print(ingest_records(rows))
    print(f"Fetched {len(rows)} reviews. Check source terms and collector coverage before scaling.")

@app.command("collect-appstore")
def collect_appstore_cmd(app_id: str=typer.Option(...,help="Apple App Store numeric app ID"),
                         country: str="in", page: int=typer.Option(1,min=1,max=10)):
    rows=collect_apple(app_id,country,page)
    print(ingest_records(rows))
    print(f"Fetched {len(rows)} public RSS reviews. Feed availability and pagination are limited.")

@app.command()
def analyse(limit: int=typer.Option(50,min=1,max=1000)):
    print(analyse_pending(limit))

@app.command("evaluate")
def evaluate_cmd():
    print(json.dumps(evaluate(),indent=2))

@app.command()
def export():
    EXPORT_DIR.mkdir(parents=True,exist_ok=True)
    conn=connect()
    rows=conn.execute("""SELECT e.*,a.provider,a.model,a.prompt_version,a.labels_json
      FROM evidence e LEFT JOIN ai_labels a ON a.evidence_id=e.id""").fetchall()
    data=[dict(r) for r in rows]
    (EXPORT_DIR/"evidence.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    summary={"evidence_records":len(data),
      "sources":{r["source"]:r["n"] for r in conn.execute("SELECT source,COUNT(*) n FROM evidence GROUP BY source")},
      "ai_labelled":sum(bool(r["labels_json"]) for r in data)}
    (EXPORT_DIR/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    conn.close(); print(summary)

if __name__=="__main__": app()
