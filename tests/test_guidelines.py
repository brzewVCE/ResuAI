"""Wytyczne stylu: jeden tekst dla obu języków, twardy błąd gdy pusty, hash przy rewizji."""

import pytest

from core.application import create_application_record, create_cv_revision
from core.db import connect_qualification, init_schema
from core.errors import InvalidLanguageError, MissingGuidelinesError
from core.guidelines import (
    DEFAULT_STYLE_TEXT,
    guidelines_hash_text,
    load_guidelines_for_console,
    load_writing_guidelines,
    save_writing_guidelines,
)
from fixtures.seed import seed_qualification_catalog
from mcp_server import dispatch_tool_call


def _draft() -> dict:
    return {
        "posting_url": "https://justjoin.it/offers/backend-acme",
        "language": "pl",
        "posting_summary": "Backend do płatności.",
        "experience": [
            {"role_id": "r_001", "title_presented": "Backend Developer", "qualification_id_list": ["q_001", "q_002"]}
        ],
        "skill_category_list": [{"category_name": "Backend", "skill_id_list": ["s_001"]}],
        "project_id_list": ["p_001"],
    }


def test_default_style_is_seeded_and_shared_by_both_languages():
    init_schema()

    polish = load_writing_guidelines("pl")
    english = load_writing_guidelines("en")

    assert polish["guidelines"] == english["guidelines"] == DEFAULT_STYLE_TEXT
    assert "## Bullet" in polish["guidelines"]


def test_context_is_optional_and_empty_by_default():
    init_schema()

    assert load_writing_guidelines("pl")["context"] == ""


def test_unsupported_language_raises_domain_error():
    init_schema()

    with pytest.raises(InvalidLanguageError) as raised:
        load_writing_guidelines("de")

    assert raised.value.code == "invalid_language"
    assert raised.value.language == "de"


def test_empty_style_is_a_hard_error():
    init_schema()
    with connect_qualification() as connection, connection:
        connection.execute("UPDATE writing_guidelines SET text = '   ' WHERE guidelines_kind = 'style'")

    with pytest.raises(MissingGuidelinesError) as raised:
        load_writing_guidelines("pl")

    assert raised.value.code == "missing_guidelines"
    assert raised.value.error_list() == ["style"]


def test_tool_returns_style_context_and_hash():
    init_schema()

    envelope = dispatch_tool_call("load_writing_guidelines", {"language": "en"})

    assert envelope["status"] == "ok"
    assert envelope["language"] == "en"
    assert envelope["guidelines_hash"] == guidelines_hash_text(DEFAULT_STYLE_TEXT, "")


def test_console_roundtrip_changes_hash():
    init_schema()
    before = load_writing_guidelines("pl")["guidelines_hash"]

    save_writing_guidelines("Moje notatki o stylu.", "Kontekst: backend w fintechu.")
    after = load_guidelines_for_console()

    assert after["style_text"] == "Moje notatki o stylu."
    assert after["context_text"] == "Kontekst: backend w fintechu."
    assert load_writing_guidelines("pl")["guidelines_hash"] != before


def test_saving_empty_style_is_refused():
    init_schema()

    with pytest.raises(MissingGuidelinesError):
        save_writing_guidelines("  ", "")


def test_application_and_revision_store_the_guidelines_hash():
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    expected_hash = load_writing_guidelines("pl")["guidelines_hash"]

    created = create_application_record(_draft())
    revision = create_cv_revision(created["application_id"])

    with connect_qualification() as connection:
        hash_by_version_dict = {
            row["cv_version_id"]: row["guidelines_hash"]
            for row in connection.execute("SELECT cv_version_id, guidelines_hash FROM cv_versions")
        }

    assert hash_by_version_dict[created["cv_version_id"]] == expected_hash
    assert hash_by_version_dict[revision["cv_version_id"]] == expected_hash
