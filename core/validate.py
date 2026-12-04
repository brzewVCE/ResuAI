"""Walidacja draftu: najpierw kształt, potem reguły domenowe. Odrzucenie nie zostawia śladu."""

from core.catalog import level_for_title
from core.errors import (
    EmptyExperienceError,
    InvalidLanguageError,
    InvalidPayloadError,
    LimitExceededError,
    MissingTranslationError,
    RegulatedTitleError,
    SeniorityMismatchError,
    UnknownQualificationError,
)

LANGUAGE_LIST = ("pl", "en")

MAX_ROLE_COUNT = 6
MAX_BULLET_PER_ROLE = 6
MIN_BULLET_PER_ROLE = 2
MAX_PROJECT_COUNT = 3
MAX_SKILL_CATEGORY_COUNT = 5

REGULATED_TITLE_LIST = (
    "doradca podatkowy",
    "adwokat",
    "radca prawny",
    "biegły rewident",
    "architekt",
    "lekarz",
    "pielęgniarka",
    "farmaceuta",
)

def validate_cv_draft(cv_draft: dict, catalog: dict) -> None:
    """Przepuszcza draft albo rzuca wyjątek domenowy. Nie naprawia i nie uzupełnia."""
    _validate_shape(cv_draft)
    _validate_domain_rule(cv_draft, catalog)


def _validate_shape(cv_draft: dict) -> None:
    for field_name in ("posting_url", "posting_summary"):
        if not isinstance(cv_draft.get(field_name), str) or not cv_draft[field_name].strip():
            raise InvalidPayloadError(field_name)

    language = cv_draft.get("language", "")
    if language not in LANGUAGE_LIST:
        raise InvalidLanguageError(language)

    experience_list = cv_draft.get("experience")
    if not isinstance(experience_list, list) or not experience_list:
        raise EmptyExperienceError("experience")

    for index, experience in enumerate(experience_list):
        if not isinstance(experience, dict):
            raise InvalidPayloadError(f"experience[{index}]")
        for field_name in ("role_id", "title_presented", "qualification_id_list"):
            if field_name not in experience:
                raise InvalidPayloadError(f"experience[{index}].{field_name}")
        if not experience["qualification_id_list"]:
            raise EmptyExperienceError(f"experience[{index}].qualification_id_list")


def _validate_domain_rule(cv_draft: dict, catalog: dict) -> None:
    _validate_known_id(cv_draft, catalog)
    _validate_limit(cv_draft)
    _validate_regulated_title(cv_draft)
    _validate_seniority(cv_draft, catalog)
    _validate_translation(cv_draft, catalog)


def _validate_known_id(cv_draft: dict, catalog: dict) -> None:
    role_id_set = {role["role_id"] for role in catalog["role_list"]}
    qualification_id_set = {
        qualification["qualification_id"]
        for role in catalog["role_list"]
        for qualification in role["qualification_list"]
    }
    skill_id_set = {skill["skill_id"] for skill in catalog["skill_list"]}
    project_id_set = {project["project_id"] for project in catalog["project_list"]}

    used_id_list = [experience["role_id"] for experience in cv_draft["experience"]]
    used_id_list += [
        qualification_id
        for experience in cv_draft["experience"]
        for qualification_id in experience["qualification_id_list"]
    ]
    used_id_list += [
        skill_id
        for category in cv_draft.get("skill_category_list", [])
        for skill_id in category.get("skill_id_list", [])
    ]
    used_id_list += list(cv_draft.get("project_id_list", []))

    known_id_set = role_id_set | qualification_id_set | skill_id_set | project_id_set
    unknown_id_list = sorted(set(used_id_list) - known_id_set)
    if unknown_id_list:
        raise UnknownQualificationError(unknown_id_list)


def _validate_limit(cv_draft: dict) -> None:
    if len(cv_draft["experience"]) > MAX_ROLE_COUNT:
        raise LimitExceededError("max_role_count")
    for experience in cv_draft["experience"]:
        bullet_count = len(experience["qualification_id_list"])
        if bullet_count > MAX_BULLET_PER_ROLE:
            raise LimitExceededError("max_bullet_per_role")
        if bullet_count < MIN_BULLET_PER_ROLE:
            raise LimitExceededError("min_bullet_per_role")
    if len(cv_draft.get("skill_category_list", [])) > MAX_SKILL_CATEGORY_COUNT:
        raise LimitExceededError("max_skill_category_count")
    if len(cv_draft.get("project_id_list", [])) > MAX_PROJECT_COUNT:
        raise LimitExceededError("max_project_count")


def _validate_regulated_title(cv_draft: dict) -> None:
    for experience in cv_draft["experience"]:
        title = experience["title_presented"].lower()
        if any(regulated in title for regulated in REGULATED_TITLE_LIST):
            raise RegulatedTitleError(experience["title_presented"])


def _claimed_level(title: str) -> int:
    return level_for_title(title)


def _validate_seniority(cv_draft: dict, catalog: dict) -> None:
    level_by_qualification_dict = {
        qualification["qualification_id"]: qualification["level"]
        for role in catalog["role_list"]
        for qualification in role["qualification_list"]
    }
    for experience in cv_draft["experience"]:
        claimed_level = _claimed_level(experience["title_presented"])
        used_level = max(
            level_by_qualification_dict[qualification_id]
            for qualification_id in experience["qualification_id_list"]
        )
        if claimed_level > used_level:
            raise SeniorityMismatchError(claimed_level, used_level)


def _validate_translation(cv_draft: dict, catalog: dict) -> None:
    """CV w języku obcym nie może pokazać pola, którego nikt nie przetłumaczył."""
    if cv_draft["language"] != "en":
        return

    qualification_by_id_dict = {
        qualification["qualification_id"]: qualification
        for role in catalog["role_list"]
        for qualification in role["qualification_list"]
    }
    project_by_id_dict = {project["project_id"]: project for project in catalog["project_list"]}

    missing_path_list = [
        f"experience[{experience_index}].qualification_id_list[{fact_index}]"
        for experience_index, experience in enumerate(cv_draft["experience"])
        for fact_index, qualification_id in enumerate(experience["qualification_id_list"])
        if not qualification_by_id_dict[qualification_id].get("text_en")
    ]
    missing_path_list += [
        f"project_id_list[{project_index}]"
        for project_index, project_id in enumerate(cv_draft.get("project_id_list", []))
        if not project_by_id_dict[project_id].get("title_en") or not project_by_id_dict[project_id].get("text_en")
    ]

    if missing_path_list:
        raise MissingTranslationError(missing_path_list)
