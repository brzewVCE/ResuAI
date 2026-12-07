"""Notatka kwalifikacyjna: wolny tekst użytkownika, z którego agent buduje CV.

Jedyne źródło treści CV. Trzymana w `resuai.db`, wpisywana w konsoli jako jedno pole.
"""

from contextlib import closing
from datetime import UTC, datetime

from core.db import connect_qualification
from core.errors import MissingQualificationNoteError

NOTE_KEY = "note"


def _now() -> str:
    return datetime.now(UTC).isoformat()


def load_qualification_note() -> str:
    """Notatka dla agenta. Pusty tekst to twardy błąd: nie ma z czego zbudować CV."""
    with closing(connect_qualification()) as connection:
        row = connection.execute(
            "SELECT text FROM qualification_note WHERE note_key = ?", (NOTE_KEY,)
        ).fetchone()

    text = row["text"] if row else ""
    if not text.strip():
        raise MissingQualificationNoteError(NOTE_KEY)
    return text


def load_note_for_console() -> dict:
    """To samo, co czyta agent, plus znacznik ostatniej zmiany."""
    with closing(connect_qualification()) as connection:
        row = connection.execute(
            "SELECT text, updated_at FROM qualification_note WHERE note_key = ?", (NOTE_KEY,)
        ).fetchone()

    return {
        "text": row["text"] if row else "",
        "updated_at": row["updated_at"] if row else None,
    }


def save_qualification_note(text) -> None:
    """Zapisuje notatkę. Pusty tekst zostawia agenta bez treści, więc jest błędem."""
    if not isinstance(text, str) or not text.strip():
        raise MissingQualificationNoteError(NOTE_KEY)

    with closing(connect_qualification()) as connection, connection:
        connection.execute(
            "INSERT INTO qualification_note (note_key, text, updated_at) VALUES (?, ?, ?)"
            " ON CONFLICT (note_key) DO UPDATE SET text = excluded.text,"
            " updated_at = excluded.updated_at",
            (NOTE_KEY, text, _now()),
        )
