from types import SimpleNamespace

import checker


def fake_get(status):
    def get(url, timeout):
        return SimpleNamespace(status_code=status)

    return get


def test_probe_200_is_up(monkeypatch):
    monkeypatch.setattr(checker.httpx, "get", fake_get(200))
    is_up, elapsed_ms, message = checker.probe("http://x.com")
    assert is_up is True


def test_probe_500_is_down(monkeypatch):
    monkeypatch.setattr(checker.httpx, "get", fake_get(500))
    is_up, elapsed_ms, message = checker.probe("http://x.com")
    assert is_up is False


def test_probe_404_is_up(monkeypatch):
    monkeypatch.setattr(checker.httpx, "get", fake_get(404))
    is_up, elapsed_ms, message = checker.probe("http://x.com")
    assert is_up is True
