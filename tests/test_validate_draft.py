"""Walidator draftu: każdy kod z tabeli błędów odrzuca całość."""

import copy

import pytest

from core.db import connect_qualification
from fixtures.seed import seed_qualification_catalog
from mcp_server import dispatch_tool_call


def _valid_draft() -> dict:
    return {
        "posting_url": "https://justjoin.it/offers/backend-acme",
        "language": "pl",
        "posting_summary": "Backend do płatności: Python, PostgreSQL, Docker.",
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


@pytest.fixture
def seeded_home(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path))
    seed_qualification_catalog("bruce_wayne")
    return tmp_path


def _row_count(table_name: str) -> int:
    with connect_qualification() as connection:
        return connection.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]


def test_unknown_qualification_id_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"][0]["qualification_id_list"] = ["q_001", "q_999"]

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["status"] == "error"
    assert envelope["code"] == "unknown_qualification_id"
    assert "q_999" in envelope["errors"]


def test_unknown_role_id_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"][0]["role_id"] = "r_999"

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "unknown_qualification_id"
    assert "r_999" in envelope["errors"]


def test_regulated_title_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"][0]["title_presented"] = "Adwokat"

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "regulated_title"
    assert "Adwokat" in envelope["errors"]


def test_seniority_higher_than_facts_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"][0] = {
        "role_id": "r_002",
        "title_presented": "Kierownik Działu Analiz",
        "qualification_id_list": ["q_004", "q_005"],
    }

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "seniority_mismatch"
    assert envelope["errors"] == "wymagany 4, użyty 2"


def test_language_outside_pl_en_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["language"] = "de"

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "invalid_language"
    assert envelope["errors"] == "de"


def test_missing_experience_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"] = []

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "empty_experience"


def test_role_without_facts_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"][0]["qualification_id_list"] = []

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "empty_experience"


def test_role_count_above_limit_rejects_whole_draft(seeded_home):
    draft = _valid_draft()
    draft["experience"] = [copy.deepcopy(draft["experience"][0]) for _ in range(7)]

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "limit_exceeded"
    assert envelope["errors"] == "max_role_count"


def test_rejected_draft_leaves_no_rows_behind(seeded_home):
    before_dict = {
        table: _row_count(table)
        for table in ("postings", "applications", "cv_versions", "cv_events")
    }
    draft = _valid_draft()
    draft["experience"][0]["qualification_id_list"] = ["q_001", "q_999"]

    dispatch_tool_call("create_application", draft)

    after_dict = {
        table: _row_count(table)
        for table in ("postings", "applications", "cv_versions", "cv_events")
    }
    assert after_dict == before_dict
