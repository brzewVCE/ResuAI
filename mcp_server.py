"""Serwer MCP po stdio: narzędzia dla agenta, wyłącznie baza kwalifikacyjna."""

import json

from mcp.server import MCPServer

from core.application import (
    create_application_record,
    create_cv_revision,
    find_application_list,
    load_application,
)
from core.qualification import load_qualification_note
from core.db import init_qualification_schema
from core.errors import ResuaiError
from core.guidelines import load_writing_guidelines
from core.preview import preview_url
from core.validate import validate_cv_draft

MESSAGE_BY_CODE = {
    "invalid_language": "Język spoza listy: dozwolone pl albo en.",
    "missing_translation": "CV w tym języku wymaga tłumaczenia, którego nie ma w bazie.",
    "missing_guidelines": "Wytyczne stylu są puste — użytkownik musi je wpisać w konsoli.",
    "missing_qualification_note": "Notatka kwalifikacyjna jest pusta — użytkownik musi ją wpisać w konsoli.",
    "qualification_in_use": "Ten wpis jest użyty w zapisanej aplikacji — nie da się go usunąć.",
    "role_in_use": "Ta rola jest użyta w zapisanej aplikacji — nie da się jej usunąć.",
}
DEFAULT_MESSAGE = "Nieoczekiwany błąd serwera."


def _load_writing_guidelines_tool(argument_dict: dict) -> dict:
    language = argument_dict.get("language", "")
    return {"status": "ok", "language": language, **load_writing_guidelines(language)}


def _load_qualification_note_tool(argument_dict: dict) -> dict:
    return {"status": "ok", "note": load_qualification_note()}


def _create_application_tool(argument_dict: dict) -> dict:
    validate_cv_draft(argument_dict)
    record = create_application_record(argument_dict)
    return {
        "status": "ok",
        "application_id": record["application_id"],
        "cv_version_id": record["cv_version_id"],
        "revision": record["revision"],
        "preview_url": preview_url(record["application_id"]),
    }


def _find_application_list_tool(argument_dict: dict) -> dict:
    return {"status": "ok", "application_list": find_application_list()}


def _load_application_tool(argument_dict: dict) -> dict:
    return {"status": "ok", **load_application(argument_dict.get("application_id", ""))}


def _create_cv_revision_tool(argument_dict: dict) -> dict:
    record = create_cv_revision(argument_dict.get("application_id", ""))
    return {
        "status": "ok",
        "application_id": record["application_id"],
        "cv_version_id": record["cv_version_id"],
        "revision": record["revision"],
        "preview_url": preview_url(record["application_id"]),
    }


tool_by_name_dict = {
    "load_writing_guidelines": _load_writing_guidelines_tool,
    "load_qualification_note": _load_qualification_note_tool,
    "create_application": _create_application_tool,
    "find_application_list": _find_application_list_tool,
    "load_application": _load_application_tool,
    "create_cv_revision": _create_cv_revision_tool,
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


@mcp_server.tool(
    name="load_qualification_note",
    description="Notatka użytkownika o doświadczeniu — jedyne źródło treści CV.",
)
def load_qualification_note_tool() -> str:
    return json.dumps(dispatch_tool_call("load_qualification_note", {}), ensure_ascii=False)


def main() -> None:
    # Tylko schemat kwalifikacji: kontener MCP nie może nawet utworzyć personal.db.
    init_qualification_schema()
    mcp_server.run("stdio")


if __name__ == "__main__":
    main()
