"""Walidator: każdy kod z tabeli kontraktu ma asercję, odrzucenie nie zostawia śladu."""

import copy

import pytest

from core.db import connect_qualification
from core.role import save_role_catalog
from mcp_server import dispatch_tool_call
from tests.support import valid_draft


def _row_count(table_name: str) -> int:
    with connect_qualification() as connection:
        return connection.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]


def test_missing_payload_field_reports_the_field_path(seeded_homes):
    draft = valid_draft()
    draft["posting_url"] = ""

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "invalid_payload"
    assert envelope["errors"] == "posting_url"


def test_language_outside_pl_en_is_rejected(seeded_homes):
    draft = valid_draft()
    draft["language"] = "de"

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "invalid_language"
    assert envelope["errors"] == "de"


def test_empty_experience_is_rejected(seeded_homes):
    draft = valid_draft()
    draft["experience"] = []

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "empty_experience"


def test_role_without_bullets_is_rejected(seeded_homes):
    draft = valid_draft()
    draft["experience"][0]["bullet_list"] = []

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "empty_experience"
    assert envelope["errors"] == "experience[0].bullet_list"


def test_one_bullet_is_below_the_minimum(seeded_homes):
    draft = valid_draft()
    draft["experience"][0]["bullet_list"] = ["Jedno zdanie."]

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "limit_exceeded"
    assert envelope["errors"] == "experience[0].min_bullet_per_role"


def test_role_count_above_limit_is_rejected(seeded_homes):
    draft = valid_draft()
    draft["experience"] = [copy.deepcopy(draft["experience"][0]) for _ in range(7)]

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "limit_exceeded"
    assert envelope["errors"] == "max_role_count"


def test_bullet_count_above_limit_is_rejected(seeded_homes):
    draft = valid_draft()
    draft["experience"][0]["bullet_list"] = [f"Punkt {index}" for index in range(7)]

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "limit_exceeded"
    assert envelope["errors"] == "max_bullet_per_role"


def test_project_count_above_limit_is_rejected(seeded_homes):
    draft = valid_draft()
    draft["project_list"] = [
        copy.deepcopy(draft["project_list"][0]) for _ in range(4)
    ]

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "limit_exceeded"
    assert envelope["errors"] == "max_project_count"


def test_unknown_role_id_is_rejected_with_path(seeded_homes):
    draft = valid_draft()
    draft["experience"][0]["role_id"] = "01a24000-0000-7000-8000-0000000000ff"

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "invalid_payload"
    assert envelope["errors"] == "experience[0].role_id"


def test_role_from_the_catalog_missing_in_the_draft_is_rejected(seeded_homes):
    draft = valid_draft()
    draft["experience"] = draft["experience"][:1]

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "invalid_payload"
    assert envelope["errors"] == "experience.role_id_list"


def test_empty_role_catalog_blocks_the_agent(seeded_homes):
    save_role_catalog([])

    envelope = dispatch_tool_call("create_application", valid_draft())

    assert envelope["code"] == "missing_role_catalog"
    assert envelope["message"].endswith(".")


def test_regulated_title_is_rejected(seeded_homes):
    draft = valid_draft()
    draft["experience"][0]["title_presented"] = "Adwokat"

    envelope = dispatch_tool_call("create_application", draft)

    assert envelope["code"] == "regulated_title"
    assert envelope["errors"] == "Adwokat"


def test_unknown_application_id_is_not_found(seeded_homes):
    envelope = dispatch_tool_call("load_application", {"application_id": "01a2410b-3bd1-7cc2-abcd-da3f994eb2ea"})

    assert envelope["code"] == "application_not_found"


def test_rejected_draft_leaves_no_rows_behind(seeded_homes):
    before_dict = {
        table: _row_count(table) for table in ("postings", "applications", "cv_versions", "cv_events")
    }
    draft = valid_draft()
    draft["experience"][0]["bullet_list"] = []

    dispatch_tool_call("create_application", draft)

    after_dict = {
        table: _row_count(table) for table in ("postings", "applications", "cv_versions", "cv_events")
    }
    assert after_dict == before_dict
