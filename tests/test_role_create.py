"""Nowa firma: rola powstaje w katalogu z UUID, a firma w profilu — obie strony naraz."""

import pytest

import app as console_module
from core.catalog import load_qualification_catalog
from core.db import init_schema
from core.personal import load_personal_profile
from fixtures.seed import seed_personal_profile, seed_qualification_catalog


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    console_module.app.config.update(TESTING=True)
    return console_module.app.test_client()


def _new_role_payload() -> dict:
    return {
        "title_official": "Senior Backend Developer",
        "company_name": "Acme",
        "period_start": "2024-01",
        "period_end": None,
        "location": "Warszawa",
    }


def test_new_role_lands_in_catalog_and_profile(client):
    response = client.post("/api/role/create", json=_new_role_payload())

    assert response.status_code == 200
    created = response.get_json()["role_private_list"][-1]

    catalog = load_qualification_catalog()
    role = next(role for role in catalog["role_list"] if role["role_id"] == created["role_id"])
    assert role["title_official"] == "Senior Backend Developer"
    assert role["seniority_level"] == 3
    assert role["qualification_list"] == []
    assert created["company_name"] == "Acme"
    assert created["location"] == "Warszawa"
    assert len(created["role_id"]) == 36
    assert created["role_id"].startswith("019") or created["role_id"].startswith("01a")


def test_new_role_gets_next_sort_order(client):
    client.post("/api/role/create", json=_new_role_payload())

    role_id_list = [role["role_id"] for role in load_qualification_catalog()["role_list"]]

    assert role_id_list[0] == "r_001"
    assert role_id_list[-1] != "r_002"


def test_missing_title_is_rejected(client):
    payload = _new_role_payload()
    payload["title_official"] = "  "

    response = client.post("/api/role/create", json=payload)

    assert response.status_code == 400
    assert response.get_json()["errors"] == "title_official"


def test_missing_company_is_rejected(client):
    payload = _new_role_payload()
    payload["company_name"] = ""

    response = client.post("/api/role/create", json=payload)

    assert response.status_code == 400
    assert response.get_json()["errors"] == "company_name"
    assert len(load_personal_profile()["role_private_list"]) == 2
