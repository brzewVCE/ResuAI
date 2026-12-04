"""Katalog kwalifikacji: co agent widzi i czego nie widzi."""

import json

from core.db import init_schema
from fixtures.seed import seed_qualification_catalog
from mcp_server import dispatch_tool_call


def test_empty_catalog_is_ok_with_empty_lists(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path))
    init_schema()

    envelope = dispatch_tool_call("load_qualification_catalog", {})

    assert envelope["status"] == "ok"
    assert envelope["role_list"] == []
    assert envelope["skill_list"] == []
    assert envelope["project_list"] == []


def test_seeded_catalog_exposes_facts_without_personal_fields(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path))
    seed_qualification_catalog("bruce_wayne")

    envelope = dispatch_tool_call("load_qualification_catalog", {})

    role = envelope["role_list"][0]
    assert role["title_official"] == "Backend Developer"
    fact_list = role["qualification_list"]
    assert fact_list[0]["qualification_id"] == "q_001"
    assert fact_list[0]["tag_list"] == ["devops", "ci"]

    serialized = json.dumps(envelope, ensure_ascii=False)
    for forbidden_field in (
        "company",
        "period",
        "education",
        "certificat",
        "contact",
        "photo",
        "first_name",
        "last_name",
        "location",
    ):
        assert forbidden_field not in serialized
