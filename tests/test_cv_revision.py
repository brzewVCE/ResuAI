"""Rewizje: nowy render to nowy wiersz, stara wersja zostaje nietknięta."""

import json

import pytest

from core.application import create_cv_revision, load_application_record
from core.db import connect_qualification, init_schema
from core.errors import ApplicationNotFoundError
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
def saved(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    return dispatch_tool_call("create_application", _draft())


def test_revision_is_numbered_and_previous_row_is_untouched(saved):
    first_record = load_application_record(saved["application_id"])

    envelope = dispatch_tool_call("create_cv_revision", {"application_id": saved["application_id"]})

    assert envelope["status"] == "ok"
    assert envelope["revision"] == 2
    assert envelope["cv_version_id"] != saved["cv_version_id"]

    with connect_qualification() as connection:
        row_list = connection.execute(
            "SELECT cv_version_id, revision, cv_draft_json FROM cv_versions"
            " WHERE application_id = ? ORDER BY revision",
            (saved["application_id"],),
        ).fetchall()

    assert [row["revision"] for row in row_list] == [1, 2]
    assert row_list[0]["cv_version_id"] == saved["cv_version_id"]
    assert json.loads(row_list[0]["cv_draft_json"]) == first_record["cv_draft"]


def test_revision_appends_event(saved):
    dispatch_tool_call("create_cv_revision", {"application_id": saved["application_id"]})

    with connect_qualification() as connection:
        type_list = [
            row["type"]
            for row in connection.execute(
                "SELECT type FROM cv_events WHERE aggregate_id = ? ORDER BY created_at",
                (saved["application_id"],),
            )
        ]

    assert type_list == ["application_create", "revision_create"]


def test_revision_of_unknown_application_is_reported(saved):
    envelope = dispatch_tool_call(
        "create_cv_revision", {"application_id": "0193f2d0-0000-7000-8000-000000000000"}
    )

    assert envelope["status"] == "error"
    assert envelope["code"] == "application_not_found"


def test_revision_directly_raises_not_found(saved):
    with pytest.raises(ApplicationNotFoundError):
        create_cv_revision("0193f2d0-0000-7000-8000-000000000000")


def test_pdf_file_name_uses_date_and_company(tmp_path, monkeypatch):
    from core.render import pdf_file_name

    assert pdf_file_name("Wayne Enterprises", "2025-03-14") == "2025-03-14-wayne-enterprises.pdf"
