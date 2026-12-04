"""Wytyczne stylu i notatki kontekstowe: tekst, który agent czyta przed układaniem CV.

Jedno źródło prawdy: tabela `writing_guidelines` w `resuai.db`. Tekst jest wspólny dla `pl` i `en` —
język CV wynika z draftu, nie z wytycznych.
"""

import hashlib
from contextlib import closing
from datetime import UTC, datetime

from core.db import connect_qualification
from core.errors import InvalidLanguageError, MissingGuidelinesError

LANGUAGE_LIST = ("pl", "en")
STYLE_KIND = "style"
CONTEXT_KIND = "context"

DEFAULT_STYLE_TEXT = """# Wytyczne stylu CV

Te reguły czytasz przed układaniem CV. Opisują styl, nie treść: treść bierze się wyłącznie z faktów
zwróconych przez `load_qualification_catalog()` i z oferty, którą otworzyłeś sam. Piszesz w języku
z draftu — reguły są wspólne dla `pl` i `en`.

## Bullet

- Każdy punkt zaczyna się od czasownika w czasie przeszłym.
- Punkt mówi o osiągnięciu, nie o obowiązku.
- Liczby podajesz tylko wtedy, gdy są w treści faktu. Nie zaokrąglasz, nie uśredniasz, nie wymyślasz.
- Jeden punkt to jedno zdanie, najwyżej dwie linie.
- Dobór i kolejność faktów dopasowujesz do oferty. Nie przepisujesz wymagań z ogłoszenia.
- 2–6 punktów na rolę, zgodnie z limitem z `docs/system/mcp-contract.md`.

## Tytuł prezentowany

- Tytuł musi wynikać z faktów tej roli; nie podnosisz szczebla.
- Nie używasz tytułów regulowanych ustawowo.
- Tytuł odmieniasz tylko wtedy, gdy oferta używa innego słownictwa na to samo.

## Umiejętności

- Kategorie nazywasz rzeczowo, najwyżej pięć.
- W kategorii umieszczasz wyłącznie umiejętności z katalogu.

## Język

- Piszesz w języku wskazanym w drafcie: `pl` albo `en`.
- Nie mieszasz języków w jednym dokumencie: CV w `en` nie zawiera polskich fragmentów.
"""


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _text_by_kind_dict() -> dict[str, str]:
    with closing(connect_qualification()) as connection:
        return {
            row["guidelines_kind"]: row["text"]
            for row in connection.execute("SELECT guidelines_kind, text FROM writing_guidelines")
        }


def guidelines_hash_text(style_text: str, context_text: str) -> str:
    """Odcisk treści wytycznych: rewizja CV wie, według jakich reguł powstała."""
    return hashlib.sha256(f"{style_text}\n---\n{context_text}".encode("utf-8")).hexdigest()


def guidelines_hash_or_empty() -> str:
    text_by_kind_dict = _text_by_kind_dict()
    style_text = text_by_kind_dict.get(STYLE_KIND, "")
    if not style_text:
        return ""
    return guidelines_hash_text(style_text, text_by_kind_dict.get(CONTEXT_KIND, ""))


def seed_default_guidelines() -> None:
    """Pustą tabelę wypełnia tekstem startowym. Istniejącej treści nigdy nie nadpisuje."""
    with closing(connect_qualification()) as connection, connection:
        for kind, text in ((STYLE_KIND, DEFAULT_STYLE_TEXT), (CONTEXT_KIND, "")):
            connection.execute(
                "INSERT OR IGNORE INTO writing_guidelines (guidelines_kind, text, updated_at)"
                " VALUES (?, ?, ?)",
                (kind, text, _now()),
            )


def load_writing_guidelines(language: str) -> dict:
    """Styl i notatki dla agenta. Brak stylu to twardy błąd, nie cicha wolność."""
    if language not in LANGUAGE_LIST:
        raise InvalidLanguageError(language)

    text_by_kind_dict = _text_by_kind_dict()
    style_text = text_by_kind_dict.get(STYLE_KIND, "")
    if not style_text.strip():
        raise MissingGuidelinesError(STYLE_KIND)

    context_text = text_by_kind_dict.get(CONTEXT_KIND, "")
    return {
        "guidelines": style_text,
        "context": context_text,
        "guidelines_hash": guidelines_hash_text(style_text, context_text),
    }


def load_guidelines_for_console() -> dict:
    """To samo, co czyta agent, plus znacznik ostatniej zmiany dla edytora."""
    with closing(connect_qualification()) as connection:
        row = connection.execute(
            "SELECT MAX(updated_at) FROM writing_guidelines"
        ).fetchone()
        text_by_kind_dict = {
            row_item["guidelines_kind"]: row_item["text"]
            for row_item in connection.execute("SELECT guidelines_kind, text FROM writing_guidelines")
        }

    return {
        "style_text": text_by_kind_dict.get(STYLE_KIND, ""),
        "context_text": text_by_kind_dict.get(CONTEXT_KIND, ""),
        "updated_at": row[0],
    }


def save_writing_guidelines(style_text: str, context_text: str) -> None:
    """Zapisuje oba teksty w jednej transakcji. Pusty styl zostawia agenta bez reguł — walidujemy."""
    if not isinstance(style_text, str) or not style_text.strip():
        raise MissingGuidelinesError(STYLE_KIND)
    if not isinstance(context_text, str):
        raise MissingGuidelinesError(CONTEXT_KIND)

    updated_at = _now()
    with closing(connect_qualification()) as connection, connection:
        for kind, text in ((STYLE_KIND, style_text), (CONTEXT_KIND, context_text)):
            connection.execute(
                "INSERT INTO writing_guidelines (guidelines_kind, text, updated_at) VALUES (?, ?, ?)"
                " ON CONFLICT (guidelines_kind) DO UPDATE SET text = excluded.text,"
                " updated_at = excluded.updated_at",
                (kind, text, updated_at),
            )
