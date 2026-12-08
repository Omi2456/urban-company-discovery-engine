"""Authorized Reddit Data API collector.

Reddit discontinued public RSS feeds in November 2026 and restricts unauthenticated
JSON access. This collector uses OAuth only when an already-authorized app's
client ID, client secret, and refresh token are provided. It never uses browser
cookies, account passwords, proxies, or access-control bypasses.
"""
import os
import time
import requests

OAUTH_URL = "https://www.reddit.com/api/v1/access_token"
API_BASE = "https://oauth.reddit.com"


def _oauth_token(client, client_id, client_secret, refresh_token, user_agent):
    if not (client_id and client_secret and refresh_token):
        raise RuntimeError(
            "Reddit collection requires an already-approved Reddit Data API app "
            "and REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_REFRESH_TOKEN. "
            "Unauthenticated JSON and public RSS are no longer supported."
        )
    response = client.post(
        OAUTH_URL,
        auth=(client_id, client_secret),
        data={"grant_type": "refresh_token", "refresh_token": refresh_token},
        headers={"User-Agent": user_agent},
        timeout=25,
    )
    if response.status_code in (401, 403, 429):
        raise RuntimeError(f"Reddit OAuth token request denied or rate-limited ({response.status_code}).")
    response.raise_for_status()
    token = response.json().get("access_token")
    if not token:
        raise RuntimeError("Reddit OAuth response did not contain an access token.")
    return token


def collect(subreddit: str, query: str, limit: int = 100, sort: str = "new",
            pause_seconds: float = 2.0, session=None, access_token: str | None = None,
            client_id: str | None = None, client_secret: str | None = None,
            refresh_token: str | None = None) -> list[dict]:
    """Collect public posts through an already-authorized OAuth Data API app."""
    target = max(1, min(int(limit), 100))
    client = session or requests
    user_agent = os.getenv("REDDIT_USER_AGENT", "UCDiscoveryEngine/1.0 (public product research)")
    token = access_token or _oauth_token(
        client,
        client_id or os.getenv("REDDIT_CLIENT_ID", ""),
        client_secret or os.getenv("REDDIT_CLIENT_SECRET", ""),
        refresh_token or os.getenv("REDDIT_REFRESH_TOKEN", ""),
        user_agent,
    )
    headers = {"Authorization": f"Bearer {token}", "User-Agent": user_agent}
    params = {"q": query, "restrict_sr": "1", "sort": sort, "t": "all",
              "limit": target, "raw_json": 1}
    response = client.get(
        f"{API_BASE}/r/{subreddit}/search",
        params=params, headers=headers, timeout=30,
    )
    if response.status_code in (401, 403, 429):
        raise RuntimeError(
            f"Reddit OAuth search denied or rate-limited ({response.status_code}); "
            "collection stopped without attempting unauthenticated access."
        )
    response.raise_for_status()
    payload = response.json().get("data", {})
    children = payload.get("children", [])
    rows, seen = [], set()
    for child in children:
        post = child.get("data", {})
        post_id = post.get("id")
        body = (post.get("selftext") or post.get("title") or "").strip()
        if not post_id or not body or post_id in seen:
            continue
        seen.add(post_id)
        permalink = post.get("permalink", "")
        created = post.get("created_utc")
        rows.append({
            "id": f"reddit-{post_id}",
            "source": "reddit",
            "source_type": "post",
            "source_url": f"https://www.reddit.com{permalink}" if permalink else "https://www.reddit.com/",
            "published_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(created)) if created else None,
            "title": (post.get("title") or "")[:500],
            "text": body[:12000],
            "rating": None,
            "language": "unknown",
            "metadata": {
                "subreddit": subreddit,
                "score": post.get("score"),
                "num_comments": post.get("num_comments"),
                "query": query,
                "collection_method": "reddit_oauth_data_api",
            },
        })
        if len(rows) >= target:
            break
    time.sleep(max(0.0, pause_seconds))
    return rows
