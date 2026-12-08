import hashlib, json, re
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit


def clean_text(value: str) -> str:
    # Normalise both real whitespace and escaped line breaks from source feeds.
    value = (value or "").replace("\\n", " ")
    return re.sub(r"\s+", " ", value).strip()


def canonical_url(url: str) -> str:
    if not url:
        return ""
    p = urlsplit(url.strip())
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), p.query, ""))


def content_hash(source: str, text: str) -> str:
    return hashlib.sha256((source + "|" + clean_text(text).lower()).encode()).hexdigest()


def stable_id(source: str, url: str, text: str) -> str:
    return hashlib.sha256((source + "|" + canonical_url(url) + "|" + clean_text(text)).encode()).hexdigest()[:24]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def json_dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)
