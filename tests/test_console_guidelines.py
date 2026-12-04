"""Edytor wytycznych w konsoli: paste tekstu zastępuje pliki w repo."""

import pytest

import app as console_module
from core.db import init_schema
from core.guidelines import load_writing_guidelines, save_writing_guidelines


@pytest.fixture
def client(tmp_path, monkeypatch):
    init_schema()
    console_module.app.config.update(TESTING=True)
    return console_module.app.test_client()


def test_editor_reads_seeded_text(client):
    body = client.get("/api/guidelines").get_json()

    assert "## Bullet" in body["style_text"]
    assert body["context_text"] == ""
    assert body["updated_at"]


def test_saving_new_text_is_visible_to_the_agent(client):
    response = client.post(
        "/api/guidelines/save",
        json={"style_text": "Krótko, liczbowo, bez żargonu.", "context_text": "Fintech, backend."},
    )

    assert response.status_code == 200
    assert response.get_json()["style_text"] == "Krótko, liczbowo, bez żargonu."
    assert load_writing_guidelines("pl")["guidelines"] == "Krótko, liczbowo, bez żargonu."
    assert load_writing_guidelines("en")["context"] == "Fintech, backend."


def test_empty_style_is_rejected_with_problem_json(client):
    response = client.post("/api/guidelines/save", json={"style_text": "  ", "context_text": ""})

    assert response.status_code == 400
    assert response.get_json()["errors"] == "style"


def test_context_may_be_cleared(client):
    save_writing_guidelines("Styl.", "Notatki.")
    response = client.post("/api/guidelines/save", json={"style_text": "Styl.", "context_text": ""})

    assert response.status_code == 200
    assert response.get_json()["context_text"] == ""
