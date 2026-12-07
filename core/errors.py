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


class RegulatedTitleError(ValidationError):
    code = "regulated_title"

    def __init__(self, title: str) -> None:
        super().__init__(f"regulated title: {title}")
        self.title = title

    def error_list(self) -> list[str]:
        return [self.title]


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


class ApplicationNotFoundError(NotFoundError):
    code = "application_not_found"

    def __init__(self, application_id: str) -> None:
        super().__init__(f"application not found: {application_id}")
        self.application_id = application_id

    def error_list(self) -> list[str]:
        return [self.application_id]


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


class MissingQualificationNoteError(ValidationError):
    """Brak notatki kwalifikacyjnej: agent nie ma z czego zbudować CV."""

    code = "missing_qualification_note"

    def __init__(self, note_key: str) -> None:
        super().__init__(f"missing qualification note: {note_key}")
        self.note_key = note_key

    def error_list(self) -> list[str]:
        return [self.note_key]


class MissingRoleCatalogError(ValidationError):
    """Katalog ról jest pusty: agent nie ma do czego dopisać punktów pod ofertę."""

    code = "missing_role_catalog"

    def __init__(self, catalog_kind: str) -> None:
        super().__init__(f"missing role catalog: {catalog_kind}")
        self.catalog_kind = catalog_kind

    def error_list(self) -> list[str]:
        return [self.catalog_kind]
