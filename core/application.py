"""Zapis aplikacji: oferta, aplikacja, pierwsza rewizja i zdarzenie w jednej transakcji."""

import json
from contextlib import closing
from datetime import UTC, datetime

from core.db import connect_qualification
from core.errors import ApplicationNotFoundError
from core.ids import new_id

EVENT_TYPE_LIST = (
    "application_create",
    "revision_create",
)


def _now() -> str:
    return datetime.now(UTC).isoformat()


def create_application_record(cv_draft: dict) -> dict:
    """Zapisuje draft jako rewizję 1. Zwraca identyfikatory i numer rewizji."""
    posting_id = new_id()
    application_id = new_id()
    cv_version_id = new_id()
    created_at = _now()
    draft_json = json.dumps(cv_draft, ensure_ascii=False, sort_keys=True)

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
            "INSERT INTO cv_versions (cv_version_id, application_id, revision, cv_draft_json, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (cv_version_id, application_id, 1, draft_json, created_at),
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
