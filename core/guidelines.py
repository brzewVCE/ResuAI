"""Wytyczne stylu: reguły, które agent czyta przed układaniem CV."""

from pathlib import Path

from core.errors import InvalidLanguageError

GUIDE_DIR = Path(__file__).parent / "writing_guidelines"
LANGUAGE_LIST = ("pl", "en")


def load_writing_guidelines(language: str) -> str:
    """Zwraca treść pliku reguł dla języka."""
    if language not in LANGUAGE_LIST:
        raise InvalidLanguageError(language)
    return (GUIDE_DIR / f"{language}.md").read_text(encoding="utf-8")
