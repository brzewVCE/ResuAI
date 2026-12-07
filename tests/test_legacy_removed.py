"""Warstwa AI zniknęła: repo jest serwerem danych dla agenta, nie generatorem przez klucz API."""

import re
from pathlib import Path

import pytest

from tests.support import seed_role_catalog
import app as console_module
from core.db import init_schema
from fixtures.seed import seed_personal_profile, seed_qualification_note

REPO_DIR = Path(__file__).resolve().parent.parent
SKIP_DIR_NAME_SET = {
    ".git",
    ".venv",
    "venv",
    "site-packages",
    "node_modules",
    "dist",
    "__pycache__",
    ".scratch",
    ".pytest_cache",
    "tests",
}

LEGACY_ROUTE_SET = {
    "/legacy-editor",
    "/upload_photo",
    "/save_resume",
    "/load_resume/<language>",
    "/save_cover_letter",
    "/load_cover_letter/<language>",
    "/get_template_json",
    "/save_api_key",
    "/get_api_key_status",
    "/ai_generate",
    "/export_pdf",
    "/export_cover_letter_pdf",
    "/api_guide/<language>",
}

FORBIDDEN_DEPENDENCY_SET = {
    "langchain",
    "langchain-core",
    "langchain-google-genai",
    "langchain-openai",
    "langchain-community",
    "pydantic",
}

FORBIDDEN_TEXT_SET = ("gemini", "openai", "langchain", "pydantic", "api_key", "aiza")


def _scanned_path_list():
    for path in REPO_DIR.rglob("*.py"):
        if not path.is_file():
            continue
        if SKIP_DIR_NAME_SET & set(path.relative_to(REPO_DIR).parts):
            continue
        yield path


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_role_catalog()
    seed_qualification_note("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    console_module.app.config.update(TESTING=True)
    return console_module.app.test_client()


def test_no_legacy_route_is_registered():
    rule_set = {rule.rule for rule in console_module.app.url_map.iter_rules()}

    assert rule_set & LEGACY_ROUTE_SET == set()


def _requirement_name_set() -> set[str]:
    """Nazwy z `requirements.txt`: bez komentarzy i bez specyfikatorów wersji."""
    name_set = set()
    for line in (REPO_DIR / "requirements.txt").read_text(encoding="utf-8").splitlines():
        requirement_text = line.split("#", 1)[0].strip()
        if requirement_text:
            name_set.add(re.split(r"[<>=!~\[ ]", requirement_text, maxsplit=1)[0].lower())
    return name_set


def test_requirements_keep_only_console_dependencies():
    requirement_name_set = _requirement_name_set()

    assert requirement_name_set & FORBIDDEN_DEPENDENCY_SET == set()
    assert {"flask", "playwright", "mcp"} <= requirement_name_set


def test_no_python_module_mentions_a_generation_provider():
    offending_path_list = [
        str(path.relative_to(REPO_DIR))
        for path in _scanned_path_list()
        if any(forbidden in path.read_text(encoding="utf-8", errors="ignore").lower() for forbidden in FORBIDDEN_TEXT_SET)
    ]

    assert offending_path_list == []


def test_removed_instruction_files_are_gone():
    removed_relative_path_list = (
        "static/python/ai_handler.py",
        "static/prompts/bullet_points_pl.txt",
        "static/prompts/cover_letter_pl.txt",
        "static/scripts/resume_pl.json",
        "static/scripts/ai_config.json.example",
        "static/docs/API_KEY_INSTRUCTIONS.md",
        "templates/api_guide_pl.html",
        "templates/index.html",
    )

    still_present_list = [
        relative_path for relative_path in removed_relative_path_list if (REPO_DIR / relative_path).exists()
    ]

    assert still_present_list == []


def test_console_still_serves_health_and_spa(client):
    assert client.get("/api/health").get_json() == {"status": "ok"}
    assert client.get("/").status_code == 200


def test_legacy_post_endpoint_is_not_callable():
    response = console_module.app.test_client().post("/ai_generate", json={})

    assert response.status_code in (404, 405)
