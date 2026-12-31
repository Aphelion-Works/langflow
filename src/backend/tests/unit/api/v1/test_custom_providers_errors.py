from __future__ import annotations

from langflow.api.v1.custom_providers import _error_detail, _http_error


def test_error_detail_prefers_error_key():
    assert _error_detail({"ok": False, "error": "Wheel build failed."}) == "Wheel build failed."


def test_error_detail_falls_back_to_message():
    assert _error_detail({"message": "Saved."}) == "Saved."


def test_http_error_exposes_detail():
    exc = _http_error({"ok": False, "error": "Registry is empty."})
    assert exc.detail == "Registry is empty."
