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
from core.role import save_role_catalog

FIXTURE_DIR = Path(__file__).parent


def _now() -> str:
    return datetime.now(UTC).isoformat()


def seed_role_catalog(fixture_name: str) -> None:
    """Wgrywa katalog ról z fixtures/<nazwa>/role.json — struktura doświadczenia dla agenta."""
    role_data = json.loads((FIXTURE_DIR / fixture_name / "role.json").read_text(encoding="utf-8"))
    init_schema()
    save_role_catalog(role_data["role_list"])


def has_seeded_data() -> bool:
    """Czy w bazach są już dane użytkownika: notatka albo profil. Seed wtedy odmawia."""
    init_schema()

    with closing(connect_qualification()) as connection:
        note_row = connection.execute("SELECT text FROM qualification_note WHERE note_key = 'note'").fetchone()
    with closing(connect_personal()) as connection:
        profile_row = connection.execute("SELECT full_name FROM profile").fetchone()

    has_note = note_row is not None and bool(note_row["text"].strip())
    has_profile = profile_row is not None and bool(profile_row["full_name"].strip())
    return has_note or has_profile


def seed_qualification_note(fixture_name: str) -> None:
    """Wgrywa notatkę kwalifikacyjną z fixtures/<nazwa>/note.md — jedyne źródło treści CV."""
    note_text = (FIXTURE_DIR / fixture_name / "note.md").read_text(encoding="utf-8")
    init_schema()

    with closing(connect_qualification()) as connection, connection:
        connection.execute(
            "INSERT INTO qualification_note (note_key, text, updated_at) VALUES ('note', ?, ?)"
            " ON CONFLICT (note_key) DO UPDATE SET text = excluded.text, updated_at = excluded.updated_at",
            (note_text, _now()),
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


if __name__ == "__main__":
    # Wgranie fixture kasuje profil osobowy, więc na instalacji z danymi seed odmawia.
    fixture_name = sys.argv[1] if len(sys.argv) > 1 else "bruce_wayne"

    if has_seeded_data():
        print("Notatka albo profil mają już dane — seed przerwany. Nadpisałby dane osobowe.")
        raise SystemExit(1)

    seed_qualification_note(fixture_name)
    seed_personal_profile(fixture_name)
    seed_role_catalog(fixture_name)
    print(f"Wgrano fixtures/{fixture_name}.")
