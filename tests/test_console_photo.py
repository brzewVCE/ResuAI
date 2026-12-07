"""Zdjęcie profilowe: upload trafia do wolumenu profilu, podgląd serwuje trasa z tokenem."""

import io

import pytest

from tests.support import seed_role_catalog
import app as console_module
from core.db import init_schema
from core.preview import preview_token
from fixtures.seed import seed_personal_profile, seed_qualification_note

PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"fake-body"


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


def _upload(client):
    return client.post(
        "/api/photo/upload",
        data={"photo": (io.BytesIO(PNG_BYTES), "photo.png")},
        content_type="multipart/form-data",
    )


def test_uploaded_photo_is_served_with_token(client):
    assert _upload(client).status_code == 200

    response = client.get(f"/api/photo?t={preview_token()}")

    assert response.status_code == 200
    assert response.data == PNG_BYTES
    assert response.mimetype == "image/png"


def test_photo_without_token_is_not_served(client):
    _upload(client)

    response = client.get("/api/photo")

    assert response.status_code == 404


def test_photo_without_upload_is_not_served(client):
    response = client.get(f"/api/photo?t={preview_token()}")

    assert response.status_code == 404
