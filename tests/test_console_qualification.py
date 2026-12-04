"""Edytor kwalifikacji: to samo, co czyta agent, tylko zapisywalne z konsoli."""

import pytest

import app as console_module
from core.catalog import load_qualification_catalog
from core.db import init_schema
from fixtures.seed import seed_personal_profile, seed_qualification_catalog
from mcp_server import dispatch_tool_call


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    console_module.app.config.update(TESTING=True)
    return console_module.app.test_client()


def _editor_payload(client) -> dict:
    return client.get("/api/qualification").get_json()


def test_editor_reads_exactly_what_the_agent_reads(client):
    assert _editor_payload(client) == load_qualification_catalog()


def test_saved_fact_is_visible_to_agent_without_restart(client):
    payload = _editor_payload(client)
    payload["role_list"][0]["qualification_list"][0]["text"] = "Skrócił wdrożenia z 45 do 6 minut"

    assert client.post("/api/qualification/save", json=payload).status_code == 200

    catalog = load_qualification_catalog()
    assert catalog["role_list"][0]["qualification_list"][0]["text"] == "Skrócił wdrożenia z 45 do 6 minut"


def test_new_role_and_fact_get_server_ids(client):
    payload = _editor_payload(client)
    payload["role_list"].append(
        {
            "role_id": "",
            "title_official": "Data Engineer",
            "seniority_level": 2,
            "qualification_list": [
                {"qualification_id": "", "text": "Zbudował hurtownię danych.", "tag_list": ["data"], "level": 2}
            ],
        }
    )

    assert client.post("/api/qualification/save", json=payload).status_code == 200

    catalog = load_qualification_catalog()
    added_role = catalog["role_list"][-1]
    assert added_role["title_official"] == "Data Engineer"
    assert len(added_role["role_id"]) == 36
    assert len(added_role["qualification_list"][0]["qualification_id"]) == 36


def test_roundtrip_keeps_ids_and_levels(client):
    payload = _editor_payload(client)

    assert client.post("/api/qualification/save", json=payload).status_code == 200

    assert load_qualification_catalog() == payload


def test_empty_fact_text_is_rejected(client):
    payload = _editor_payload(client)
    payload["role_list"][0]["qualification_list"][0]["text"] = "  "

    response = client.post("/api/qualification/save", json=payload)

    assert response.status_code == 400
    assert response.get_json()["errors"] == "role_list[0].qualification_list[0].text"


def test_bad_tag_list_is_rejected(client):
    payload = _editor_payload(client)
    payload["skill_list"][0]["tag_list"] = "backend"

    response = client.post("/api/qualification/save", json=payload)

    assert response.status_code == 400
    assert response.get_json()["errors"] == "skill_list[0].tag_list"


def test_missing_title_is_rejected(client):
    payload = _editor_payload(client)
    payload["role_list"][0]["title_official"] = ""

    response = client.post("/api/qualification/save", json=payload)

    assert response.status_code == 400
    assert response.get_json()["errors"] == "role_list[0].title_official"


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


def test_deleting_a_fact_used_by_a_saved_application_is_refused(client):
    created = dispatch_tool_call("create_application", _draft())
    payload = _editor_payload(client)
    payload["role_list"][0]["qualification_list"] = payload["role_list"][0]["qualification_list"][1:]

    response = client.post("/api/qualification/save", json=payload)

    assert response.status_code == 409
    assert "q_001" in response.get_json()["errors"]
    assert created["application_id"] in response.get_json()["errors"]
    assert load_qualification_catalog()["role_list"][0]["qualification_list"][0]["qualification_id"] == "q_001"


def test_deleting_a_skill_used_by_a_saved_application_is_refused(client):
    dispatch_tool_call("create_application", _draft())
    payload = _editor_payload(client)
    payload["skill_list"] = []

    response = client.post("/api/qualification/save", json=payload)

    assert response.status_code == 409
    assert "s_001" in response.get_json()["errors"]
