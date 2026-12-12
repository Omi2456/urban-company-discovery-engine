from uc_discovery.collectors.apple import collect as collect_apple
from uc_discovery.collectors.reddit import collect as collect_reddit


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text="", headers=None):
        self.status_code = status_code
        self._payload = payload
        self.text = text
        self.headers = headers or {}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append(url)
        return self.responses.pop(0)

    def post(self, url, **kwargs):
        self.calls.append(url)
        return self.responses.pop(0)


def test_apple_json_feed_skips_app_metadata_and_extracts_reviews():
    payload = {"feed": {"entry": [
        {"id": {"label": "https://itunes.apple.com/review/APP"},
         "title": {"label": "App metadata"}, "content": {"label": "metadata"}},
        {"id": {"label": "https://itunes.apple.com/review/12345"},
         "title": {"label": "AC repair"}, "content": {"label": "Technician arrived on time"},
         "im:rating": {"label": "5"}, "updated": {"label": "2026-12-01T10:00:00-07:00"}}
    ]}}
    session = FakeSession([FakeResponse(payload=payload)])
    rows = collect_apple("1032480595", session=session, pause_seconds=0)
    assert len(rows) == 1
    assert rows[0]["id"] == "appstore-12345"
    assert rows[0]["rating"] == 5
    assert rows[0]["source"] == "apple_app_store"
    assert rows[0]["source_url"] == "https://itunes.apple.com/review/12345"
    assert "author" not in rows[0]


def test_apple_retries_alternate_feed_spelling_when_first_page_empty():
    empty = {"feed": {}}
    payload = {"feed": {"entry": [{
        "id": {"label": "https://itunes.apple.com/review/67890"},
        "title": {"label": "Cleaning"}, "content": {"label": "Good service"},
        "im:rating": {"label": "4"}, "updated": {"label": "2026-12-02"}
    }]}}
    session = FakeSession([FakeResponse(payload=empty), FakeResponse(payload=payload)])
    rows = collect_apple("1032480595", session=session, pause_seconds=0)
    assert len(rows) == 1
    assert len(session.calls) == 2


def test_reddit_oauth_extracts_public_post_without_author():
    payload = {"data": {"children": [{
        "data": {
            "id": "abc123",
            "title": "Urban Company AC service",
            "selftext": "Technician arrived late",
            "permalink": "/r/mumbai/comments/abc123/example/",
            "created_utc": 1796120000,
            "score": 12,
            "num_comments": 4,
        }
    }]}}
    session = FakeSession([FakeResponse(payload=payload)])
    rows = collect_reddit("mumbai", '"Urban Company"', session=session,
                          access_token="test-token", pause_seconds=0)
    assert len(rows) == 1
    assert rows[0]["source"] == "reddit"
    assert rows[0]["source_type"] == "post"
    assert "author" not in rows[0]
    assert rows[0]["metadata"]["collection_method"] == "reddit_oauth_data_api"
    assert rows[0]["source_url"].endswith("/abc123/example/")


def test_reddit_requires_approved_oauth_credentials():
    session = FakeSession([])
    try:
        collect_reddit("mumbai", '"Urban Company"', session=session,
                       client_id="", client_secret="", refresh_token="")
    except RuntimeError as exc:
        assert "already-approved Reddit Data API app" in str(exc)
    else:
        raise AssertionError("Expected missing Reddit OAuth credentials to stop collection")



def test_reddit_refreshes_oauth_token_without_logging_credentials():
    token = FakeResponse(payload={"access_token": "short-lived-access-token"})
    payload = {"data": {"children": [{
        "data": {"id": "xyz789", "title": "UC cleaning discussion",
                 "selftext": "Service was useful", "permalink": "/r/india/comments/xyz789/x/",
                 "created_utc": 1796120000}
    }]}}
    session = FakeSession([token, FakeResponse(payload=payload)])
    rows = collect_reddit("india", '"Urban Company"', session=session,
                          client_id="client-id", client_secret="client-secret",
                          refresh_token="refresh-token", pause_seconds=0)
    assert len(rows) == 1
    assert session.calls[0] == "https://www.reddit.com/api/v1/access_token"
    assert session.calls[1].startswith("https://oauth.reddit.com/")


def test_playstore_collector_uses_requested_sort(monkeypatch):
    from google_play_scraper import Sort
    from uc_discovery.collectors import playstore

    observed = []
    def fake_reviews(*args, **kwargs):
        observed.append(kwargs["sort"])
        return [], None

    monkeypatch.setattr(playstore, "reviews", fake_reviews)
    playstore.collect("com.example.app", count=1, lang="en", sort="relevant")
    playstore.collect("com.example.app", count=1, lang="en", sort="newest")
    assert observed == [Sort.MOST_RELEVANT, Sort.NEWEST]
