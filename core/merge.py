"""Scalanie: treść CV od agenta plus dane osobowe, których agent nie widzi.

Agent pisze doświadczenie, umiejętności i projekty. Konsola dokłada imię, kontakt, edukację,
certyfikaty i zdjęcie z `personal.db` — bez tego drugiego zbioru CV nie istnieje.
"""

from contextlib import closing

from core.application import load_application_record
from core.db import connect_personal
from core.errors import InvalidPayloadError, MissingTranslationError

# Podgląd nie ma języka do wyboru: konsola jest polska, a atrapa treści nie ma tłumaczeń.
PREVIEW_LANGUAGE_CODE = "pl"
PLACEHOLDER_SENTENCE = "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor."



def pick_language(polish_text: str | None, english_text: str | None, language_code: str) -> str:
    """Wersja językowa pola osobowego. Brak tłumaczenia to błąd, nie fallback na polski."""
    if language_code != "en":
        return polish_text or ""
    if not english_text:
        raise MissingTranslationError([polish_text or "education"])
    return english_text


def _contact_item_list(connection) -> list[dict]:
    return [
        dict(row)
        for row in connection.execute(
            "SELECT contact_item_id, type, label, value, link FROM contact_items ORDER BY type"
        )
    ]


def _education_list(connection) -> list[dict]:
    return [
        dict(row)
        for row in connection.execute(
            "SELECT education_id, university_pl, university_en, degree_pl, degree_en, location, date,"
            " description_pl, description_en"
            " FROM education ORDER BY date DESC"
        )
    ]


def _certification_list(connection) -> list[dict]:
    return [
        dict(row)
        for row in connection.execute(
            "SELECT certification_id, name_pl, name_en, issuer, cert_id, date"
            " FROM certifications ORDER BY date DESC"
        )
    ]


def merge_cv(cv_draft: dict) -> dict:
    """Kompozycja: draft agenta scalony z profilem osobowym z personal.db."""
    language_code = cv_draft["language"]

    with closing(connect_personal()) as connection:
        profile_row = connection.execute(
            "SELECT full_name, profile_picture_path FROM profile"
        ).fetchone()
        contact_item_list = _contact_item_list(connection)
        education_list = _education_list(connection)
        certification_list = _certification_list(connection)

    # Draft z poprzedniego kontraktu nie ma firmy ani punktów: mówimy to wprost, zamiast KeyError.
    for index, experience in enumerate(cv_draft["experience"]):
        for field_name in ("title_presented", "company_name", "period_start", "bullet_list"):
            if field_name not in experience:
                raise InvalidPayloadError(f"experience[{index}].{field_name}")

    # Kolejność narzuca serwer: agent dat nie widzi w katalogu, więc sortujemy po okresie.
    experience_list = sorted(
        (
            {
                "title_presented": experience["title_presented"],
                "company_name": experience["company_name"],
                "period_start": experience["period_start"],
                "period_end": experience.get("period_end"),
                "bullet_list": list(experience["bullet_list"]),
            }
            for experience in cv_draft["experience"]
        ),
        key=lambda experience: experience["period_start"],
        reverse=True,
    )

    return {
        "language_code": language_code,
        "full_name": profile_row["full_name"] if profile_row else "",
        "profile_picture_path": profile_row["profile_picture_path"] if profile_row else None,
        "contact_item_list": contact_item_list,
        "education_list": education_list,
        "certification_list": certification_list,
        "experience_list": experience_list,
        "skill_category_list": [
            {
                "category_name": category["category_name"],
                "skill_list": list(category["skill_list"]),
            }
            for category in cv_draft.get("skill_category_list") or []
        ],
        "project_list": [
            {
                "title": project["title"],
                "text": project["text"],
                "technologies": list(project["technologies"]),
            }
            for project in cv_draft.get("project_list") or []
        ],
    }


def build_placeholder_draft() -> dict:
    """Draft na podgląd: miejsca, które pisze agent, wypełnione lorem ipsum.

    Bez aplikacji konsola nie ma treści agenta, a podgląd ma pokazać układ dokumentu
    na prawdziwych danych osobowych — więc treść agenta jest atrapą, nie pustką.
    """
    return {
        "language": PREVIEW_LANGUAGE_CODE,
        "experience": [
            {
                "title_presented": "Lorem ipsum dolor",
                "company_name": "Consectetur Adipiscing",
                "period_start": "2022-04",
                "period_end": None,
                "bullet_list": [
                    PLACEHOLDER_SENTENCE,
                    "Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.",
                ],
            },
            {
                "title_presented": "Ut enim ad minim",
                "company_name": "Veniam Quis Nostrud",
                "period_start": "2019-01",
                "period_end": "2022-03",
                "bullet_list": ["Exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat."],
            },
        ],
        "skill_category_list": [
            {
                "category_name": "Lorem ipsum",
                "skill_list": ["Dolor sit", "Amet consectetur", "Adipiscing elit", "Sed do"],
            }
        ],
        "project_list": [
            {
                "title": "Tempor incididunt",
                "text": "Ut labore et dolore magna aliqua, quis nostrud exercitation ullamco.",
                "technologies": ["Labore", "Dolore", "Aliqua"],
            }
        ],
    }


def build_preview_composition() -> dict:
    """Podgląd CV bez aplikacji: dane osobowe z personal.db i atrapa treści agenta."""
    return merge_cv(build_placeholder_draft())


def compose_application(application_id: str) -> dict:
    """Kompozycja zapisanej aplikacji — źródło dla podglądu i PDF-a."""
    record = load_application_record(application_id)
    composition = merge_cv(record["cv_draft"])
    return {
        "application_id": application_id,
        "cv_version_id": record["cv_version_id"],
        "revision": record["revision"],
        **composition,
    }
