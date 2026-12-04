"""Granica narzędzi MCP: koperta `status: ok | error`, kody i brak wyjątków przez stdio."""

from mcp_server import dispatch_tool_call


def test_guidelines_tool_returns_ok_envelope():
    envelope = dispatch_tool_call("load_writing_guidelines", {"language": "pl"})

    assert envelope["status"] == "ok"
    assert "## Bullet" in envelope["guidelines"]


def test_unsupported_language_returns_error_envelope_not_exception():
    envelope = dispatch_tool_call("load_writing_guidelines", {"language": "de"})

    assert envelope["status"] == "error"
    assert envelope["code"] == "invalid_language"
    assert envelope["errors"] == "de"
    assert envelope["message"].endswith(".")
