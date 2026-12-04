"""Wyjątki domenowe: kod maszynowy, komunikat po angielsku, pola ze szczegółami."""


class ResuaiError(Exception):
    """Baza rodziny błędów domenowych. `code` widzi agent, `message` idzie do logu."""

    code = "internal"
    status = 500

    def error_list(self) -> list[str]:
        """Szczegóły błędu w postaci listy, do pola `errors` w kopercie."""
        return []


class ValidationError(ResuaiError):
    code = "validation_failed"
    status = 400


class ConflictError(ResuaiError):
    code = "conflict"
    status = 409


class NotFoundError(ResuaiError):
    code = "not_found"
    status = 404


class RenderError(ResuaiError):
    code = "render_failed"
    status = 500

    def __init__(self, detail: str) -> None:
        super().__init__(f"render failed: {detail}")
        self.detail = detail

    def error_list(self) -> list[str]:
        return [self.detail]


class InvalidLanguageError(ValidationError):
    code = "invalid_language"

    def __init__(self, language: str) -> None:
        super().__init__(f"unsupported language: {language}")
        self.language = language

    def error_list(self) -> list[str]:
        return [self.language]


class InvalidPayloadError(ValidationError):
    code = "invalid_payload"

    def __init__(self, field_path: str) -> None:
        super().__init__(f"missing or malformed field: {field_path}")
        self.field_path = field_path

    def error_list(self) -> list[str]:
        return [self.field_path]


class UnknownQualificationError(ValidationError):
    code = "unknown_qualification_id"

    def __init__(self, unknown_id_list: list[str]) -> None:
        super().__init__(f"unknown ids: {unknown_id_list}")
        self.unknown_id_list = unknown_id_list

    def error_list(self) -> list[str]:
        return list(self.unknown_id_list)


class RegulatedTitleError(ValidationError):
    code = "regulated_title"

    def __init__(self, title: str) -> None:
        super().__init__(f"regulated title: {title}")
        self.title = title

    def error_list(self) -> list[str]:
        return [self.title]


class SeniorityMismatchError(ValidationError):
    code = "seniority_mismatch"

    def __init__(self, required_level: int, used_level: int) -> None:
        super().__init__(f"required level {required_level}, used {used_level}")
        self.required_level = required_level
        self.used_level = used_level

    def error_list(self) -> list[str]:
        return [f"wymagany {self.required_level}, użyty {self.used_level}"]


class EmptyExperienceError(ValidationError):
    code = "empty_experience"

    def __init__(self, field_path: str) -> None:
        super().__init__(f"empty experience at: {field_path}")
        self.field_path = field_path

    def error_list(self) -> list[str]:
        return [self.field_path]


class LimitExceededError(ValidationError):
    code = "limit_exceeded"

    def __init__(self, threshold_name: str) -> None:
        super().__init__(f"limit exceeded: {threshold_name}")
        self.threshold_name = threshold_name

    def error_list(self) -> list[str]:
        return [self.threshold_name]


class MissingRolePrivateError(ConflictError):
    """Rola istnieje w bazie kwalifikacji, ale nie ma wiersza w personal.db."""

    code = "missing_role_private"

    def __init__(self, role_id: str) -> None:
        super().__init__(f"missing private row for role: {role_id}")
        self.role_id = role_id

    def error_list(self) -> list[str]:
        return [self.role_id]


class ApplicationNotFoundError(NotFoundError):
    code = "application_not_found"

    def __init__(self, application_id: str) -> None:
        super().__init__(f"application not found: {application_id}")
        self.application_id = application_id

    def error_list(self) -> list[str]:
        return [self.application_id]


class RoleInUseError(ConflictError):
    """Rola jest użyta w zapisanej aplikacji — usunięcie złamałoby niezmienny rekord."""

    code = "role_in_use"

    def __init__(self, role_id: str, application_id_list: list[str]) -> None:
        super().__init__(f"role in use: {role_id}")
        self.role_id = role_id
        self.application_id_list = application_id_list

    def error_list(self) -> list[str]:
        return [self.role_id, *self.application_id_list]


class QualificationInUseError(ConflictError):
    """Wpis katalogu jest wskazany przez zapisaną aplikację — kasowanie złamałoby rekord."""

    code = "qualification_in_use"

    def __init__(self, missing_id_list: list[str], application_id_list: list[str]) -> None:
        super().__init__(f"catalog entries in use: {missing_id_list}")
        self.missing_id_list = missing_id_list
        self.application_id_list = application_id_list

    def error_list(self) -> list[str]:
        return [*self.missing_id_list, *self.application_id_list]


class MissingTranslationError(ValidationError):
    """CV w języku, w którym brakuje tłumaczenia pokazanego pola. Twardy błąd, nie ostrzeżenie."""

    code = "missing_translation"

    def __init__(self, field_path_list: list[str]) -> None:
        super().__init__(f"missing translation: {field_path_list}")
        self.field_path_list = field_path_list

    def error_list(self) -> list[str]:
        return list(self.field_path_list)


class MissingGuidelinesError(ValidationError):
    """Brak tekstu wytycznych: agent pisałby bez reguł, więc dostaje twardy błąd."""

    code = "missing_guidelines"

    def __init__(self, guidelines_kind: str) -> None:
        super().__init__(f"missing guidelines: {guidelines_kind}")
        self.guidelines_kind = guidelines_kind

    def error_list(self) -> list[str]:
        return [self.guidelines_kind]
