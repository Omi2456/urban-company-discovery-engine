import sqlite3
from pathlib import Path
from .config import DB_PATH

SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS evidence (
 id TEXT PRIMARY KEY,
 source TEXT NOT NULL,
 source_type TEXT NOT NULL,
 source_url TEXT NOT NULL,
 published_at TEXT,
 collected_at TEXT NOT NULL,
 title TEXT DEFAULT '',
 text TEXT NOT NULL,
 rating INTEGER,
 category TEXT DEFAULT 'unknown',
 city TEXT DEFAULT 'unknown',
 language TEXT DEFAULT 'unknown',
 first_hand TEXT DEFAULT 'unknown',
 relevance TEXT DEFAULT 'unreviewed',
 content_hash TEXT NOT NULL,
 metadata_json TEXT DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_evidence_source ON evidence(source);
CREATE TABLE IF NOT EXISTS ai_attempts (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 evidence_id TEXT NOT NULL REFERENCES evidence(id),
 pass_name TEXT NOT NULL,
 provider TEXT NOT NULL,
 model TEXT NOT NULL,
 prompt_version TEXT NOT NULL,
 raw_output TEXT DEFAULT '',
 normalized_output TEXT DEFAULT '',
 error TEXT DEFAULT '',
 created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_ai_attempts_evidence ON ai_attempts(evidence_id);
CREATE INDEX IF NOT EXISTS idx_evidence_date ON evidence(published_at);
CREATE INDEX IF NOT EXISTS idx_evidence_category ON evidence(category);
CREATE TABLE IF NOT EXISTS collection_runs (
 run_id TEXT PRIMARY KEY,
 source TEXT NOT NULL,
 started_at TEXT NOT NULL,
 finished_at TEXT,
 attempted INTEGER DEFAULT 0,
 fetched INTEGER DEFAULT 0,
 inserted INTEGER DEFAULT 0,
 duplicates INTEGER DEFAULT 0,
 excluded INTEGER DEFAULT 0,
 errors INTEGER DEFAULT 0,
 status TEXT NOT NULL,
 notes TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS screening_labels (
 evidence_id TEXT PRIMARY KEY REFERENCES evidence(id),
 provider TEXT NOT NULL,
 model TEXT NOT NULL,
 prompt_version TEXT NOT NULL,
 labels_json TEXT NOT NULL,
 screened_at TEXT NOT NULL,
 error TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS ai_labels (
 evidence_id TEXT PRIMARY KEY REFERENCES evidence(id),
 provider TEXT NOT NULL,
 model TEXT NOT NULL,
 prompt_version TEXT NOT NULL,
 labels_json TEXT NOT NULL,
 analysed_at TEXT NOT NULL,
 error TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS human_labels (
 evidence_id TEXT PRIMARY KEY REFERENCES evidence(id),
 annotator_code TEXT NOT NULL,
 labels_json TEXT NOT NULL,
 annotated_at TEXT NOT NULL,
 notes TEXT DEFAULT ''
);
"""

def connect(path: Path | None = None):
    db_path = path or DB_PATH
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn
