"""Walidacja draftu: agent pisze treść CV, więc sprawdzamy kształt i granice, nie identyfikatory."""

from core.errors import (
    EmptyExperienceError,
    InvalidLanguageError,
    InvalidPayloadError,
    LimitExceededError,
    RegulatedTitleError,
)

LANGUAGE_LIST = ("pl", "en")

MAX_ROLE_COUNT = 6
MAX_BULLET_PER_ROLE = 6
MIN_BULLET_PER_ROLE = 2
MAX_PROJECT_COUNT = 3
MAX_SKILL_CATEGORY_COUNT = 5
MAX_SKILL_PER_CATEGORY = 12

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


def validate_cv_draft(cv_draft: dict) -> None:
    """Przepuszcza draft albo rzuca wyjątek domenowy. Nie naprawia i nie uzupełnia."""
    _validate_shape(cv_draft)
    _validate_limit(cv_draft)
    _validate_regulated_title(cv_draft)


def _require_text(entry: dict, key: str, path: str) -> str:
    value = entry.get(key)
    if not isinstance(value, str) or not value.strip():
        raise InvalidPayloadError(f"{path}.{key}" if path else key)
    return value.strip()


def _require_text_list(entry: dict, key: str, path: str) -> list[str]:
    value = entry.get(key)
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
        raise InvalidPayloadError(f"{path}.{key}")
    return [item.strip() for item in value]


def _require_optional_text(entry: dict, key: str, path: str) -> str | None:
    value = entry.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise InvalidPayloadError(f"{path}.{key}")
    return value.strip() or None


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
        path = f"experience[{index}]"
        if not isinstance(experience, dict):
            raise InvalidPayloadError(path)
        _require_text(experience, "title_presented", path)
        _require_text(experience, "company_name", path)
        _require_text(experience, "period_start", path)
        _require_optional_text(experience, "period_end", path)
        bullet_list = _require_text_list(experience, "bullet_list", path)
        if not bullet_list:
            raise EmptyExperienceError(f"{path}.bullet_list")

    for index, category in enumerate(cv_draft.get("skill_category_list") or []):
        path = f"skill_category_list[{index}]"
        if not isinstance(category, dict):
            raise InvalidPayloadError(path)
        _require_text(category, "category_name", path)
        skill_list = _require_text_list(category, "skill_list", path)
        if not skill_list:
            raise EmptyExperienceError(f"{path}.skill_list")

    for index, project in enumerate(cv_draft.get("project_list") or []):
        path = f"project_list[{index}]"
        if not isinstance(project, dict):
            raise InvalidPayloadError(path)
        _require_text(project, "title", path)
        _require_text(project, "text", path)
        _require_text_list(project, "technologies", path)


def _validate_limit(cv_draft: dict) -> None:
    if len(cv_draft["experience"]) > MAX_ROLE_COUNT:
        raise LimitExceededError("max_role_count")

    for index, experience in enumerate(cv_draft["experience"]):
        bullet_count = len(experience["bullet_list"])
        if bullet_count > MAX_BULLET_PER_ROLE:
            raise LimitExceededError("max_bullet_per_role")
        if bullet_count < MIN_BULLET_PER_ROLE:
            raise LimitExceededError(f"experience[{index}].min_bullet_per_role")

    skill_category_list = cv_draft.get("skill_category_list") or []
    if len(skill_category_list) > MAX_SKILL_CATEGORY_COUNT:
        raise LimitExceededError("max_skill_category_count")
    for index, category in enumerate(skill_category_list):
        if len(category["skill_list"]) > MAX_SKILL_PER_CATEGORY:
            raise LimitExceededError(f"skill_category_list[{index}].max_skill_per_category")

    if len(cv_draft.get("project_list") or []) > MAX_PROJECT_COUNT:
        raise LimitExceededError("max_project_count")


def _validate_regulated_title(cv_draft: dict) -> None:
    for experience in cv_draft["experience"]:
        title = experience["title_presented"].lower()
        if any(regulated in title for regulated in REGULATED_TITLE_LIST):
            raise RegulatedTitleError(experience["title_presented"])
