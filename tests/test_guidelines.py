"""Wytyczne stylu: treść reguł per język, czytana z core/writing_guidelines."""

import pytest

from core.errors import InvalidLanguageError
from core.guidelines import load_writing_guidelines


def test_polish_guidelines_cover_bullets_title_and_skills():
    guidelines = load_writing_guidelines("pl")

    assert "## Bullet" in guidelines
    assert "## Tytuł prezentowany" in guidelines
    assert "## Umiejętności" in guidelines


def test_english_guidelines_are_english_not_polish():
    guidelines = load_writing_guidelines("en")

    assert "## Presented title" in guidelines
    assert "## Skills" in guidelines
    assert "## Tytuł prezentowany" not in guidelines


def test_unsupported_language_raises_domain_error():
    with pytest.raises(InvalidLanguageError) as raised:
        load_writing_guidelines("de")

    assert raised.value.code == "invalid_language"
    assert raised.value.language == "de"
