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
