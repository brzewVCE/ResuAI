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

    assert "Wklej tu swoje informacje" in body["text"]
    assert body["updated_at"]


def test_saving_new_text_is_visible_to_the_agent(client):
    response = client.post("/api/guidelines/save", json={"text": "Krótko, liczbowo, bez żargonu."})

    assert response.status_code == 200
    assert response.get_json()["text"] == "Krótko, liczbowo, bez żargonu."
    assert load_writing_guidelines("pl")["guidelines"] == "Krótko, liczbowo, bez żargonu."
    assert load_writing_guidelines("en")["guidelines"] == "Krótko, liczbowo, bez żargonu."


def test_empty_text_is_rejected_with_problem_json(client):
    response = client.post("/api/guidelines/save", json={"text": "  "})

    assert response.status_code == 400
    assert response.get_json()["errors"] == "text"


def test_saved_text_stays_a_single_row(client):
    from core.db import connect_qualification

    save_writing_guidelines("Tekst jednolity.")

    response = client.post("/api/guidelines/save", json={"text": "Nowy tekst."})

    assert response.status_code == 200
    with connect_qualification() as connection:
        kind_set = {row[0] for row in connection.execute("SELECT guidelines_kind FROM writing_guidelines")}
    assert kind_set == {"text"}
