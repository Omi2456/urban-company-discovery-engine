import base64
import json
import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.publish_github_file import publish_file


def test_publish_file_sends_content_in_request_body(tmp_path, monkeypatch):
    source = tmp_path / "evidence.csv"
    raw = b"record_id,excerpt\nabc123,hello world\n"
    source.write_bytes(raw)
    calls = []

    def fake_request(url, token, method="GET", payload=None):
        calls.append((url, method, payload))
        if method == "GET":
            return {"sha": "existing-blob-sha"}
        return {"commit": {"sha": "published-commit"}}

    monkeypatch.setattr("scripts.publish_github_file.request", fake_request)
    result = publish_file("owner/repo", source, "publish evidence", "test-token", "public_data/review_evidence.csv")
    assert calls[0][1] == "GET"
    assert calls[0][0].endswith("/contents/public_data/review_evidence.csv")
    assert calls[1][1] == "PUT"
    assert calls[1][2]["sha"] == "existing-blob-sha"
    assert base64.b64decode(calls[1][2]["content"]) == raw
    assert result["bytes"] == len(raw)
    assert result["path"] == "public_data/review_evidence.csv"
    assert result["commit"] == "published-commit"


def test_publish_file_creates_when_contents_endpoint_returns_404(tmp_path, monkeypatch):
    source = tmp_path / "new.json"
    source.write_text(json.dumps({"ok": True}))

    def fake_request(url, token, method="GET", payload=None):
        if method == "GET":
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        return {"commit": {"sha": "new-commit"}}

    monkeypatch.setattr("scripts.publish_github_file.request", fake_request)
    result = publish_file("owner/repo", source, "create file", "test-token")
    assert result["action"] == "created"
