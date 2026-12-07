"""Token i adres podglądu. Token leży w wolumenie kwalifikacji, bo znają go oba procesy."""

import os
import secrets
from pathlib import Path

from core.db import qualification_home

TOKEN_FILE_NAME = "preview_token"
DEFAULT_HOST_PORT = "57321"
DEFAULT_CONTAINER_PORT = "5000"
TOKEN_BYTE_COUNT = 24
CV_PREVIEW_PATH = "cv/preview"


def _token_path() -> Path:
    return qualification_home() / TOKEN_FILE_NAME


def preview_token() -> str:
    """Czyta token z wolumenu albo tworzy go raz i zapisuje z prawami 0600."""
    token_path = _token_path()
    if token_path.is_file():
        token = token_path.read_text(encoding="utf-8").strip()
        if token:
            return token

    token_path.parent.mkdir(parents=True, exist_ok=True)
    token = secrets.token_urlsafe(TOKEN_BYTE_COUNT)
    token_path.write_text(token, encoding="utf-8")
    token_path.chmod(0o600)
    return token


def host_port() -> str:
    return os.environ.get("RESUAI_HOST_PORT", DEFAULT_HOST_PORT)


def preview_url(application_id: str) -> str:
    """Adres dla człowieka i agenta: port wystawiony na hoście."""
    return f"http://127.0.0.1:{host_port()}/cv/{application_id}?t={preview_token()}"


def container_port() -> str:
    """Port nasłuchu wewnątrz kontenera. Renderer łączy się z loopbackiem kontenera, nie hosta."""
    return os.environ.get("RESUAI_PORT", DEFAULT_CONTAINER_PORT)


def internal_preview_url(application_id: str) -> str:
    return f"http://127.0.0.1:{container_port()}/cv/{application_id}?t={preview_token()}"


def cv_preview_url() -> str:
    """Adres podglądu CV bez aplikacji: dane osobowe plus atrapa treści agenta."""
    return f"http://127.0.0.1:{container_port()}/{CV_PREVIEW_PATH}?t={preview_token()}"


def is_valid_preview_token(given_token: str) -> bool:
    if not given_token:
        return False
    return secrets.compare_digest(given_token, preview_token())
