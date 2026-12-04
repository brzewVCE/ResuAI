"""CV angielskie bez tłumaczenia to twardy błąd, nie ciche mieszanie języków."""

from contextlib import closing

import pytest

from core.db import connect_qualification, init_schema
from core.errors import MissingTranslationError
from core.merge import compose_application
from fixtures.seed import seed_personal_profile, seed_qualification_catalog
from mcp_server import dispatch_tool_call

ENGLISH_CI_FACT = "Introduced a CI/CD pipeline that cut deployment time from 45 to 6 minutes"


@pytest.fixture(autouse=True)
def seeded_homes(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")


def _draft(language: str) -> dict:
    return {
        "posting_url": "https://justjoin.it/offers/backend-acme",
        "language": language,
        "posting_summary": "Backend for payments.",
        "experience": [
            {
                "role_id": "r_001",
                "title_presented": "Backend Developer",
                "qualification_id_list": ["q_001", "q_002"],
            }
        ],
        "skill_category_list": [{"category_name": "Backend", "skill_id_list": ["s_001"]}],
        "project_id_list": ["p_001"],
    }


def _drop_translation(qualification_id: str) -> None:
    with closing(connect_qualification()) as connection, connection:
        connection.execute(
            "DELETE FROM qualification_translations WHERE qualification_id = ?", (qualification_id,)
        )


def test_polish_draft_never_needs_translation():
    _drop_translation("q_001")

    result = dispatch_tool_call("create_application", _draft("pl"))

    assert result["status"] == "ok"


def test_english_draft_with_full_translations_passes():
    result = dispatch_tool_call("create_application", _draft("en"))

    assert result["status"] == "ok"


def test_english_draft_without_fact_translation_fails():
    _drop_translation("q_001")

    result = dispatch_tool_call("create_application", _draft("en"))

    assert result["status"] == "error"
    assert result["code"] == "missing_translation"
    assert "experience[0].qualification_id_list[0]" in result["errors"]


def test_english_draft_without_project_translation_fails():
    with closing(connect_qualification()) as connection, connection:
        connection.execute("DELETE FROM project_translations WHERE project_id = 'p_001'")

    result = dispatch_tool_call("create_application", _draft("en"))

    assert result["status"] == "error"
    assert result["code"] == "missing_translation"
    assert "project_id_list[0]" in result["errors"]


def test_same_fact_renders_identical_text_in_two_english_applications():
    first = dispatch_tool_call("create_application", _draft("en"))
    second = dispatch_tool_call("create_application", _draft("en"))

    first_composition = compose_application(first["application_id"])
    second_composition = compose_application(second["application_id"])

    first_text = first_composition["experience_list"][0]["qualification_list"][0]["text"]
    second_text = second_composition["experience_list"][0]["qualification_list"][0]["text"]
    assert first_text == second_text == ENGLISH_CI_FACT


def test_english_composition_has_no_polish_fallback():
    created = dispatch_tool_call("create_application", _draft("en"))

    composition = compose_application(created["application_id"])

    assert composition["experience_list"][0]["qualification_list"][0]["text"] == ENGLISH_CI_FACT
    assert composition["project_list"][0]["title"] == "Billing system"


def test_translation_added_later_unblocks_next_revision():
    _drop_translation("q_001")
    assert dispatch_tool_call("create_application", _draft("en"))["status"] == "error"

    seed_qualification_catalog("bruce_wayne")
    created = dispatch_tool_call("create_application", _draft("en"))
    assert created["status"] == "ok"

    revision = dispatch_tool_call("create_cv_revision", {"application_id": created["application_id"]})

    assert revision["status"] == "ok"
    assert revision["revision"] == 2


def test_published_application_loses_preview_when_translation_disappears():
    created = dispatch_tool_call("create_application", _draft("en"))
    _drop_translation("q_001")

    with pytest.raises(MissingTranslationError):
        compose_application(created["application_id"])
