"""Scalanie: jedyny moduł, który łączy role_id ze światem człowieka (personal.db)."""

from contextlib import closing

from core.application import load_application_record
from core.catalog import load_qualification_catalog
from core.db import connect_personal
from core.errors import MissingRolePrivateError, MissingTranslationError


def _contact_item_list(connection) -> list[dict]:
    return [
        {
            "contact_item_id": row["contact_item_id"],
            "type": row["type"],
            "label": row["label"],
            "value": row["value"],
            "link": row["link"],
        }
        for row in connection.execute(
            "SELECT contact_item_id, type, label, value, link FROM contact_items ORDER BY type"
        )
    ]


def _education_list(connection) -> list[dict]:
    return [
        {
            "education_id": row["education_id"],
            "university_pl": row["university_pl"],
            "university_en": row["university_en"],
            "degree_pl": row["degree_pl"],
            "degree_en": row["degree_en"],
            "location": row["location"],
            "date": row["date"],
            "description_pl": row["description_pl"],
            "description_en": row["description_en"],
        }
        for row in connection.execute(
            "SELECT education_id, university_pl, university_en, degree_pl, degree_en,"
            " location, date, description_pl, description_en"
            " FROM education ORDER BY date DESC"
        )
    ]


def _certification_list(connection) -> list[dict]:
    return [
        {
            "certification_id": row["certification_id"],
            "name_pl": row["name_pl"],
            "name_en": row["name_en"],
            "issuer": row["issuer"],
            "cert_id": row["cert_id"],
            "date": row["date"],
        }
        for row in connection.execute(
            "SELECT certification_id, name_pl, name_en, issuer, cert_id, date"
            " FROM certifications ORDER BY date DESC"
        )
    ]


def _role_private_by_id(connection) -> dict[str, dict]:
    return {
        row["role_id"]: {
            "company_name": row["company"],
            "period_start": row["period_start"],
            "period_end": row["period_end"],
            "location": row["location"],
        }
        for row in connection.execute(
            "SELECT role_id, company, period_start, period_end, location FROM role_private"
        )
    }


def _fact_text(qualification: dict, language_code: str) -> str:
    """Brak tłumaczenia to błąd: EN nigdy nie pokazuje polskiego tekstu jako fallbacku."""
    if language_code != "en":
        return qualification["text"]
    text_en = qualification.get("text_en")
    if not text_en:
        raise MissingTranslationError([qualification["qualification_id"]])
    return text_en


def _project_field(project: dict, field_name: str, language_code: str) -> str:
    if language_code != "en":
        return project[field_name]
    translated = project.get(f"{field_name}_en")
    if not translated:
        raise MissingTranslationError([project["project_id"]])
    return translated


def merge_cv(cv_draft: dict) -> dict:
    """Kompozycja gotowa do renderu: draft + dane kwalifikacyjne + dane osobowe."""
    catalog = load_qualification_catalog()
    text_by_qualification_dict = {
        qualification["qualification_id"]: qualification
        for role in catalog["role_list"]
        for qualification in role["qualification_list"]
    }
    skill_by_id_dict = {skill["skill_id"]: skill for skill in catalog["skill_list"]}
    project_by_id_dict = {project["project_id"]: project for project in catalog["project_list"]}

    with closing(connect_personal()) as connection:
        profile_row = connection.execute(
            "SELECT full_name, profile_picture_path FROM profile"
        ).fetchone()
        role_private_by_id_dict = _role_private_by_id(connection)
        contact_item_list = _contact_item_list(connection)
        education_list = _education_list(connection)
        certification_list = _certification_list(connection)

    experience_list = []
    for experience in cv_draft["experience"]:
        role_private = role_private_by_id_dict.get(experience["role_id"])
        if role_private is None:
            raise MissingRolePrivateError(experience["role_id"])

        experience_list.append(
            {
                "role_id": experience["role_id"],
                "title_presented": experience["title_presented"],
                **role_private,
                "qualification_list": [
                    {
                        "qualification_id": qualification_id,
                        "text": _fact_text(text_by_qualification_dict[qualification_id], cv_draft["language"]),
                    }
                    for qualification_id in experience["qualification_id_list"]
                ],
            }
        )

    # Kolejność narzuca serwer: agent dat nie widzi, więc nie może przestawić chronologii.
    experience_list.sort(key=lambda role: role["period_start"], reverse=True)

    return {
        "language_code": cv_draft["language"],
        "full_name": profile_row["full_name"],
        "profile_picture_path": profile_row["profile_picture_path"],
        "contact_item_list": contact_item_list,
        "education_list": education_list,
        "certification_list": certification_list,
        "experience_list": experience_list,
        "skill_category_list": [
            {
                "category_name": category["category_name"],
                "skill_list": [
                    skill_by_id_dict[skill_id]["name"] for skill_id in category["skill_id_list"]
                ],
            }
            for category in cv_draft.get("skill_category_list", [])
        ],
        "project_list": [
            {
                "project_id": project_id,
                "title": _project_field(project_by_id_dict[project_id], "title", cv_draft["language"]),
                "text": _project_field(project_by_id_dict[project_id], "text", cv_draft["language"]),
                "technologies": project_by_id_dict[project_id]["technologies"],
            }
            for project_id in cv_draft.get("project_id_list", [])
        ],
    }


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
