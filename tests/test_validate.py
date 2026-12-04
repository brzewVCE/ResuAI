"""Walidator i kody błędów: każdy wiersz tabeli kontraktu ma asercję."""

import copy

import pytest

import app as console_module
from core.db import connect_qualification, init_schema
from core.errors import MissingRolePrivateError
from core.merge import compose_application
from fixtures.seed import seed_personal_profile, seed_qualification_catalog
from mcp_server import dispatch_tool_call


def _valid_draft() -> dict:
    return {
        "posting_url": "https://justjoin.it/offers/backend-acme",
        "language": "pl",
        "posting_summary": "Backend do płatności: Python, PostgreSQL, Docker.",
        "experience": [
            {
                "role_id": "r_001",
                "title_presented": "Backend Developer",
                "qualification_id_list": ["q_001", "q_002"],
            }
        ],
        "skill_category_list": [
            {"category_name": "Backend", "skill_id_list": ["s_001", "s_005"]},
        ],
        "project_id_list": ["p_001"],
    }


@pytest.fixture
def seeded_home(tmp_path, monkeypatch):
    """Oba katalogi tymczasowe: żaden test nie dotyka prawdziwych wolumenów."""
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    return tmp_path


@pytest.fixture
def client(seeded_home):
    console_module.app.config.update(TESTING=True)
    return console_module.app.test_client()


def _row_count(table_name: str) -> int:
    with connect_qualification() as connection:
        return connection.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]


def test_unknown_qualification_id_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"][0]["qualification_id_list"] = ["q_001", "q_999"]

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["status"] == "error"
    assert envelope["code"] == "unknown_qualification_id"
    assert "q_999" in envelope["errors"]


def test_unknown_role_id_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"][0]["role_id"] = "r_999"

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "unknown_qualification_id"
    assert "r_999" in envelope["errors"]


def test_regulated_title_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"][0]["title_presented"] = "Adwokat"

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "regulated_title"
    assert "Adwokat" in envelope["errors"]


def test_seniority_higher_than_facts_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"][0] = {
        "role_id": "r_002",
        "title_presented": "Kierownik Działu Analiz",
        "qualification_id_list": ["q_004", "q_005"],
    }

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "seniority_mismatch"
    assert envelope["errors"] == "wymagany 4, użyty 2"


def test_language_outside_pl_en_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["language"] = "de"

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "invalid_language"
    assert envelope["errors"] == "de"


def test_missing_experience_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"] = []

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "empty_experience"


def test_role_without_facts_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"][0]["qualification_id_list"] = []

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "empty_experience"


def test_role_count_above_limit_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"] = [copy.deepcopy(draft["experience"][0]) for _ in range(7)]

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "limit_exceeded"
    assert envelope["errors"] == "max_role_count"


def test_rejected_draft_leaves_no_rows_behind(seeded_home):
    before_dict = {
        table: _row_count(table)
        for table in ("postings", "applications", "cv_versions", "cv_events")
    }
    draft = _valid_draft()
    draft["experience"][0]["qualification_id_list"] = ["q_001", "q_999"]

    dispatch_tool_call("create_application", draft)

    after_dict = {
        table: _row_count(table)
        for table in ("postings", "applications", "cv_versions", "cv_events")
    }
    assert after_dict == before_dict


def test_missing_payload_field_reports_the_field_path(seeded_home):
    draft = _valid_draft()
    draft["posting_url"] = ""

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "invalid_payload"
    assert envelope["errors"] == "posting_url"


def test_unknown_application_id_is_not_found(seeded_home):
    envelope = dispatch_tool_call("load_application", {"application_id": "01a2410b-3bd1-7cc2-abcd-da3f994eb2ea"})

    assert envelope["code"] == "application_not_found"
    assert "01a2410b-3bd1-7cc2-abcd-da3f994eb2ea" in envelope["errors"]


def test_role_without_private_row_blocks_composition(seeded_home, client):
    created = dispatch_tool_call("create_application", _valid_draft())
    payload = client.get("/api/personal").get_json()
    payload["role_private_list"] = []
    client.post("/api/personal/save", json=payload)

    with pytest.raises(MissingRolePrivateError) as error:
        compose_application(created["application_id"])

    assert error.value.code == "missing_role_private"
    assert error.value.error_list() == ["r_001"]


def test_role_used_by_application_is_refused(client):
    created = dispatch_tool_call("create_application", _valid_draft())

    response = client.post("/api/role/delete", json={"role_id": "r_001"})

    assert response.status_code == 409
    errors = response.get_json()["errors"]
    assert "r_001" in errors
    assert created["application_id"] in errors


def test_fact_used_by_application_is_refused(client):
    created = dispatch_tool_call("create_application", _valid_draft())
    payload = client.get("/api/qualification").get_json()
    payload["role_list"][0]["qualification_list"] = payload["role_list"][0]["qualification_list"][1:]

    response = client.post("/api/qualification/save", json=payload)

    assert response.status_code == 409
    errors = response.get_json()["errors"]
    assert "q_001" in errors
    assert created["application_id"] in errors


def test_missing_translation_is_reported_with_field_paths(seeded_home):
    draft = _valid_draft()
    draft["language"] = "en"
    with connect_qualification() as connection, connection:
        connection.execute("DELETE FROM qualification_translations WHERE qualification_id = 'q_001'")

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "missing_translation"
    assert "experience[0].qualification_id_list[0]" in envelope["errors"]
