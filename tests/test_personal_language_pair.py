"""Wpis w profilu musi istnieć w obu językach: żadne CV nie może dostać dziury."""

import pytest

from tests.support import seed_role_catalog
import app as console_module
from core.db import init_schema
from fixtures.seed import seed_personal_profile, seed_qualification_note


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


def _profile(client) -> dict:
    return client.get("/api/personal").get_json()


def _save(client, payload: dict):
    return client.post("/api/personal/save", json=payload)


def _assert_missing(response, field_path: str) -> None:
    assert response.status_code == 400
    assert response.get_json()["errors"] == field_path


def test_education_without_university_en_is_rejected(client):
    payload = _profile(client)
    payload["education_list"][0]["university_en"] = ""

    _assert_missing(_save(client, payload), "education_list[0].university_en")


def test_education_without_university_pl_is_rejected(client):
    payload = _profile(client)
    payload["education_list"][0]["university_pl"] = None

    _assert_missing(_save(client, payload), "education_list[0].university_pl")


def test_education_without_degree_en_is_rejected(client):
    payload = _profile(client)
    payload["education_list"][0]["degree_en"] = ""

    _assert_missing(_save(client, payload), "education_list[0].degree_en")


def test_education_without_degree_pl_is_rejected(client):
    payload = _profile(client)
    payload["education_list"][0]["degree_pl"] = "  "

    _assert_missing(_save(client, payload), "education_list[0].degree_pl")


def test_certification_without_name_en_is_rejected(client):
    payload = _profile(client)
    payload["certification_list"][0]["name_en"] = None

    _assert_missing(_save(client, payload), "certification_list[0].name_en")


def test_education_description_must_be_filled_in_both_languages(client):
    payload = _profile(client)
    payload["education_list"][0]["description_pl"] = "Specjalizacja: systemy rozproszone."
    payload["education_list"][0]["description_en"] = ""

    _assert_missing(_save(client, payload), "education_list[0].description_en")


def test_education_description_may_stay_empty_in_both_languages(client):
    payload = _profile(client)
    payload["education_list"][0]["description_pl"] = ""
    payload["education_list"][0]["description_en"] = ""

    response = _save(client, payload)

    assert response.status_code == 200
    assert response.get_json()["education_list"][0]["description_en"] == ""


def test_both_languages_survive_roundtrip(client):
    payload = _profile(client)

    assert _save(client, payload).status_code == 200

    after = _profile(client)
    assert after["education_list"][0]["university_en"] == "Gotham University"
    assert after["education_list"][0]["degree_en"] == "Master of Science in Computer Science"
    assert after["certification_list"][0]["name_en"] == "AWS Certified Solutions Architect"
