"""Katalog kwalifikacji: jedyny zbiór danych, który widzi agent."""

import json
from contextlib import closing
from datetime import UTC, datetime

from core.db import connect_qualification
from core.ids import new_id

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
            "SELECT qualification_id, role_id, text_pl, tag_list_json, level"
            " FROM qualifications ORDER BY level DESC, qualification_id"
        ).fetchall()
        skill_row_list = connection.execute(
            "SELECT skill_id, name, tag_list_json FROM skills ORDER BY skill_id"
        ).fetchall()
        project_row_list = connection.execute(
            "SELECT project_id, title, text_pl, technologies_json, tag_list_json"
            " FROM projects ORDER BY project_id"
        ).fetchall()

    qualification_by_role_dict: dict[str, list[dict]] = {}
    for row in qualification_row_list:
        qualification_by_role_dict.setdefault(row["role_id"], []).append(
            {
                "qualification_id": row["qualification_id"],
                "text": row["text_pl"],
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
                "technologies": _text_list_to_list(row["technologies_json"]),
                "tag_list": _text_list_to_list(row["tag_list_json"]),
            }
            for row in project_row_list
        ],
    }


def delete_role(role_id: str) -> None:
    """Rola znika z katalogu razem ze swoimi faktami. Wywołujący sprawdza użycie w aplikacjach."""
    with closing(connect_qualification()) as connection, connection:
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
