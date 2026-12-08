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


def test_reddit_rss_extracts_public_post_without_author():
    xml = """<?xml version="1.0"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <id>t3_abc123</id>
        <title>Urban Company AC service</title>
        <content type="html">Technician arrived &amp;lt;b&amp;gt;late&amp;lt;/b&amp;gt;</content>
        <link href="https://www.reddit.com/r/mumbai/comments/abc123/example/"/>
        <updated>2026-12-01T10:00:00+00:00</updated>
      </entry>
    </feed>"""
    session = FakeSession([FakeResponse(text=xml)])
    rows = collect_reddit("mumbai", '"Urban Company"', session=session, pause_seconds=0)
    assert len(rows) == 1
    assert rows[0]["source"] == "reddit"
    assert rows[0]["source_type"] == "post"
    assert "author" not in rows[0]
    assert "Technician arrived" in rows[0]["text"]


def test_reddit_stops_when_public_rss_is_rate_limited():
    session = FakeSession([FakeResponse(status_code=429, headers={"Retry-After": "60"})])
    try:
        collect_reddit("mumbai", '"Urban Company"', session=session, pause_seconds=0)
    except RuntimeError as exc:
        assert "stopped respectfully" in str(exc)
    else:
        raise AssertionError("Expected Reddit rate-limit to stop collection")
