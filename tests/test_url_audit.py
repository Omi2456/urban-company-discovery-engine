from types import SimpleNamespace

from uc_discovery import quality
from uc_discovery.db import connect as real_connect


def test_url_audit_distinguishes_403_from_broken_url(tmp_path, monkeypatch):
    db_path = tmp_path / "quality.db"
    conn = real_connect(db_path)
    conn.execute(
        """INSERT INTO evidence
        (id,source,source_type,source_url,collected_at,text,content_hash,language)
        VALUES (?,?,?,?,?,?,?,?)""",
        ("reddit-1","reddit","manual_public_search_excerpt",
         "https://www.reddit.com/r/example/comments/abc/",
         "2026-12-08T00:00:00Z","Short public excerpt for audit","hash-r","en"),
    )
    conn.commit()
    conn.close()
    monkeypatch.setattr(quality,"connect",lambda: real_connect(db_path))
    monkeypatch.setattr(quality.requests,"get",lambda *args,**kwargs:
        SimpleNamespace(status_code=403,url="https://www.reddit.com/r/example/comments/abc/",close=lambda:None))
    result = quality.audit_source_urls(sample_per_source=10)
    assert result["counts"]["access_restricted"] == 1
    assert result["counts"].get("unreachable",0) == 0
    assert result["by_source"]["reddit"]["access_restricted"] == 1
