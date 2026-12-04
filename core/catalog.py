"""Katalog kwalifikacji: jedyny zbiór danych, który widzi agent."""

import json
from contextlib import closing
from datetime import UTC, datetime

from core.application import catalog_reference_dict
from core.db import connect_qualification
from core.errors import InvalidPayloadError, QualificationInUseError
from core.ids import new_id

MAX_LEVEL = 5

# Szczebel roli czytany z tytułu: tylko słowa kluczowe, żadnej interpretacji modelu.
LEVEL_BY_TITLE_KEYWORD = {
    "junior": 1,
    "młodszy": 1,
    "senior": 3,
    "starszy": 3,
    "lead": 4,
    "kierownik": 4,
    "manager": 4,
    "head": 4,
    "dyrektor": 5,
}


def level_for_title(title: str) -> int:
    """Najwyższy szczebel zasugerowany przez słowa w tytule. 0, gdy tytuł nic nie mówi."""
    level = 0
    for keyword, keyword_level in LEVEL_BY_TITLE_KEYWORD.items():
        if keyword in title.lower():
            level = max(level, keyword_level)
    return level


def _text_list_to_list(json_text: str) -> list[str]:
    return json.loads(json_text) if json_text else []


def load_qualification_catalog() -> dict:
    """Role z faktami, umiejętności i projekty. Bez firmy, dat, edukacji i kontaktu."""
    with closing(connect_qualification()) as connection:
        role_row_list = connection.execute(
            "SELECT role_id, title_official, seniority_level FROM roles ORDER BY sort_order"
        ).fetchall()
        qualification_row_list = connection.execute(
            "SELECT q.qualification_id, q.role_id, q.text_pl, q.tag_list_json, q.level, t.text AS text_en"
            " FROM qualifications q"
            " LEFT JOIN qualification_translations t"
            " ON t.qualification_id = q.qualification_id AND t.language_code = 'en'"
            " ORDER BY q.level DESC, q.qualification_id"
        ).fetchall()
        skill_row_list = connection.execute(
            "SELECT skill_id, name, tag_list_json FROM skills ORDER BY skill_id"
        ).fetchall()
        project_row_list = connection.execute(
            "SELECT p.project_id, p.title, p.text_pl, p.technologies_json, p.tag_list_json,"
            " t.title AS title_en, t.text AS text_en"
            " FROM projects p"
            " LEFT JOIN project_translations t"
            " ON t.project_id = p.project_id AND t.language_code = 'en'"
            " ORDER BY p.project_id"
        ).fetchall()

    qualification_by_role_dict: dict[str, list[dict]] = {}
    for row in qualification_row_list:
        qualification_by_role_dict.setdefault(row["role_id"], []).append(
            {
                "qualification_id": row["qualification_id"],
                "text": row["text_pl"],
                "text_en": row["text_en"],
                "tag_list": _text_list_to_list(row["tag_list_json"]),
                "level": row["level"],
            }
        )

    return {
        "role_list": [
            {
                "role_id": row["role_id"],
                "title_official": row["title_official"],
                "seniority_level": row["seniority_level"],
                "qualification_list": qualification_by_role_dict.get(row["role_id"], []),
            }
            for row in role_row_list
        ],
        "skill_list": [
            {
                "skill_id": row["skill_id"],
                "name": row["name"],
                "tag_list": _text_list_to_list(row["tag_list_json"]),
            }
            for row in skill_row_list
        ],
        "project_list": [
            {
                "project_id": row["project_id"],
                "title": row["title"],
                "text": row["text_pl"],
                "title_en": row["title_en"],
                "text_en": row["text_en"],
                "technologies": _text_list_to_list(row["technologies_json"]),
                "tag_list": _text_list_to_list(row["tag_list_json"]),
            }
            for row in project_row_list
        ],
    }


