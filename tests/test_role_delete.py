"""Kasowanie roli: usuwa firmę z profilu i rolę z katalogu, ale nie psuje zapisanych aplikacji."""

import pytest

import app as console_module
from core.catalog import load_qualification_catalog
from core.db import init_schema
from core.personal import load_personal_profile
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
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    console_module.app.config.update(TESTING=True)
    return console_module.app.test_client()


def _role_id_set() -> set[str]:
    return {role["role_id"] for role in load_qualification_catalog()["role_list"]}


def _private_role_id_set() -> set[str]:
    return {role["role_id"] for role in load_personal_profile()["role_private_list"]}


def test_unused_role_disappears_from_catalog_and_profile(client):
    assert "r_002" in _role_id_set()

    response = client.post("/api/role/delete", json={"role_id": "r_002"})

    assert response.status_code == 200
    assert "r_002" not in _role_id_set()
    assert "r_002" not in _private_role_id_set()


def test_role_used_by_saved_application_is_protected(client):
    created = dispatch_tool_call("create_application", _draft())

    response = client.post("/api/role/delete", json={"role_id": "r_001"})

    assert response.status_code == 409
    errors = response.get_json()["errors"]
    assert "r_001" in errors
    assert created["application_id"] in errors
    assert "r_001" in _role_id_set()
    assert "r_001" in _private_role_id_set()


def test_missing_role_id_is_rejected(client):
    response = client.post("/api/role/delete", json={})

    assert response.status_code == 400
    assert response.get_json()["errors"] == "role_id"
