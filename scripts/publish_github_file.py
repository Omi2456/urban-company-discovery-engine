"""Publish a generated file to GitHub without putting its base64 body in shell argv."""
from __future__ import annotations
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_ROOT = "https://api.github.com"

def request(url: str, token: str, method: str = "GET", payload: dict | None = None):
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
        "User-Agent": "urban-company-discovery-engine",
    })
    with urllib.request.urlopen(req, timeout=60) as response:
        raw = response.read()
        return json.loads(raw.decode("utf-8")) if raw else {}

def publish_file(repository: str, local_path: Path, message: str, token: str, remote_path: str | None = None) -> dict:
    if "/" not in repository:
        raise ValueError("GITHUB_REPOSITORY must be owner/name.")
    if not local_path.is_file():
        raise FileNotFoundError(local_path)
    relative_path = (remote_path or local_path.as_posix()).strip("/")
    if not relative_path or relative_path.startswith("../") or "/../" in relative_path:
        raise ValueError("Remote path must be a repository-relative path.")
    encoded_path = urllib.parse.quote(relative_path, safe="/")
    url = f"{API_ROOT}/repos/{repository}/contents/{encoded_path}"
    content = local_path.read_bytes()
    payload = {"message": message, "content": base64.b64encode(content).decode("ascii")}
    for attempt in range(3):
        try:
            try:
                payload["sha"] = request(url, token)["sha"]
            except urllib.error.HTTPError as exc:
                if exc.code != 404:
                    raise
                payload.pop("sha", None)
            result = request(url, token, method="PUT", payload=payload)
            return {
                "path": relative_path,
                "bytes": len(content),
                "commit": result.get("commit", {}).get("sha", ""),
                "action": "updated" if "sha" in payload else "created",
            }
        except urllib.error.HTTPError as exc:
            if exc.code == 409 and attempt < 2:
                time.sleep(1 + attempt)
                continue
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise RuntimeError(f"GitHub Contents API returned HTTP {exc.code}: {detail}") from exc
    raise RuntimeError("Could not publish file after retrying a repository conflict.")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--message", required=True)
    parser.add_argument("--remote-path", help="Repository destination path; defaults to the local path")
    args = parser.parse_args()
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN", "")
    if not repository or not token:
        parser.error("GITHUB_REPOSITORY and GH_TOKEN (or GITHUB_TOKEN) are required.")
    print(json.dumps(publish_file(repository, args.file, args.message, token, args.remote_path)))
    return 0

if __name__ == "__main__":
    sys.exit(main())
