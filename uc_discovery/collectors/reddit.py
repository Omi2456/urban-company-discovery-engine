"""Public Reddit search collector.

Uses Reddit's publicly accessible JSON search endpoint without login. Availability,
pagination and permitted use can change; stop on 403/429 and respect Retry-After.
No usernames or profile data are stored.
"""
import time
import requests

BASE = "https://www.reddit.com"


def collect(subreddit: str, query: str, limit: int = 500, sort: str = "new",
            after: str | None = None, pause_seconds: float = 1.5) -> list[dict]:
    target = max(1, min(int(limit), 1000))
    headers = {"User-Agent": "UCDiscoveryResearch/1.0 (public academic/product research)"}
    params = {"q": query, "sort": sort, "t": "all", "limit": 100, "raw_json": 1}
    if after:
        params["after"] = after
    rows, seen = [], set()
    cursor = after
    while len(rows) < target:
        params["after"] = cursor
        response = requests.get(
            f"{BASE}/r/{subreddit}/search.json",
            params=params, headers=headers, timeout=25,
        )
        if response.status_code in (403, 429):
            raise RuntimeError(f"Reddit public endpoint returned {response.status_code}; collection stopped respectfully.")
        response.raise_for_status()
        payload = response.json().get("data", {})
        children = payload.get("children", [])
        if not children:
            break
        for child in children:
            post = child.get("data", {})
            post_id = post.get("id")
            body = (post.get("selftext") or post.get("title") or "").strip()
            if not post_id or not body or post_id in seen:
                continue
            seen.add(post_id)
            permalink = post.get("permalink", "")
            rows.append({
                "id": f"reddit-{post_id}",
                "source": "reddit",
                "source_type": "post",
                "source_url": f"{BASE}{permalink}" if permalink else "",
                "published_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(post.get("created_utc", 0))),
                "title": (post.get("title") or "")[:500],
                "text": body[:12000],
                "rating": None,
                "language": "unknown",
                "metadata": {
                    "subreddit": subreddit,
                    "score": post.get("score"),
                    "num_comments": post.get("num_comments"),
                    "query": query,
                },
            })
            if len(rows) >= target:
                break
        next_cursor = payload.get("after")
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
        time.sleep(max(1.0, pause_seconds))
    return rows
