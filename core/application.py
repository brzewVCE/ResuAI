"""Zapis aplikacji: oferta, aplikacja, pierwsza rewizja i zdarzenie w jednej transakcji."""

import json
from contextlib import closing
from datetime import UTC, datetime

from core.db import connect_qualification
from core.errors import ApplicationNotFoundError
from core.guidelines import guidelines_hash_or_empty
from core.ids import new_id
from core.role import build_experience_list

EVENT_TYPE_LIST = (
    "application_create",
    "revision_create",
)


def _now() -> str:
    return datetime.now(UTC).isoformat()


def create_application_record(cv_draft: dict) -> dict:
    """Zapisuje draft jako rewizję 1. Zwraca identyfikatory i numer rewizji.

    Doświadczenie dostaje firmę i okres z katalogu ról, więc rekord jest zamknięty:
    późniejsza zmiana katalogu nie przepisuje historii.
    """
    posting_id = new_id()
    application_id = new_id()
    cv_version_id = new_id()
    created_at = _now()
    draft_json = json.dumps(
        {**cv_draft, "experience": build_experience_list(cv_draft)},
        ensure_ascii=False,
        sort_keys=True,
    )

    with closing(connect_qualification()) as connection, connection:
        connection.execute(
            "INSERT INTO postings (posting_id, url, saved_at, language_code, posting_summary)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                posting_id,
                cv_draft["posting_url"],
                created_at,
                cv_draft["language"],
                cv_draft["posting_summary"],
            ),
        )
        connection.execute(
            "INSERT INTO applications (application_id, posting_id, language_code, created_at, current_version_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (application_id, posting_id, cv_draft["language"], created_at, cv_version_id),
        )
        connection.execute(
            "INSERT INTO cv_versions"
            " (cv_version_id, application_id, revision, cv_draft_json, guidelines_hash, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (cv_version_id, application_id, 1, draft_json, guidelines_hash_or_empty(), created_at),
        )
        connection.execute(
            "INSERT INTO cv_events (event_id, aggregate_id, type, body_json, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                new_id(),
                application_id,
                EVENT_TYPE_LIST[0],
                json.dumps({"cv_version_id": cv_version_id, "revision": 1}),
                created_at,
            ),
        )

    return {
        "application_id": application_id,
        "cv_version_id": cv_version_id,
        "revision": 1,
    }


def load_application_record(application_id: str) -> dict:
    """Zapisany draft i numer rewizji. Rekord jest niezmienny — czytamy, nie poprawiamy."""
    with closing(connect_qualification()) as connection:
        version_row = connection.execute(
            "SELECT cv_version_id, revision, cv_draft_json FROM cv_versions"
            " WHERE application_id = ? ORDER BY revision DESC LIMIT 1",
            (application_id,),
        ).fetchone()

    if version_row is None:
        raise ApplicationNotFoundError(application_id)

    return {
        "application_id": application_id,
        "cv_version_id": version_row["cv_version_id"],
        "revision": version_row["revision"],
        "cv_draft": json.loads(version_row["cv_draft_json"]),
    }


def save_composition(cv_version_id: str, composition: dict) -> None:
    """Zapisuje kompozycję dla istniejącej rewizji — to, co faktycznie poszło do PDF-a."""
    with closing(connect_qualification()) as connection, connection:
        connection.execute(
            "UPDATE cv_versions SET merged_cv_json = ? WHERE cv_version_id = ?",
            (json.dumps(composition, ensure_ascii=False), cv_version_id),
        )


def find_application_list() -> list[dict]:
    """Lista aplikacji: firma i tytuł pochodzą z draftu agenta, więc nie ma tu personal.db."""
    with closing(connect_qualification()) as connection:
        row_list = connection.execute(
            "SELECT a.application_id, a.language_code, p.url AS posting_url, p.saved_at,"
            " v.revision, v.pdf_path, v.cv_draft_json"
            " FROM applications a"
            " JOIN postings p ON p.posting_id = a.posting_id"
            " JOIN cv_versions v ON v.application_id = a.application_id"
            " ORDER BY p.saved_at DESC, v.revision DESC"
        ).fetchall()

    application_list = []
    for row in row_list:
        draft = json.loads(row["cv_draft_json"])
        # Draft z poprzedniego kontraktu nie ma firmy; stary wiersz nie może wywalić listy.
        first_experience = (draft.get("experience") or [{}])[0]
        application_list.append(
            {
                "application_id": row["application_id"],
                "company_name": first_experience.get("company_name", ""),
                "title_presented": first_experience.get("title_presented", ""),
                "saved_at": row["saved_at"],
                "language_code": row["language_code"],
                "revision": row["revision"],
                "pdf_path": row["pdf_path"],
                "posting_url": row["posting_url"],
            }
        )

    return application_list


def load_application(application_id: str) -> dict:
    """Zapisany draft, ścieżka PDF i ślad wytycznych, według których powstał."""
    record = load_application_record(application_id)
    with closing(connect_qualification()) as connection:
        version_row = connection.execute(
            "SELECT guidelines_hash, pdf_path FROM cv_versions WHERE cv_version_id = ?",
            (record["cv_version_id"],),
        ).fetchone()

    return {
        "application_id": application_id,
        "revision": record["revision"],
        "language_code": record["cv_draft"]["language"],
        "cv_draft": record["cv_draft"],
        "guidelines_hash": version_row["guidelines_hash"],
        "pdf_path": version_row["pdf_path"],
    }


def create_cv_revision(application_id: str) -> dict:
    """Nowa rewizja istniejącej aplikacji. Poprzedni wiersz zostaje nietknięty."""
    record = load_application_record(application_id)
    next_revision = record["revision"] + 1
    cv_version_id = new_id()
    created_at = _now()

    with closing(connect_qualification()) as connection, connection:
        connection.execute(
            "INSERT INTO cv_versions"
            " (cv_version_id, application_id, revision, cv_draft_json, guidelines_hash, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (
                cv_version_id,
                application_id,
                next_revision,
                json.dumps(record["cv_draft"], ensure_ascii=False, sort_keys=True),
                guidelines_hash_or_empty(),
                created_at,
            ),
        )
        connection.execute(
            "INSERT INTO cv_events (event_id, aggregate_id, type, body_json, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                new_id(),
                application_id,
                EVENT_TYPE_LIST[1],
                json.dumps({"cv_version_id": cv_version_id, "revision": next_revision}),
                created_at,
            ),
        )
        connection.execute(
            "UPDATE applications SET current_version_id = ? WHERE application_id = ?",
            (cv_version_id, application_id),
        )

    return {
        "application_id": application_id,
        "cv_version_id": cv_version_id,
        "revision": next_revision,
    }


def save_render(cv_version_id: str, pdf_path: str) -> None:
    """Dopisuje ścieżkę PDF do istniejącej rewizji. Rendering należy do konsoli."""
    with closing(connect_qualification()) as connection, connection:
        connection.execute(
            "UPDATE cv_versions SET pdf_path = ? WHERE cv_version_id = ?",
            (pdf_path, cv_version_id),
        )