def delete_role(role_id: str) -> None:
    """Rola znika z katalogu razem ze swoimi faktami. Wywołujący sprawdza użycie w aplikacjach."""
    with closing(connect_qualification()) as connection, connection:
        connection.execute(
            "DELETE FROM qualification_translations WHERE qualification_id IN"
            " (SELECT qualification_id FROM qualifications WHERE role_id = ?)",
            (role_id,),
        )
        connection.execute("DELETE FROM qualifications WHERE role_id = ?", (role_id,))
        connection.execute("DELETE FROM roles WHERE role_id = ?", (role_id,))


def create_role(title_official: str) -> str:
    """Nowa rola z UUID v7. Szczebel z tytułu, nowa rola na końcu listy."""
    role_id = new_id()
    with closing(connect_qualification()) as connection, connection:
        sort_order = connection.execute(
            "SELECT COALESCE(MAX(sort_order), 0) + 1 FROM roles"
        ).fetchone()[0]
        connection.execute(
            "INSERT INTO roles (role_id, title_official, seniority_level, sort_order, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (role_id, title_official, level_for_title(title_official) or 1, sort_order, datetime.now(UTC).isoformat()),
        )
    return role_id


def _require_entry_list(payload: dict, key: str, path: str) -> list[dict]:
    value = payload.get(key, [])
    if not isinstance(value, list) or not all(isinstance(entry, dict) for entry in value):
        raise InvalidPayloadError(f"{path}{key}")
    return value


def _require_text(entry: dict, key: str, path: str) -> str:
    value = entry.get(key)
    if not isinstance(value, str) or not value.strip():
        raise InvalidPayloadError(f"{path}.{key}")
    return value.strip()


def _require_text_list(entry: dict, key: str, path: str) -> list[str]:
    value = entry.get(key, [])
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise InvalidPayloadError(f"{path}.{key}")
    return [item.strip() for item in value if item.strip()]


def _optional_text(entry: dict, key: str, path: str) -> str | None:
    value = entry.get(key)
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    if not isinstance(value, str):
        raise InvalidPayloadError(f"{path}.{key}")
    return value.strip()


def _require_level(entry: dict, key: str, path: str) -> int:
    value = entry.get(key)
    if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= MAX_LEVEL:
        raise InvalidPayloadError(f"{path}.{key}")
    return value


def _identifier(entry: dict, key: str, path: str) -> str:
    """Puste ID dostaje UUID v7 od serwera — użytkownik nigdy go nie wpisuje."""
    value = entry.get(key)
    if value is None or (isinstance(value, str) and not value.strip()):
        return new_id()
    if not isinstance(value, str):
        raise InvalidPayloadError(f"{path}.{key}")
    return value.strip()


