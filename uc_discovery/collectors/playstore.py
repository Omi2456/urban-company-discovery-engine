import time
from uuid import uuid4
from google_play_scraper import Sort, reviews


def collect(
    app_id: str,
    country: str = "in",
    count: int = 5000,
    lang: str = "en",
    page_size: int = 200,
    pause_seconds: float = 0.35,
    sort: str = "newest",
) -> list[dict]:
    """Paginate public Play Store reviews using continuation tokens.

    The upstream library/source may return fewer records or stop pagination.
    Usernames are deliberately not retained.
    """
    target = max(1, min(int(count), 20000))
    sort_options = {"newest": Sort.NEWEST, "relevant": Sort.MOST_RELEVANT}
    if sort not in sort_options:
        raise ValueError(f"Unsupported Play Store sort '{sort}'. Use newest or relevant.")
    selected_sort = sort_options[sort]
    page_size = max(1, min(int(page_size), 200))
    token = None
    seen = set()
    out = []
    while len(out) < target:
        batch, next_token = reviews(
            app_id,
            lang=lang,
            country=country,
            sort=selected_sort,
            count=min(page_size, target - len(out)),
            continuation_token=token,
        )
        if not batch:
            break
        for item in batch:
            body = (item.get("content") or "").strip()
            review_id = str(item.get("reviewId") or "")
            if not body:
                continue
            key = review_id or (body, item.get("at"))
            if key in seen:
                continue
            seen.add(key)
            at = item.get("at")
            out.append({
                "id": "gplay-" + (review_id or str(uuid4())),
                "source": "google_play",
                "source_type": "app_review",
                "source_url": f"https://play.google.com/store/apps/details?id={app_id}" + (f"&reviewId={review_id}" if review_id else ""),
                "published_at": at.isoformat() if at else None,
                "title": "",
                "text": body,
                "rating": item.get("score"),
                "language": lang,
                "metadata": {
                    "app_id": app_id,
                    "thumbs_up": item.get("thumbsUpCount"),
                    "app_version": item.get("reviewCreatedVersion"),
                    "sort": sort,
                },
            })
        if not next_token or next_token == token or len(batch) < 1:
            break
        token = next_token
        time.sleep(max(0, pause_seconds))
    return out
