"""Wytyczne stylu: jeden tekst, który agent czyta przed układaniem CV.

Trzymany w `resuai.db`, wpisywany w konsoli jako zwykłe pole tekstowe. Jeden dla `pl` i `en` —
język CV wynika z draftu, nie z wytycznych.
"""

import hashlib
from contextlib import closing
from datetime import UTC, datetime

from core.db import connect_qualification
from core.errors import InvalidLanguageError, MissingGuidelinesError

LANGUAGE_LIST = ("pl", "en")
TEXT_KIND = "text"
LEGACY_KIND_LIST = ("style", "context")

DEFAULT_TEXT = """Wklej tu swoje informacje: jak chcesz pisać CV, co podkreślać, czego unikać.

Agent czyta ten tekst przed układaniem CV. Treść bierze wyłącznie z faktów zwróconych przez
`load_qualification_catalog()` i z oferty, którą otworzył sam — ten tekst opisuje styl i kontekst,
nie jest źródłem nowych faktów.

- Każdy punkt zaczyna się od czasownika w czasie przeszłym i mówi o osiągnięciu.
- Liczby tylko z treści faktu: nie zaokrąglasz, nie uśredniasz, nie wymyślasz.
- Jeden punkt to jedno zdanie, najwyżej dwie linie.
- 2–6 punktów na rolę, zgodnie z limitem z `docs/system/mcp-contract.md`.
- Tytuł prezentowany wynika z faktów roli; żadnych tytułów regulowanych ustawowo.
- Piszesz w języku z draftu: `pl` albo `en`, bez mieszania języków w jednym dokumencie.
"""


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _text_by_kind_dict() -> dict[str, str]:
    with closing(connect_qualification()) as connection:
        return {
            row["guidelines_kind"]: row["text"]
            for row in connection.execute("SELECT guidelines_kind, text FROM writing_guidelines")
        }


def guidelines_hash_text(text: str) -> str:
    """Odcisk treści wytycznych: rewizja CV wie, według jakich reguł powstała."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def guidelines_hash_or_empty() -> str:
    text = _text_by_kind_dict().get(TEXT_KIND, "")
    return guidelines_hash_text(text) if text.strip() else ""


def ensure_guidelines() -> None:
    """Pustą tabelę wypełnia tekstem startowym. Istniejącej treści nigdy nie nadpisuje."""
    with closing(connect_qualification()) as connection, connection:
        text_by_kind_dict = {
            row["guidelines_kind"]: row["text"]
            for row in connection.execute("SELECT guidelines_kind, text FROM writing_guidelines")
        }
        if text_by_kind_dict.get(TEXT_KIND, "").strip():
            return

        legacy_text = "\n\n".join(
            text_by_kind_dict[kind].strip() for kind in LEGACY_KIND_LIST if text_by_kind_dict.get(kind, "").strip()
        )
        connection.execute(
            "INSERT INTO writing_guidelines (guidelines_kind, text, updated_at) VALUES (?, ?, ?)"
            " ON CONFLICT (guidelines_kind) DO UPDATE SET text = excluded.text, updated_at = excluded.updated_at",
            (TEXT_KIND, legacy_text or DEFAULT_TEXT, _now()),
        )


def load_writing_guidelines(language: str) -> dict:
    """Tekst wytycznych dla agenta. Pusty tekst to twardy błąd, nie cicha wolność."""
    if language not in LANGUAGE_LIST:
        raise InvalidLanguageError(language)

    text = _text_by_kind_dict().get(TEXT_KIND, "")
    if not text.strip():
        raise MissingGuidelinesError(TEXT_KIND)

    return {"guidelines": text, "guidelines_hash": guidelines_hash_text(text)}


def load_guidelines_for_console() -> dict:
    """To samo, co czyta agent, plus znacznik ostatniej zmiany dla edytora."""
    with closing(connect_qualification()) as connection:
        row = connection.execute(
            "SELECT text, updated_at FROM writing_guidelines WHERE guidelines_kind = ?", (TEXT_KIND,)
        ).fetchone()

    return {
        "text": row["text"] if row else "",
        "updated_at": row["updated_at"] if row else None,
    }


def save_writing_guidelines(text) -> None:
    """Zapisuje tekst. Pusty zostawia agenta bez reguł, więc jest błędem."""
    if not isinstance(text, str) or not text.strip():
        raise MissingGuidelinesError(TEXT_KIND)

    with closing(connect_qualification()) as connection, connection:
        connection.execute(
            "INSERT INTO writing_guidelines (guidelines_kind, text, updated_at) VALUES (?, ?, ?)"
            " ON CONFLICT (guidelines_kind) DO UPDATE SET text = excluded.text,"
            " updated_at = excluded.updated_at",
            (TEXT_KIND, text, _now()),
        )
