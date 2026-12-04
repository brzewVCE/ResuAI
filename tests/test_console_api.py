"""HTTP konsoli: profil osobowy, lista aplikacji, health, zdjęcie."""

import io

import pytest

import app as console_module
from core.db import init_schema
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


def test_health_endpoint_answers_without_io(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_personal_endpoint_returns_profile(client):
    payload = client.get("/api/personal").get_json()

    assert payload["full_name"] == "Bruce Wayne"
    assert payload["contact_item_list"][0]["value"] == "bruce@wayne.example"
    assert payload["role_private_list"][0]["company_name"] == "Wayne Enterprises"


def test_personal_save_updates_profile(client):
    payload = client.get("/api/personal").get_json()
    payload["full_name"] = "Bruce Thomas Wayne"

    response = client.post("/api/personal/save", json=payload)

    assert response.status_code == 200
    assert client.get("/api/personal").get_json()["full_name"] == "Bruce Thomas Wayne"


def test_personal_save_rejects_profile_without_contact(client):
    payload = client.get("/api/personal").get_json()
    payload["contact_item_list"] = []

    response = client.post("/api/personal/save", json=payload)

    assert response.status_code == 400
    assert response.content_type == "application/problem+json"
    assert "contact_item_list" in response.get_json()["errors"]


def test_application_list_carries_company_name(client):
    dispatch_tool_call("create_application", _draft())

    payload = client.get("/api/application").get_json()

    assert payload["application_list"][0]["company_name"] == "Wayne Enterprises"
    assert payload["application_list"][0]["title_presented"] == "Backend Developer"


def test_photo_upload_rejects_unknown_extension(client):
    response = client.post(
        "/api/photo/upload",
        data={"photo": (io.BytesIO(b"x"), "avatar.txt")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    assert response.get_json()["detail"]


def test_photo_upload_stores_file_in_personal_home(client, tmp_path):
    response = client.post(
        "/api/photo/upload",
        data={"photo": (io.BytesIO(b"\x89PNG\r\n\x1a\n"), "avatar.png")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 200
    stored = (tmp_path / "personal" / "uploads" / "profile_image.png")
    assert stored.is_file()


def test_cv_token_endpoint_returns_shared_token(client, tmp_path):
    from core.preview import preview_token

    response = client.get("/api/cv-token")

    assert response.status_code == 200
    assert response.get_json()["token"] == preview_token()


def test_pdf_for_unknown_application_returns_problem_json(client):
    response = client.post("/api/pdf/01a2410b-3bd1-7cc2-abcd-da3f994eb2ea")

    assert response.status_code == 404
    assert response.content_type.startswith("application/problem+json")
    assert "01a2410b-3bd1-7cc2-abcd-da3f994eb2ea" in response.get_json()["errors"]
