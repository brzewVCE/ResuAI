"""Granica narzędzi MCP: koperta `status: ok | error`, kody i brak wyjątków przez stdio."""

import pytest

from core.db import init_schema
from mcp_server import dispatch_tool_call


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
