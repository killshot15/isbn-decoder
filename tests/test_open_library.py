import json
from unittest.mock import patch

from open_library import fetch_open_library


def test_fetch_open_library_parses_minimal_payload():
    payload = {
        "ISBN:9780306406157": {
            "title": "Example",
            "authors": [{"name": "A. Author"}],
            "publish_date": "2000",
            "cover": {"medium": "https://example.com/cover.jpg"},
            "url": "https://openlibrary.org/books/OL1M",
        }
    }
    raw = json.dumps(payload).encode()

    class FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return raw

    with patch("open_library.urllib.request.urlopen", return_value=FakeResp()):
        out = fetch_open_library("9780306406157")

    assert out["title"] == "Example"
    assert out["authors"] == ["A. Author"]
    assert out["publish_date"] == "2000"
    assert out["cover_url"] == "https://example.com/cover.jpg"
    assert out["url"] == "https://openlibrary.org/books/OL1M"


def test_fetch_open_library_returns_none_on_network_error():
    import urllib.error

    with patch(
        "open_library.urllib.request.urlopen",
        side_effect=urllib.error.URLError("offline"),
    ):
        assert fetch_open_library("9780306406157") is None
