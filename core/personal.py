"""Profil osobowy: odczyt i zapis personal.db dla konsoli. Agent tu nie zagląda."""

from contextlib import closing

from core.db import connect_personal
from core.errors import InvalidPayloadError

PROFILE_FIELD_LIST = ("full_name",)

# (lista, pole PL, pole EN, czy wymagane). Wpisy dwujęzyczne nie mogą mieć dziury
# w jednym języku — CV w tym języku pokazałoby puste miejsce.
LANGUAGE_PAIR_RULE_LIST = (
    ("education_list", "university_pl", "university_en", True),
    ("education_list", "degree_pl", "degree_en", True),
    ("education_list", "description_pl", "description_en", False),
    ("certification_list", "name_pl", "name_en", True),
)


def load_personal_profile() -> dict:
    """Profil, kontakt, edukacja, certyfikaty i dane firmowe ról."""
    with closing(connect_personal()) as connection:
        profile_row = connection.execute(
            "SELECT full_name, profile_picture_path FROM profile"
        ).fetchone()
        contact_item_list = [
            dict(row)
            for row in connection.execute(
                "SELECT contact_item_id, type, label, value, link FROM contact_items ORDER BY type"
            )
        ]
        education_list = [
            dict(row)
            for row in connection.execute(
                "SELECT education_id, university_pl, university_en, degree_pl, degree_en,"
                " location, date, description_pl, description_en"
                " FROM education ORDER BY date DESC"
            )
        ]
        certification_list = [
            dict(row)
            for row in connection.execute(
                "SELECT certification_id, name_pl, name_en, issuer, cert_id, date"
                " FROM certifications ORDER BY date DESC"
            )
        ]
        role_private_list = [
            {
                "role_id": row["role_id"],
                "company_name": row["company"],
                "period_start": row["period_start"],
                "period_end": row["period_end"],
                "location": row["location"],
            }
            for row in connection.execute(
                "SELECT role_id, company, period_start, period_end, location FROM role_private"
            )
        ]

    return {
        "full_name": profile_row["full_name"] if profile_row else "",
        "profile_picture_path": profile_row["profile_picture_path"] if profile_row else None,
        "contact_item_list": contact_item_list,
        "education_list": education_list,
        "certification_list": certification_list,
        "role_private_list": role_private_list,
    }


def _text(value) -> str:
    return value.strip() if isinstance(value, str) else ""


def _validate_language_pairs(payload: dict) -> None:
    for list_name, field_pl, field_en, is_required in LANGUAGE_PAIR_RULE_LIST:
        for index, entry in enumerate(payload.get(list_name) or []):
            entry_path = f"{list_name}[{index}]"
            value_pl = _text(entry.get(field_pl))
            value_en = _text(entry.get(field_en))
            if is_required:
                if not value_pl:
                    raise InvalidPayloadError(f"{entry_path}.{field_pl}")
                if not value_en:
                    raise InvalidPayloadError(f"{entry_path}.{field_en}")
            elif bool(value_pl) != bool(value_en):
                missing_field = field_en if value_pl else field_pl
                raise InvalidPayloadError(f"{entry_path}.{missing_field}")


def _validate(payload: dict) -> None:
    for field_name in PROFILE_FIELD_LIST:
        value = payload.get(field_name)
        if not isinstance(value, str) or not value.strip():
            raise InvalidPayloadError(field_name)

    if not payload.get("contact_item_list"):
        raise InvalidPayloadError("contact_item_list: wymagany co najmniej jeden kontakt")

    _validate_language_pairs(payload)


def save_personal_profile(payload: dict) -> None:
    """Zapisuje cały profil w jednej transakcji. Najpierw walidacja, potem kasowanie."""
    _validate(payload)

    with closing(connect_personal()) as connection, connection:
        connection.execute("DELETE FROM profile")
        connection.execute(
            "INSERT INTO profile (full_name, profile_picture_path) VALUES (?, ?)",
            (payload["full_name"], payload.get("profile_picture_path")),
        )

        connection.execute("DELETE FROM contact_items")
        for contact in payload.get("contact_item_list", []):
            connection.execute(
                "INSERT INTO contact_items (contact_item_id, type, label, value, link)"
                " VALUES (?, ?, ?, ?, ?)",
                (contact["contact_item_id"], contact["type"], contact["label"], contact["value"], contact.get("link")),
            )

        connection.execute("DELETE FROM education")
        for education in payload.get("education_list", []):
            connection.execute(
                "INSERT INTO education"
                " (education_id, university_pl, university_en, degree_pl, degree_en,"
                " location, date, description_pl, description_en)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    education["education_id"],
                    education["university_pl"],
                    education.get("university_en"),
                    education["degree_pl"],
                    education.get("degree_en"),
                    education.get("location"),
                    education["date"],
                    education.get("description_pl"),
                    education.get("description_en"),
                ),
            )

        connection.execute("DELETE FROM certifications")
        for certification in payload.get("certification_list", []):
            connection.execute(
                "INSERT INTO certifications"
                " (certification_id, name_pl, name_en, issuer, cert_id, date)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (
                    certification["certification_id"],
                    certification["name_pl"],
                    certification.get("name_en"),
                    certification.get("issuer"),
                    certification.get("cert_id"),
                    certification.get("date"),
                ),
            )

        connection.execute("DELETE FROM role_private")
        for role_private in payload.get("role_private_list", []):
            connection.execute(
                "INSERT INTO role_private (role_id, company, period_start, period_end, location)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    role_private["role_id"],
                    role_private["company_name"],
                    role_private["period_start"],
                    role_private.get("period_end"),
                    role_private.get("location"),
                ),
            )


def delete_role_private(role_id: str) -> None:
    """Usuwa prywatną połowę roli: firmę, okres i miasto."""
    with closing(connect_personal()) as connection, connection:
        connection.execute("DELETE FROM role_private WHERE role_id = ?", (role_id,))


def create_role_private(
    role_id: str,
    company_name: str,
    period_start: str,
    period_end: str | None,
    location: str | None,
) -> None:
    """Prywatna połowa nowej roli. role_id przychodzi z katalogu, nigdy od użytkownika."""
    with closing(connect_personal()) as connection, connection:
        connection.execute(
            "INSERT INTO role_private (role_id, company, period_start, period_end, location)"
            " VALUES (?, ?, ?, ?, ?)",
            (role_id, company_name, period_start, period_end, location),
        )
