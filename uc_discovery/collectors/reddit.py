"""Public Reddit RSS search collector.

Unauthenticated Reddit .json endpoints were deprecated/blocked in 2026.
This collector uses public RSS only, paces requests conservatively, and never
uses cookies, account sessions, CAPTCHA bypasses, or private data.
"""
import email.utils
import time
import xml.etree.ElementTree as ET
from urllib.parse import urlencode

import requests

BASE = "https://www.reddit.com"
ATOM = "{http://www.w3.org/2005/Atom}"


def _retry_delay(response, fallback=60.0):
    value = response.headers.get("Retry-After", "")
    if value:
        try:
            return max(1.0, float(value))
        except ValueError:
            try:
                parsed = email.utils.parsedate_to_datetime(value)
                return max(1.0, parsed.timestamp() - time.time())
            except (TypeError, ValueError, OverflowError):
                pass
    return fallback


def collect(subreddit: str, query: str, limit: int = 100, sort: str = "new",
            pause_seconds: float = 60.0, session=None) -> list[dict]:
    """Collect public RSS search results; Reddit may return fewer than requested."""
    target = max(1, min(int(limit), 100))
    client = session or requests
    params = urlencode({"q": query, "restrict_sr": "1", "sort": sort, "t": "all"})
    url = f"{BASE}/r/{subreddit}/search.rss?{params}"
    headers = {
        "User-Agent": "UC-Discovery-Research/1.0 (public product research; contact: research@example.invalid)",
        "Accept": "application/atom+xml, application/rss+xml, application/xml, text/xml",
    }
    response = client.get(url, headers=headers, timeout=30)
    if response.status_code in (403, 429):
        delay = _retry_delay(response)
        raise RuntimeError(
            f"Reddit public RSS returned {response.status_code}; collection stopped respectfully. "
            f"Retry after approximately {int(delay)} seconds."
        )
    response.raise_for_status()
    try:
        root = ET.fromstring(response.text)
    except ET.ParseError as exc:
        raise RuntimeError("Reddit RSS response was not valid XML.") from exc

    entries = root.findall(f"{ATOM}entry")
    if not entries:
        entries = root.findall(".//item")
    rows, seen = [], set()
    for entry in entries:
        title = (entry.findtext(f"{ATOM}title") or entry.findtext("title") or "").strip()
        summary = (entry.findtext(f"{ATOM}content") or entry.findtext(f"{ATOM}summary")
                   or entry.findtext("description") or "").strip()
        link_node = entry.find(f"{ATOM}link")
        link = (link_node.attrib.get("href", "") if link_node is not None
                else entry.findtext("link", ""))
        raw_id = (entry.findtext(f"{ATOM}id") or entry.findtext("guid") or link).strip()
        post_id = raw_id.rstrip("/").split("/")[-1]
        text = (title + ("\n" + summary if summary else "")).strip()
        if not post_id or not text or post_id in seen:
            continue
        seen.add(post_id)
        published = (entry.findtext(f"{ATOM}updated") or entry.findtext(f"{ATOM}published")
                     or entry.findtext("pubDate") or None)
        rows.append({
            "id": f"reddit-{post_id}",
            "source": "reddit",
            "source_type": "post",
            "source_url": link or (f"{BASE}/r/{subreddit}/"),
            "published_at": published,
            "title": title[:500],
            "text": text[:12000],
            "rating": None,
            "language": "unknown",
            "metadata": {"subreddit": subreddit, "query": query, "collection_method": "public_rss"},
        })
        if len(rows) >= target:
            break
    time.sleep(max(0.0, pause_seconds))
    return rows
