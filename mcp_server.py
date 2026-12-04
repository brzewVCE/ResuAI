"""Serwer MCP po stdio: narzędzia dla agenta, wyłącznie baza kwalifikacyjna."""

import json

from mcp.server import MCPServer

from core.catalog import load_qualification_catalog
from core.errors import ResuaiError
from core.guidelines import load_writing_guidelines

MESSAGE_BY_CODE = {
    "invalid_language": "Język spoza listy: dozwolone pl albo en.",
}
DEFAULT_MESSAGE = "Nieoczekiwany błąd serwera."


def _load_writing_guidelines_tool(argument_dict: dict) -> dict:
    return {
        "status": "ok",
        "guidelines": load_writing_guidelines(argument_dict.get("language", "")),
    }


def _load_qualification_catalog_tool(argument_dict: dict) -> dict:
    return {"status": "ok", **load_qualification_catalog()}


tool_by_name_dict = {
    "load_writing_guidelines": _load_writing_guidelines_tool,
    "load_qualification_catalog": _load_qualification_catalog_tool,
}


def dispatch_tool_call(tool_name: str, argument_dict: dict) -> dict:
    """Woła narzędzie i zwraca kopertę. Wyjątek domenowy nie wychodzi przez stdio."""
    try:
        return tool_by_name_dict[tool_name](argument_dict)
    except ResuaiError as exc:
        return {
            "status": "error",
            "code": exc.code,
            "message": MESSAGE_BY_CODE.get(exc.code, DEFAULT_MESSAGE),
            "errors": ", ".join(exc.error_list()),
        }


mcp_server = MCPServer("resuai", version="1.0")


@mcp_server.tool(
    name="load_writing_guidelines",
    description="Reguły stylu CV dla języka: pl albo en.",
)
def load_writing_guidelines_tool(language: str) -> str:
    return json.dumps(
        dispatch_tool_call("load_writing_guidelines", {"language": language}),
        ensure_ascii=False,
    )


def main() -> None:
    mcp_server.run("stdio")


if __name__ == "__main__":
    main()
