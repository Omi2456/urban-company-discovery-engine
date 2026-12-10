"""Collector for Apple's public customer-review RSS feed.

The feed is limited (up to 10 pages per storefront) and may intermittently
return an empty cached page. Try JSON first, then XML, with cache-busting and
alternate URL ordering. No author names are retained.
"""
import json
import time
import xml.etree.ElementTree as ET
from urllib.parse import urlencode, urlparse

import requests


def _urls(country: str, app_id: str, page: int):
    base = f"https://itunes.apple.com/{country}/rss/customerreviews"
    paths = [
        f"{base}/page={page}/id={app_id}/sortby=mostrecent/json",
        f"{base}/id={app_id}/page={page}/sortby=mostrecent/json",
        f"{base}/page={page}/id={app_id}/sortby=mostrecent/xml",
        f"{base}/id={app_id}/page={page}/sortby=mostrecent/xml",
    ]
    stamp = str(int(time.time()))
    return [f"{url}?{urlencode({'cache_bust': stamp})}" for url in paths]


def _json_entries(payload):
    feed = payload.get("feed", {}) if isinstance(payload, dict) else {}
    entries = feed.get("entry", [])
    if isinstance(entries, dict):
        entries = [entries]
    return entries or []


def _label(entry, key):
    value = entry.get(key, {})
    if isinstance(value, dict):
        return value.get("label", "")
    return ""


def _review_source_url(entry, fallback: str) -> str:
    """Preserve Apple's supplied review URL when the feed provides one.

    Do not synthesize a review permalink from the numeric identifier: older
    feed variants sometimes expose an ID without an item URL.
    """
    links = entry.get("link", [])
    if isinstance(links, dict):
        links = [links]
    link_urls = [
        str(item.get("attributes", {}).get("href", ""))
        for item in links if isinstance(item, dict)
    ]
    candidates = [*link_urls, _label(entry, "id")]
    for candidate in candidates:
        if not candidate:
            continue
        parsed = urlparse(candidate)
        if parsed.scheme == "https" and parsed.hostname in {"itunes.apple.com", "apps.apple.com"}:
            return candidate
    return fallback


def _parse_json(payload, app_id, page):
    out = []
    for entry in _json_entries(payload):
        rating = _label(entry, "im:rating")
        title = _label(entry, "title")
        content = _label(entry, "content")
        review_id = _label(entry, "id")
        updated = _label(entry, "updated")
        if not content.strip() or not rating.isdigit() or not review_id:
            continue
        rid = review_id.rstrip("/").split("/")[-1]
        listing_url = f"https://apps.apple.com/app/id{app_id}"
        out.append({
            "id": "appstore-" + rid,
            "source": "apple_app_store",
            "source_type": "app_review",
            "source_url": _review_source_url(entry, listing_url),
            "published_at": updated or None,
            "title": title[:500],
            "text": content[:12000],
            "rating": int(rating),
            "language": "unknown",
            "metadata": {"app_id": app_id, "feed_page": page},
        })
    return out


def _parse_xml(text, app_id, page):
    root = ET.fromstring(text)
    ns = {"im": "http://itunes.apple.com/rss"}
    out = []
    for entry in root.findall("entry"):
        rating = entry.find("im:rating", ns)
        content = entry.findtext("content", "")
        review_id = entry.findtext("id", "")
        if rating is None or not (rating.text or "").isdigit() or not content.strip() or not review_id:
            continue
        rid = review_id.rstrip("/").split("/")[-1]
        link = entry.find("link")
        candidates = [link.get("href", "") if link is not None else "", review_id]
        source_url = f"https://apps.apple.com/app/id{app_id}"
        for candidate in candidates:
            parsed = urlparse(candidate)
            if parsed.scheme == "https" and parsed.hostname in {"itunes.apple.com", "apps.apple.com"}:
                source_url = candidate
                break
        out.append({
            "id": "appstore-" + rid,
            "source": "apple_app_store",
            "source_type": "app_review",
            "source_url": source_url,
            "published_at": entry.findtext("updated", "") or None,
            "title": (entry.findtext("title", "") or "")[:500],
            "text": content[:12000],
            "rating": int(rating.text),
            "language": "unknown",
            "metadata": {"app_id": app_id, "feed_page": page},
        })
    return out


def collect(app_id: str, country: str = "in", page: int = 1,
            pause_seconds: float = 1.0, session=None) -> list[dict]:
    """Fetch one public RSS page; empty feeds are reported as empty, not errors."""
    client = session or requests
    headers = {"User-Agent": "UC-Discovery-Research/1.0 (public product research)",
               "Accept": "application/json, application/xml, text/xml"}
    last_error = None
    for url in _urls(country, app_id, page):
        try:
            response = client.get(url, timeout=25, headers=headers)
            if response.status_code in (403, 429):
                raise RuntimeError(f"Apple public feed rate-limited or blocked ({response.status_code}).")
            response.raise_for_status()
            if url.endswith("/json") or "/json?" in url:
                try:
                    rows = _parse_json(response.json(), app_id, page)
                except (ValueError, json.JSONDecodeError):
                    rows = []
            else:
                rows = _parse_xml(response.text, app_id, page)
            if rows:
                return rows
        except RuntimeError:
            raise
        except (requests.RequestException, ET.ParseError, ValueError) as exc:
            last_error = exc
        time.sleep(max(0.0, pause_seconds))
    if last_error:
        raise RuntimeError(f"Apple RSS page {page} could not be parsed/fetched: {last_error}") from last_error
    return []
