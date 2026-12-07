"""HTTP konsoli: profil osobowy, notatka, lista aplikacji, health, podgląd i PDF."""

import io

import pytest

import app as console_module
from core.db import init_schema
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


def test_health_endpoint_answers_without_io(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_personal_endpoint_returns_profile(client):
    payload = client.get("/api/personal").get_json()

    assert payload["full_name"] == "Bruce Wayne"
    assert payload["contact_item_list"][0]["value"] == "bruce@wayne.example"
    assert "role_private_list" not in payload


def test_personal_save_updates_profile(client):
    payload = client.get("/api/personal").get_json()
    payload["full_name"] = "Bruce Thomas Wayne"

    response = client.post("/api/personal/save", json=payload)

    assert response.status_code == 200
    assert client.get("/api/personal").get_json()["full_name"] == "Bruce Thomas Wayne"


def test_note_endpoint_returns_seeded_note(client):
    body = client.get("/api/note").get_json()

    assert "Wayne Enterprises" in body["text"]
    assert body["updated_at"]


def test_note_save_is_visible_to_the_agent(client):
    response = client.post("/api/note/save", json={"text": "Nowe notatki o doświadczeniu."})

    assert response.status_code == 200
    assert dispatch_tool_call("load_qualification_note", {})["note"] == "Nowe notatki o doświadczeniu."


def test_empty_note_is_rejected_with_problem_json(client):
    response = client.post("/api/note/save", json={"text": "   "})

    assert response.status_code == 400
    assert response.content_type.startswith("application/problem+json")
    assert response.get_json()["errors"] == "note"


def test_application_list_carries_company_from_the_draft(client):
    dispatch_tool_call("create_application", valid_draft())

    entry = client.get("/api/application").get_json()["application_list"][0]

    assert entry["company_name"] == "Wayne Enterprises"
    assert entry["title_presented"] == "Backend Developer"


def test_photo_upload_rejects_unknown_extension(client):
    response = client.post(
        "/api/photo/upload",
        data={"photo": (io.BytesIO(b"data"), "photo.exe")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 400


def test_preview_without_token_is_not_served(client):
    response = client.get("/api/cv/01a2410b-3bd1-7cc2-abcd-da3f994eb2ea")

    assert response.status_code == 404
    assert response.content_type.startswith("application/problem+json")


def test_session_token_from_cv_token_endpoint_unlocks_the_composition(client):
    """SPA czyta token z `/api/cv-token`, gdy adres `/cv/{id}` nie ma `?t=`."""
    application_id = dispatch_tool_call("create_application", valid_draft())["application_id"]
    token = client.get("/api/cv-token").get_json()["token"]

    response = client.get(f"/api/cv/{application_id}?t={token}")

    assert response.status_code == 200
    assert response.get_json()["full_name"] == "Bruce Wayne"


def test_preview_composition_mixes_the_profile_with_placeholder_content(client):
    """Podgląd bez aplikacji: dane osobowe prawdziwe, treść agenta to atrapa."""
    token = client.get("/api/cv-token").get_json()["token"]

    payload = client.get(f"/api/cv-preview?t={token}").get_json()

    assert payload["full_name"] == "Bruce Wayne"
    assert payload["language_code"] == "pl"
    assert payload["education_list"][0]["university_pl"] == "Uniwersytet Gotham"
    assert [experience["period_start"] for experience in payload["experience_list"]] == ["2022-04", "2019-01"]
    assert "Lorem ipsum" in payload["experience_list"][0]["title_presented"]
    assert "application_id" not in payload


def test_preview_composition_without_token_is_not_served(client):
    response = client.get("/api/cv-preview")

    assert response.status_code == 404
    assert response.content_type.startswith("application/problem+json")


def test_pdf_for_unknown_application_returns_problem_json(client):
    response = client.post("/api/pdf/01a2410b-3bd1-7cc2-abcd-da3f994eb2ea")

    assert response.status_code == 404
    assert response.content_type.startswith("application/problem+json")
    assert "01a2410b-3bd1-7cc2-abcd-da3f994eb2ea" in response.get_json()["errors"]


def test_role_catalog_roundtrip_through_the_console(client):
    role_list = client.get("/api/role").get_json()["role_list"]
    assert len(role_list) == 2

    role_list[0]["company_name"] = "Wayne Enterprises Sp. z o.o."
    saved_role_list = client.post("/api/role/save", json={"role_list": role_list}).get_json()["role_list"]

    assert saved_role_list[0]["company_name"] == "Wayne Enterprises Sp. z o.o."


def test_role_without_description_is_rejected_with_problem_json(client):
    response = client.post(
        "/api/role/save",
        json={"role_list": [{"company_name": "Acme", "period_start": "2020-01", "description_text": " "}]},
    )

    assert response.status_code == 400
    assert response.content_type.startswith("application/problem+json")
    assert response.get_json()["errors"] == "role_list[0].description_text"
