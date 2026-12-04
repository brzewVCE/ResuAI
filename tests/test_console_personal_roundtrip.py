"""Zapis profilu z SPA nie może zgubić firm — inaczej podgląd CV pada."""

import pytest

import app as console_module
from core.db import init_schema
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
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    console_module.app.config.update(TESTING=True)
    return console_module.app.test_client()


def test_roundtrip_of_full_profile_keeps_role_private(client):
    payload = client.get("/api/personal").get_json()

    assert client.post("/api/personal/save", json=payload).status_code == 200

    after = client.get("/api/personal").get_json()
    assert after["role_private_list"] == payload["role_private_list"]


def test_application_composes_after_profile_roundtrip(client):
    created = dispatch_tool_call("create_application", _draft())
    payload = client.get("/api/personal").get_json()
    client.post("/api/personal/save", json=payload)

    composition = compose_application(created["application_id"])

    assert composition["experience_list"][0]["company_name"] == "Wayne Enterprises"


def test_saving_profile_without_role_private_breaks_preview_loudly(client):
    created = dispatch_tool_call("create_application", _draft())
    payload = client.get("/api/personal").get_json()
    payload["role_private_list"] = []
    client.post("/api/personal/save", json=payload)

    response = client.get(f"/api/cv/{created['application_id']}?t=" + _token())

    assert response.status_code == 409
    assert response.get_json()["errors"] == "r_001"


def _token() -> str:
    from core.preview import preview_token

    return preview_token()
