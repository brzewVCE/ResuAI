"""Katalog ról: firmy i okresy są stałe, agent dopisuje do nich treść pod ofertę.

Doświadczenie jest strukturą użytkownika, nie draftem agenta. Dzięki temu CV nigdy nie
gubi roli: agent dostaje katalog, zwraca punkty i tytuł prezentowany dla każdej pozycji,
a firma i okres pochodzą stąd. Katalog leży w `resuai.db`, bo agent musi go widzieć.
"""

from contextlib import closing

from core.db import connect_qualification
from core.errors import InvalidPayloadError, MissingRoleCatalogError
from core.ids import new_id

ROLE_CATALOG_KEY = "role"
ROLE_FIELD_LIST = ("company_name", "period_start", "description_text")


def _require_text(entry: dict, key: str, path: str) -> str:
    value = entry.get(key)
    if not isinstance(value, str) or not value.strip():
        raise InvalidPayloadError(f"{path}.{key}")
    return value.strip()


def load_role_catalog() -> list[dict]:
    """Wpisy katalogu, najnowsza rola pierwsza. Pusty katalog to nie błąd odczytu."""
    with closing(connect_qualification()) as connection:
        row_list = connection.execute(
            "SELECT role_id, company_name, period_start, period_end, description_text FROM role"
            " ORDER BY period_start DESC"
        ).fetchall()

    return [dict(row) for row in row_list]


def save_role_catalog(role_draft_list) -> list[dict]:
    """Zapisuje cały katalog: konsola wysyła pełną listę, więc brak wpisu znaczy usunięcie."""
    if not isinstance(role_draft_list, list):
        raise InvalidPayloadError("role_list")

    role_row_list = []
    for index, role_draft in enumerate(role_draft_list):
        path = f"role_list[{index}]"
        if not isinstance(role_draft, dict):
            raise InvalidPayloadError(path)

        role_row_list.append(
            {
                "role_id": role_draft.get("role_id") or new_id(),
                "company_name": _require_text(role_draft, "company_name", path),
                "period_start": _require_text(role_draft, "period_start", path),
                "period_end": role_draft.get("period_end") or None,
                "description_text": _require_text(role_draft, "description_text", path),
            }
        )

    with closing(connect_qualification()) as connection, connection:
        connection.execute("DELETE FROM role")
        connection.executemany(
            "INSERT INTO role (role_id, company_name, period_start, period_end, description_text)"
            " VALUES (:role_id, :company_name, :period_start, :period_end, :description_text)",
            role_row_list,
        )

    return load_role_catalog()


def build_experience_list(cv_draft: dict) -> list[dict]:
    """Doświadczenie draftu z firmą i okresem z katalogu. Każda rola katalogu musi wystąpić."""
    role_catalog_list = load_role_catalog()
    if not role_catalog_list:
        raise MissingRoleCatalogError(ROLE_CATALOG_KEY)

    role_by_id_dict = {role["role_id"]: role for role in role_catalog_list}
    experience_list = []
    provided_role_id_set = set()

    for index, experience in enumerate(cv_draft["experience"]):
        role_id = experience.get("role_id", "")
        role = role_by_id_dict.get(role_id)
        if role is None:
            raise InvalidPayloadError(f"experience[{index}].role_id")
        provided_role_id_set.add(role_id)
        experience_list.append(
            {
                "role_id": role_id,
                "title_presented": experience["title_presented"],
                "company_name": role["company_name"],
                "period_start": role["period_start"],
                "period_end": role["period_end"],
                "bullet_list": list(experience["bullet_list"]),
            }
        )

    missing_role_id_list = [
        role["role_id"] for role in role_catalog_list if role["role_id"] not in provided_role_id_set
    ]
    if missing_role_id_list:
        raise InvalidPayloadError("experience.role_id_list")

    return sorted(experience_list, key=lambda experience: experience["period_start"], reverse=True)
