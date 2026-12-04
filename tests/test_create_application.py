"""`create_application`: walidacja draftu i niezmienny zapis aplikacji."""

from core.db import connect_qualification
from fixtures.seed import seed_qualification_catalog
from mcp_server import dispatch_tool_call


def _valid_draft() -> dict:
    return {
        "posting_url": "https://justjoin.it/offers/backend-acme",
        "language": "pl",
        "posting_summary": "Backend do płatności: Python, PostgreSQL, Docker. Wymagane 3 lata doświadczenia.",
        "experience": [
            {
                "role_id": "r_001",
                "title_presented": "Backend Developer",
                "qualification_id_list": ["q_001", "q_002"],
            }
        ],
        "skill_category_list": [
            {"category_name": "Backend", "skill_id_list": ["s_001", "s_005"]},
        ],
        "project_id_list": ["p_001"],
    }


def _row_count(table_name: str) -> int:
    with connect_qualification() as connection:
        return connection.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]


def test_creates_application_with_first_revision(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path))
    seed_qualification_catalog("bruce_wayne")

    envelope = dispatch_tool_call("create_application", _valid_draft())

    assert envelope["status"] == "ok"
    assert envelope["revision"] == 1
    assert len(envelope["application_id"]) == 36
    assert len(envelope["cv_version_id"]) == 36
    assert envelope["warning_list"] == []


def test_application_write_appends_event_and_keeps_draft_verbatim(tmp_path, monkeypatch):
    import json

    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path))
    seed_qualification_catalog("bruce_wayne")
    draft = _valid_draft()

    envelope = dispatch_tool_call("create_application", draft)

    assert _row_count("cv_events") == 1
    assert _row_count("cv_versions") == 1
    with connect_qualification() as connection:
        event_row = connection.execute(
            "SELECT aggregate_id FROM cv_events WHERE type = 'application_create'"
        ).fetchone()
        stored_json = connection.execute(
            "SELECT cv_draft_json FROM cv_versions WHERE cv_version_id = ?",
            (envelope["cv_version_id"],),
        ).fetchone()[0]

    assert event_row["aggregate_id"] == envelope["application_id"]
    assert json.loads(stored_json) == draft
