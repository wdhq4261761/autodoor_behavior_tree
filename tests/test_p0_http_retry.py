import requests

from bt_adapters.config import AdapterConfig
from bt_adapters.http_adapter import HTTPAdapter


class _Session:
    def __init__(self):
        self.calls = []

    def request(self, **kwargs):
        self.calls.append(kwargs["method"])
        raise requests.ConnectionError("connection lost")


def test_post_is_not_replayed():
    adapter = HTTPAdapter(AdapterConfig(max_retries=3, retry_backoff_ms=1))
    adapter._session = _Session()

    try:
        adapter.call("POST", "http://example.invalid", body={"a": 1})
    except requests.ConnectionError:
        pass

    assert adapter._session.calls == ["POST"]


def test_get_is_replayed():
    adapter = HTTPAdapter(AdapterConfig(max_retries=2, retry_backoff_ms=1))
    adapter._session = _Session()

    try:
        adapter.call("GET", "http://example.invalid")
    except requests.ConnectionError:
        pass

    assert adapter._session.calls == ["GET", "GET", "GET"]
