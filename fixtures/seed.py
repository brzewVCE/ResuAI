"""Dane startowe z fixtures/. Uruchamiane świadomie, nigdy automatycznie przy starcie."""

import json
import sys
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

# Uruchomienie jako `python fixtures/seed.py` stawia na ścieżce katalog fixtures, nie repo.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.db import connect_personal, connect_qualification, init_schema

FIXTURE_DIR = Path(__file__).parent


def _now() -> str:
    return datetime.now(UTC).isoformat()


def seed_qualification_catalog(fixture_name: str) -> None:
    """Wgrywa role, fakty, umiejętności i projekty z fixtures/<nazwa>/resuai.json."""
    catalog = json.loads((FIXTURE_DIR / fixture_name / "resuai.json").read_text(encoding="utf-8"))
    init_schema()

    with closing(connect_qualification()) as connection, connection:
        for role in catalog["role_list"]:
            connection.execute(
                "INSERT OR REPLACE INTO roles (role_id, title_official, seniority_level, sort_order, created_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    role["role_id"],
                    role["title_official"],
                    role["seniority_level"],
                    role["sort_order"],
                    _now(),
                ),
            )
            for qualification in role["qualification_list"]:
                connection.execute(
                    "INSERT OR REPLACE INTO qualifications"
                    " (qualification_id, role_id, text_pl, tag_list_json, level, created_at)"
                    " VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        qualification["qualification_id"],
                        role["role_id"],
                        qualification["text"],
                        json.dumps(qualification["tag_list"], ensure_ascii=False),
                        qualification["level"],
                        _now(),
                    ),
                )
                if qualification.get("text_en"):
                    connection.execute(
                        "INSERT OR REPLACE INTO qualification_translations"
                        " (qualification_id, language_code, text, created_at)"
                        " VALUES (?, 'en', ?, ?)",
                        (qualification["qualification_id"], qualification["text_en"], _now()),
                    )

        for skill in catalog["skill_list"]:
            connection.execute(
                "INSERT OR REPLACE INTO skills (skill_id, name, tag_list_json) VALUES (?, ?, ?)",
                (skill["skill_id"], skill["name"], json.dumps(skill["tag_list"], ensure_ascii=False)),
            )

        for project in catalog["project_list"]:
            connection.execute(
                "INSERT OR REPLACE INTO projects"
                " (project_id, title, text_pl, technologies_json, tag_list_json)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    project["project_id"],
                    project["title"],
                    project["text"],
                    json.dumps(project["technologies"], ensure_ascii=False),
                    json.dumps(project["tag_list"], ensure_ascii=False),
                ),
            )
            if project.get("text_en"):
                connection.execute(
                    "INSERT OR REPLACE INTO project_translations"
                    " (project_id, language_code, title, text, created_at)"
                    " VALUES (?, 'en', ?, ?, ?)",
                    (
                        project["project_id"],
                        project.get("title_en", project["title"]),
                        project["text_en"],
                        _now(),
                    ),
                )


def seed_personal_profile(fixture_name: str) -> None:
    """Wgrywa profil osobowy z fixtures/<nazwa>/personal.json."""
    profile_data = json.loads((FIXTURE_DIR / fixture_name / "personal.json").read_text(encoding="utf-8"))
    init_schema()

    with closing(connect_personal()) as connection, connection:
        connection.execute("DELETE FROM profile")
        connection.execute(
            "INSERT INTO profile (full_name, profile_picture_path) VALUES (?, ?)",
            (
                profile_data["profile"]["full_name"],
                profile_data["profile"]["profile_picture_path"],
            ),
        )

        for contact in profile_data["contact_item_list"]:
            connection.execute(
                "INSERT OR REPLACE INTO contact_items (contact_item_id, type, label, value, link)"
                " VALUES (?, ?, ?, ?, ?)",
                (contact["contact_item_id"], contact["type"], contact["label"], contact["value"], contact["link"]),
            )

        for education in profile_data["education_list"]:
            connection.execute(
                "INSERT OR REPLACE INTO education"
                " (education_id, university_pl, university_en, degree_pl, degree_en,"
                " location, date, description_pl, description_en)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    education["education_id"],
                    education["university_pl"],
                    education.get("university_en"),
                    education["degree_pl"],
                    education.get("degree_en"),
                    education["location"],
                    education["date"],
                    education["description_pl"],
                    education["description_en"],
                ),
            )

        for certification in profile_data["certification_list"]:
            connection.execute(
                "INSERT OR REPLACE INTO certifications"
                " (certification_id, name_pl, name_en, issuer, cert_id, date)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (
                    certification["certification_id"],
                    certification["name_pl"],
                    certification["name_en"],
                    certification["issuer"],
                    certification["cert_id"],
                    certification["date"],
                ),
            )

        for role_private in profile_data["role_private_list"]:
            connection.execute(
                "INSERT OR REPLACE INTO role_private (role_id, company, period_start, period_end, location)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    role_private["role_id"],
                    role_private["company"],
                    role_private["period_start"],
                    role_private["period_end"],
                    role_private["location"],
                ),
            )


if __name__ == "__main__":
    import sys

    fixture = sys.argv[1] if len(sys.argv) > 1 else "bruce_wayne"
    seed_qualification_catalog(fixture)
    seed_personal_profile(fixture)
