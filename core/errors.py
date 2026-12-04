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
