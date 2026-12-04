"""Kompozycja zapisanej aplikacji: podgląd czyta draft z bazy, nie od agenta."""

import pytest

from core.db import init_schema
from core.errors import ApplicationNotFoundError
from core.merge import compose_application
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
def saved_application(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    return dispatch_tool_call("create_application", _draft())


def test_create_application_returns_preview_url(saved_application):
    assert saved_application["status"] == "ok"
    assert f"/cv/{saved_application['application_id']}?t=" in saved_application["preview_url"]


def test_composition_of_saved_application_carries_personal_data(saved_application):
    composition = compose_application(saved_application["application_id"])

    assert composition["full_name"] == "Bruce Wayne"
    assert composition["experience_list"][0]["company_name"] == "Wayne Enterprises"


def test_unknown_application_is_reported(saved_application):
    with pytest.raises(ApplicationNotFoundError) as raised:
        compose_application("0193f2d0-0000-7000-8000-000000000000")

    assert raised.value.code == "application_not_found"
