from datetime import datetime, timezone
from uuid import uuid4

def collect(app_id: str, country: str = "in", count: int = 100, lang: str = "en") -> list[dict]:
    """Fetch a bounded page of public Play Store reviews. Install the collectors extra first."""
    try:
        from google_play_scraper import Sort, reviews
    except ImportError as exc:
        raise RuntimeError('Install with: pip install -e ".[collectors]"') from exc
    rows, _ = reviews(app_id, lang=lang, country=country, sort=Sort.NEWEST, count=min(max(count,1),200))
    out = []
    for r in rows:
        body = (r.get("content") or "").strip()
        if not body: continue
        review_id = str(r.get("reviewId") or uuid4())
        at = r.get("at")
        out.append({
          "id": "gplay-" + review_id,
          "source":"google_play",
          "source_type":"app_review",
          "source_url":f"https://play.google.com/store/apps/details?id={app_id}&reviewId={review_id}",
          "published_at":at.isoformat() if at else None,
          "title":"",
          "text":body,
          "rating":r.get("score"),
          "language":lang,
          "metadata":{"app_id":app_id,"thumbs_up":r.get("thumbsUpCount"),"app_version":r.get("reviewCreatedVersion")}
        })
    return out
