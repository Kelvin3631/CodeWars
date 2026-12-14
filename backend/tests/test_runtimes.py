"""Runner routing: local when installed, remote when configured, otherwise unavailable."""
import types

import pytest

from app.services import code_execution as ce


@pytest.fixture
def settings(monkeypatch):
    s = types.SimpleNamespace(executor="auto", judge0_url="", judge0_auth_token="",
                              judge0_rapidapi_key="", judge0_rapidapi_host="h")
    monkeypatch.setattr(ce, "get_settings", lambda: s)
    return s


def _local(monkeypatch, installed):
    monkeypatch.setattr("app.services.local_runner.local_available", lambda rt: rt in installed)


def test_local_when_installed(settings, monkeypatch):
    _local(monkeypatch, {"python"})
    assert ce.route_for("python") == "local"


def test_unavailable_without_toolchain_or_remote(settings, monkeypatch):
    _local(monkeypatch, set())
    assert ce.route_for("java") is None
    with pytest.raises(ce.RuntimeUnavailable):
        ce.execute("java", "class Main{}")


def test_remote_fallback_when_configured(settings, monkeypatch):
    _local(monkeypatch, set())
    settings.judge0_url = "https://judge0.example"
    assert ce.route_for("java") == "remote"


def test_availability_lists_all_languages(settings, monkeypatch):
    _local(monkeypatch, {"python"})
    a = ce.availability()
    assert a["python"] == {"available": True, "via": "local"}
    assert a["java"]["available"] is False
