import httpx
import pytest

from src.services.env_service import get_latest_environment


class FakeResponse:
    def __init__(self, status_code: int, json_data: dict):
        self.status_code = status_code
        self._json = json_data

    def raise_for_status(self):
        if not (200 <= self.status_code < 300):
            raise httpx.HTTPStatusError("error", request=None, response=None)

    def json(self):
        return self._json


def test_get_latest_environment_retries_and_returns(monkeypatch):
    calls = {"count": 0}

    def fake_get(url, params=None):
        calls["count"] += 1
        # fail first two times, succeed on third
        if calls["count"] < 3:
            raise httpx.RequestError("connection error")
        return FakeResponse(200, {"ts": "2025-10-31T00:00:00Z", "aqi": 75})

    # Create a proper context manager mock
    class MockClient:
        def __init__(self, timeout):
            self.timeout = timeout
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc_val, exc_tb):
            pass
        def get(self, url, params=None):
            return fake_get(url, params)

    monkeypatch.setattr(httpx, "Client", MockClient)

    res = get_latest_environment("test-location", provider_url="https://mock")
    assert res is not None
    assert res["aqi"] == 75
    assert calls["count"] == 3


def test_get_latest_environment_all_fail(monkeypatch):
    def fake_get(url, params=None):
        raise httpx.RequestError("always fail")

    # Create a proper context manager mock
    class MockClient:
        def __init__(self, timeout):
            self.timeout = timeout
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc_val, exc_tb):
            pass
        def get(self, url, params=None):
            return fake_get(url, params)

    monkeypatch.setattr(httpx, "Client", MockClient)

    res = get_latest_environment("test-location", provider_url="https://mock")
    assert res is None
