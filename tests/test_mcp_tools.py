"""Granica narzędzi MCP: koperta `status: ok | error`, kody i brak wyjątków przez stdio."""

import asyncio
import json

import pytest

from core.db import init_schema
from mcp_server import create_application_tool, dispatch_tool_call, mcp_server as resuai_server
from tests.support import valid_draft

CONTRACT_TOOL_NAME_SET = {
    "load_writing_guidelines",
    "load_qualification_note",
    "load_role_catalog",
    "create_application",
    "find_application_list",
    "load_application",
    "create_cv_revision",
}


@pytest.fixture(autouse=True)
def seeded_home(tmp_path):
    return tmp_path


def test_guidelines_tool_returns_ok_envelope(seeded_home):
    init_schema()
    envelope = dispatch_tool_call("load_writing_guidelines", {"language": "pl"})

    assert envelope["status"] == "ok"
    assert envelope["language"] == "pl"
    assert "Wklej tu swoje informacje" in envelope["guidelines"]
    assert envelope["guidelines_hash"]


def test_unsupported_language_returns_error_envelope_not_exception():
    envelope = dispatch_tool_call("load_writing_guidelines", {"language": "de"})

    assert envelope["status"] == "error"
    assert envelope["code"] == "invalid_language"
    assert envelope["errors"] == "de"
    assert envelope["message"].endswith(".")


def test_every_contract_tool_is_registered_for_the_agent():
    """`tools/list` to jedyne źródło prawdy dla agenta: brak narzędzia to złamany kontrakt."""
    registered_name_set = {tool.name for tool in asyncio.run(resuai_server.list_tools())}

    assert registered_name_set == CONTRACT_TOOL_NAME_SET


def test_create_application_tool_wraps_the_dispatcher(seeded_home):
    init_schema()
    envelope = json.loads(create_application_tool(valid_draft()))

    assert envelope["status"] == "ok"
    assert envelope["revision"] == 1
    assert envelope["application_id"] in envelope["preview_url"]
    assert "?t=" in envelope["preview_url"]
