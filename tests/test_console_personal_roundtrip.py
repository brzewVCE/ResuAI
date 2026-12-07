"""Zapis profilu z SPA i kompozycja CV po zapisie."""

import pytest

import app as console_module
from core.db import init_schema
from core.merge import compose_application
from fixtures.seed import seed_personal_profile, seed_qualification_note
from mcp_server import dispatch_tool_call
from tests.support import seed_role_catalog, valid_draft


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_role_catalog()
    seed_qualification_note("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    console_module.app.config.update(TESTING=True)
    return console_module.app.test_client()


def test_roundtrip_of_full_profile_keeps_every_section(client):
    payload = client.get("/api/personal").get_json()

    assert client.post("/api/personal/save", json=payload).status_code == 200

    after = client.get("/api/personal").get_json()
    assert after == payload


def test_application_composes_after_profile_roundtrip(client):
    created = dispatch_tool_call("create_application", valid_draft())
    payload = client.get("/api/personal").get_json()
    client.post("/api/personal/save", json=payload)

    composition = compose_application(created["application_id"])

    assert composition["full_name"] == "Bruce Wayne"
    assert composition["experience_list"][0]["company_name"] == "Wayne Enterprises"


def test_container_role_name_comes_from_the_draft_not_the_profile(client):
    dispatch_tool_call("create_application", valid_draft())

    entry = client.get("/api/application").get_json()["application_list"][0]

    assert entry["company_name"] == "Wayne Enterprises"
    assert entry["title_presented"] == "Backend Developer"