def save_qualification_catalog(payload: dict) -> None:
    """Zapisuje katalog w jednej transakcji. Kształt walidowany przed dotknięciem bazy."""
    role_argument_list = _require_entry_list(payload, "role_list", "")
    if not role_argument_list:
        raise InvalidPayloadError("role_list")
    skill_argument_list = _require_entry_list(payload, "skill_list", "")
    project_argument_list = _require_entry_list(payload, "project_list", "")

    role_row_list: list[tuple] = []
    qualification_row_list: list[tuple] = []
    qualification_translation_row_list: list[tuple] = []
    project_translation_row_list: list[tuple] = []
    for role_index, role in enumerate(role_argument_list):
        role_path = f"role_list[{role_index}]"
        role_id = _identifier(role, "role_id", role_path)
        role_row_list.append(
            (
                role_id,
                _require_text(role, "title_official", role_path),
                _require_level(role, "seniority_level", role_path),
                role_index + 1,
            )
        )
        for fact_index, fact in enumerate(_require_entry_list(role, "qualification_list", role_path + ".")):
            fact_path = f"{role_path}.qualification_list[{fact_index}]"
            qualification_id = _identifier(fact, "qualification_id", fact_path)
            qualification_row_list.append(
                (
                    qualification_id,
                    role_id,
                    _require_text(fact, "text", fact_path),
                    json.dumps(_require_text_list(fact, "tag_list", fact_path), ensure_ascii=False),
                    _require_level(fact, "level", fact_path),
                )
            )
            text_en = _optional_text(fact, "text_en", fact_path)
            if text_en is not None:
                qualification_translation_row_list.append((qualification_id, "en", text_en))

    skill_row_list = [
        (
            _identifier(skill, "skill_id", f"skill_list[{index}]"),
            _require_text(skill, "name", f"skill_list[{index}]"),
            json.dumps(_require_text_list(skill, "tag_list", f"skill_list[{index}]"), ensure_ascii=False),
        )
        for index, skill in enumerate(skill_argument_list)
    ]

    project_row_list = []
    for index, project in enumerate(project_argument_list):
        project_path = f"project_list[{index}]"
        project_id = _identifier(project, "project_id", project_path)
        project_row_list.append(
            (
                project_id,
                _require_text(project, "title", project_path),
                _require_text(project, "text", project_path),
                json.dumps(_require_text_list(project, "technologies", project_path), ensure_ascii=False),
                json.dumps(_require_text_list(project, "tag_list", project_path), ensure_ascii=False),
            )
        )
        title_en = _optional_text(project, "title_en", project_path)
        text_en = _optional_text(project, "text_en", project_path)
        if title_en is not None and text_en is not None:
            project_translation_row_list.append((project_id, "en", title_en, text_en))

    _assert_references_kept(
        {
            "role_id": {row[0] for row in role_row_list},
            "qualification_id": {row[0] for row in qualification_row_list},
            "skill_id": {row[0] for row in skill_row_list},
            "project_id": {row[0] for row in project_row_list},
        }
    )

    now = datetime.now(UTC).isoformat()
    with closing(connect_qualification()) as connection, connection:
        role_created_at_dict = {
            row["role_id"]: row["created_at"] for row in connection.execute("SELECT role_id, created_at FROM roles")
        }
        fact_created_at_dict = {
            row["qualification_id"]: row["created_at"]
            for row in connection.execute("SELECT qualification_id, created_at FROM qualifications")
        }

        connection.execute("DELETE FROM qualification_translations")
        connection.execute("DELETE FROM project_translations")
        connection.execute("DELETE FROM qualifications")
        connection.execute("DELETE FROM roles")
        connection.execute("DELETE FROM skills")
        connection.execute("DELETE FROM projects")

        connection.executemany(
            "INSERT INTO roles (role_id, title_official, seniority_level, sort_order, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            [(*row, role_created_at_dict.get(row[0], now)) for row in role_row_list],
        )
        connection.executemany(
            "INSERT INTO qualifications"
            " (qualification_id, role_id, text_pl, tag_list_json, level, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            [(*row, fact_created_at_dict.get(row[0], now)) for row in qualification_row_list],
        )
        connection.executemany(
            "INSERT INTO skills (skill_id, name, tag_list_json) VALUES (?, ?, ?)",
            skill_row_list,
        )
        connection.executemany(
            "INSERT INTO projects (project_id, title, text_pl, technologies_json, tag_list_json)"
            " VALUES (?, ?, ?, ?, ?)",
            project_row_list,
        )
        connection.executemany(
            "INSERT INTO qualification_translations (qualification_id, language_code, text, created_at)"
            " VALUES (?, ?, ?, ?)",
            [(*row, now) for row in qualification_translation_row_list],
        )
        connection.executemany(
            "INSERT INTO project_translations (project_id, language_code, title, text, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            [(*row, now) for row in project_translation_row_list],
        )


def _assert_references_kept(kept_id_dict: dict[str, set[str]]) -> None:
    """Zapis nie może usunąć wpisu, na który powołuje się zapisana aplikacja."""
    reference_dict = catalog_reference_dict()
    missing_id_list: list[str] = []
    application_id_set: set[str] = set()
    for identifier_key, kept_id_set in kept_id_dict.items():
        for missing_id, application_id_set_for_id in reference_dict[identifier_key].items():
            if missing_id in kept_id_set:
                continue
            missing_id_list.append(missing_id)
            application_id_set.update(application_id_set_for_id)

    if missing_id_list:
        raise QualificationInUseError(sorted(missing_id_list), sorted(application_id_set))
