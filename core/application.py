"""Zapis aplikacji: oferta, aplikacja, pierwsza rewizja i zdarzenie w jednej transakcji."""

import json
from contextlib import closing
from datetime import UTC, datetime

from core.db import connect_personal, connect_qualification
from core.errors import ApplicationNotFoundError
from core.guidelines import guidelines_hash_or_empty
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
    """Lista aplikacji: bez nazwy firmy, bo firma jest w personal.db, którego MCP nie widzi."""
    with closing(connect_qualification()) as connection:
        row_list = connection.execute(
            "SELECT a.application_id, a.language_code, p.url AS posting_url, p.saved_at,"
            " v.revision, v.pdf_path, v.cv_draft_json"
            " FROM applications a"
            " JOIN postings p ON p.posting_id = a.posting_id"
            " JOIN cv_versions v ON v.application_id = a.application_id"
            " ORDER BY p.saved_at DESC, v.revision DESC"
        ).fetchall()

    return [
        {
            "application_id": row["application_id"],
            "title_presented": json.loads(row["cv_draft_json"])["experience"][0]["title_presented"],
            "saved_at": row["saved_at"],
            "language_code": row["language_code"],
            "revision": row["revision"],
            "pdf_path": row["pdf_path"],
            "posting_url": row["posting_url"],
        }
        for row in row_list
    ]


def _stored_fact_list(composition_json: str | None) -> list[dict]:
    if not composition_json:
        return []
    composition = json.loads(composition_json)
    return [
        qualification
        for experience in composition.get("experience_list", [])
        for qualification in experience.get("qualification_list", [])
    ]


def _diff_fact(stored_fact_list: list[dict], current_text_by_id_dict: dict[str, str]) -> dict:
    removed_fact_list = []
    changed_fact_list = []
    for stored_fact in stored_fact_list:
        qualification_id = stored_fact["qualification_id"]
        text_now = current_text_by_id_dict.get(qualification_id)
        if text_now is None:
            removed_fact_list.append(
                {"qualification_id": qualification_id, "text": stored_fact["text"]}
            )
        elif text_now != stored_fact["text"]:
            changed_fact_list.append(
                {
                    "qualification_id": qualification_id,
                    "text_then": stored_fact["text"],
                    "text_now": text_now,
                }
            )
    return {"removed_fact_list": removed_fact_list, "changed_fact_list": changed_fact_list}


def load_application(application_id: str) -> dict:
    """Zapisany draft, ścieżka PDF i różnica względem obecnego stanu bazy."""
    record = load_application_record(application_id)
    with closing(connect_qualification()) as connection:
        version_row = connection.execute(
            "SELECT merged_cv_json, pdf_path FROM cv_versions WHERE cv_version_id = ?",
            (record["cv_version_id"],),
        ).fetchone()
        current_text_by_id_dict = {
            row["qualification_id"]: row["text_pl"]
            for row in connection.execute("SELECT qualification_id, text_pl FROM qualifications")
        }

    diff = _diff_fact(_stored_fact_list(version_row["merged_cv_json"]), current_text_by_id_dict)
    return {
        "application_id": application_id,
        "revision": record["revision"],
        "language_code": record["cv_draft"]["language"],
        "cv_draft": record["cv_draft"],
        "pdf_path": version_row["pdf_path"],
        **diff,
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


def find_application_for_console_list() -> list[dict]:
    """Lista dla konsoli: z nazwą firmy, bo konsola ma dostęp do personal.db."""
    application_list = find_application_list()
    with closing(connect_personal()) as connection:
        company_by_role_dict = {
            row["role_id"]: row["company"]
            for row in connection.execute("SELECT role_id, company FROM role_private")
        }

    company_by_application_dict = {}
    with closing(connect_qualification()) as connection:
        for row in connection.execute(
            "SELECT application_id, cv_draft_json FROM cv_versions"
        ):
            draft = json.loads(row["cv_draft_json"])
            first_role_id = draft["experience"][0]["role_id"]
            company_by_application_dict[row["application_id"]] = company_by_role_dict.get(first_role_id, "")

    return [
        {
            **application,
            "company_name": company_by_application_dict.get(application["application_id"], ""),
        }
        for application in application_list
    ]


def _add_reference(reference_dict: dict, identifier, application_id: str) -> None:
    if not isinstance(identifier, str) or not identifier:
        return
    reference_dict.setdefault(identifier, set()).add(application_id)


def catalog_reference_dict() -> dict[str, dict[str, set[str]]]:
    """Co zapisane aplikacje wskazują w katalogu: identyfikator → aplikacje, które go użyły."""
    reference_dict = {"role_id": {}, "qualification_id": {}, "skill_id": {}, "project_id": {}}
    with closing(connect_qualification()) as connection:
        row_list = connection.execute("SELECT application_id, cv_draft_json FROM cv_versions").fetchall()

    for row in row_list:
        draft = json.loads(row["cv_draft_json"])
        for experience in draft.get("experience", []):
            _add_reference(reference_dict["role_id"], experience.get("role_id"), row["application_id"])
            for qualification_id in experience.get("qualification_id_list", []):
                _add_reference(reference_dict["qualification_id"], qualification_id, row["application_id"])
        for category in draft.get("skill_category_list", []):
            for skill_id in category.get("skill_id_list", []):
                _add_reference(reference_dict["skill_id"], skill_id, row["application_id"])
        for project_id in draft.get("project_id_list", []):
            _add_reference(reference_dict["project_id"], project_id, row["application_id"])

    return reference_dict


def application_id_list_using_role(role_id: str) -> list[str]:
    """Aplikacje, których zapisany draft wskazuje na rolę. Rekord jest niezmienny, więc blokują kasowanie."""
    return sorted(catalog_reference_dict()["role_id"].get(role_id, set()))
