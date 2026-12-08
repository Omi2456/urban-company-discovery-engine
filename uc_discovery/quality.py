"""Auditable, bounded HTTP checks for stored public-source URLs."""
import json
from collections import Counter, defaultdict
from urllib.parse import urlparse

import requests
from .config import EXPORT_DIR
from .db import connect

ALLOWED_HOSTS = {
    "google_play": {"play.google.com"},
    "apple_app_store": {"apps.apple.com", "itunes.apple.com"},
    "reddit": {"www.reddit.com", "reddit.com"},
}


def audit_source_urls(sample_per_source: int = 10, timeout: int = 15) -> dict:
    """Check a deterministic sample of stored URLs; this verifies reachability, not authorship."""
    conn = connect()
    sources = [r[0] for r in conn.execute("SELECT DISTINCT source FROM evidence ORDER BY source")]
    checked = []
    for source in sources:
        rows = conn.execute(
            "SELECT id,source_url FROM evidence WHERE source=? ORDER BY collected_at,id LIMIT ?",
            (source, sample_per_source),
        ).fetchall()
        for row in rows:
            url = row["source_url"] or ""
            parsed = urlparse(url)
            allowed = ALLOWED_HOSTS.get(source)
            host_ok = parsed.scheme == "https" and bool(parsed.hostname)
            if allowed:
                host_ok = host_ok and parsed.hostname in allowed
            result = {
                "evidence_id": row["id"], "source": source, "source_url": url,
                "host": parsed.hostname, "host_valid": bool(host_ok),
                "http_status": None, "final_url": None, "reachable": False, "access_restricted": False, "audit_status": "not_checked", "error": "",
            }
            if host_ok:
                try:
                    response = requests.get(
                        url, timeout=timeout, allow_redirects=True,
                        headers={"User-Agent": "UC-Discovery-Research/1.0"}, stream=True,
                    )
                    restricted = response.status_code in (403, 429)
                    reachable = 200 <= response.status_code < 400
                    result.update({
                        "http_status": response.status_code, "final_url": response.url,
                        "reachable": reachable, "access_restricted": restricted,
                        "audit_status": "reachable" if reachable else (
                            "access_restricted" if restricted else "unreachable"
                        ),
                    })
                    response.close()
                except requests.RequestException as exc:
                    result["audit_status"] = "network_error"
                    result["error"] = str(exc)[:300]
            else:
                result["audit_status"] = "invalid_host"
                result["error"] = "URL is not HTTPS or host is not an expected source host."
            checked.append(result)
    conn.close()
    counts = Counter()
    by_source = defaultdict(Counter)
    for row in checked:
        key = row.get("audit_status") or (
            "reachable" if row["reachable"] else ("invalid_host" if not row["host_valid"] else "unreachable")
        )
        counts[key] += 1
        by_source[row["source"]][key] += 1
    report = {
        "sampled_records": len(checked), "counts": dict(counts),
        "by_source": {k: dict(v) for k, v in by_source.items()}, "records": checked,
        "caveat": "A reachable listing or permalink does not independently prove review authorship or that the content remains visible.",
    }
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    (EXPORT_DIR / "source_url_audit.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report
