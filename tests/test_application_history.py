"""Historia aplikacji: co poszło, w jakim języku i co się od tego czasu zmieniło."""

import json

import pytest

from core.application import load_application_record, save_composition
from core.db import connect_qualification, init_schema
from fixtures.seed import seed_personal_profile, seed_qualification_catalog
from mcp_server import dispatch_tool_call


def _draft() -> dict:
    return {
        "posting_url": "https://justjoin.it/offers/backend-acme",
        "language": "pl",
        "posting_summary": "Backend do płatności.",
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


@pytest.fixture
def saved(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    return dispatch_tool_call("create_application", _draft())


def test_list_returns_saved_application_without_company(saved):
    envelope = dispatch_tool_call("find_application_list", {})

    assert envelope["status"] == "ok"
    entry = envelope["application_list"][0]
    assert entry["application_id"] == saved["application_id"]
    assert entry["language_code"] == "pl"
    assert entry["title_presented"] == "Backend Developer"
    assert entry["posting_url"] == "https://justjoin.it/offers/backend-acme"
    assert entry["saved_at"].endswith("+00:00")
    assert "company_name" not in json.dumps(envelope)


def test_list_is_empty_on_fresh_database(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()

    assert dispatch_tool_call("find_application_list", {})["application_list"] == []


def test_load_returns_draft_and_revision(saved):
    envelope = dispatch_tool_call("load_application", {"application_id": saved["application_id"]})

    assert envelope["status"] == "ok"
    assert envelope["revision"] == 1
    assert envelope["cv_draft"] == _draft()
    assert envelope["removed_fact_list"] == []
    assert envelope["changed_fact_list"] == []


def test_unknown_application_is_reported_by_tool(saved):
    envelope = dispatch_tool_call("load_application", {"application_id": "0193f2d0-0000-7000-8000-000000000000"})

    assert envelope["status"] == "error"
    assert envelope["code"] == "application_not_found"


def test_changed_fact_text_is_diffed_against_stored_composition(saved):
    record = load_application_record(saved["application_id"])
    save_composition(
        record["cv_version_id"],
        {
            "experience_list": [
                {
                    "role_id": "r_001",
                    "qualification_list": [{"qualification_id": "q_001", "text": "Stara treść faktu"}],
                }
            ]
        },
    )
    with connect_qualification() as connection:
        connection.execute(
            "UPDATE qualifications SET text_pl = ? WHERE qualification_id = ?",
            ("Nowa treść faktu", "q_001"),
        )
        connection.commit()

    envelope = dispatch_tool_call("load_application", {"application_id": saved["application_id"]})

    changed = envelope["changed_fact_list"][0]
    assert changed["qualification_id"] == "q_001"
    assert changed["text_then"] == "Stara treść faktu"
    assert changed["text_now"] == "Nowa treść faktu"


def test_fact_removed_from_database_is_listed(saved):
    record = load_application_record(saved["application_id"])
    save_composition(
        record["cv_version_id"],
        {
            "experience_list": [
                {
                    "role_id": "r_001",
                    "qualification_list": [{"qualification_id": "q_001", "text": "Wdrożył CI/CD"}],
                }
            ]
        },
    )
    with connect_qualification() as connection:
        connection.execute("DELETE FROM qualifications WHERE qualification_id = 'q_001'")
        connection.commit()

    envelope = dispatch_tool_call("load_application", {"application_id": saved["application_id"]})

    removed = envelope["removed_fact_list"][0]
    assert removed["qualification_id"] == "q_001"
    assert removed["text"] == "Wdrożył CI/CD"
