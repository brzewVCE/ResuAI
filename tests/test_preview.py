"""Token podglądu: jeden na procesy, trzymany w wolumenie kwalifikacji, nie w MCP."""

import os
import stat

from core.db import qualification_home
from core.preview import is_valid_preview_token, preview_token, preview_url


def _token_path():
    return qualification_home() / "preview_token"


def test_token_is_created_once_and_reused(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path))

    first = preview_token()
    second = preview_token()

    assert first == second
    assert len(first) >= 24
    assert _token_path().read_text(encoding="utf-8").strip() == first


def test_token_file_is_readable_only_by_owner(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path))
    preview_token()

    mode = stat.S_IMODE(os.stat(_token_path()).st_mode)
    assert mode == 0o600


def test_preview_url_uses_host_port_and_application_id(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path))
    monkeypatch.setenv("RESUAI_HOST_PORT", "8080")

    url = preview_url("0193f2d0-0000-7000-8000-000000000000")

    assert url.startswith("http://127.0.0.1:8080/cv/0193f2d0-0000-7000-8000-000000000000?t=")
    assert preview_token() in url


def test_token_comparison_rejects_other_values(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path))

    assert is_valid_preview_token(preview_token()) is True
    assert is_valid_preview_token("nieprawidlowy") is False
    assert is_valid_preview_token("") is False


def test_internal_preview_url_uses_container_port(monkeypatch):
    from core.preview import internal_preview_url

    monkeypatch.setenv("RESUAI_PORT", "5000")
    monkeypatch.setenv("RESUAI_HOST_PORT", "57321")

    assert "127.0.0.1:5000/cv/" in internal_preview_url("abc")
