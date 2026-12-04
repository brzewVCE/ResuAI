"""Granica prywatności: żadne narzędzie agenta nie widzi danych osobowych ani nie dotyka personal.db."""

import json

import pytest

import core.application
import core.merge
import core.personal
from core.db import init_schema
from fixtures.seed import seed_personal_profile, seed_qualification_catalog
from mcp_server import dispatch_tool_call

FORBIDDEN_KEY_SET = {
    # zakazane klucze odpowiedzi z kontraktu
    "data",
    "result",
    "item",
    "value",
    "info",
    "payload",
    "meta",
    # prywatna połowa: dane, których agent nie ma prawa zobaczyć
    "full_name",
    "contact_item_list",
    "education_list",
    "certification_list",
    "profile_picture_path",
    "role_private_list",
    "company",
    "company_name",
    "period_start",
    "period_end",
    "location",
    "university_pl",
    "university_en",
    "degree_pl",
    "degree_en",
    "name_pl",
}

# Wartości z fixtures/bruce_wayne/personal.json — żadna nie może wyciec w odpowiedzi narzędzia.
PRIVATE_VALUE_LIST = (
    "Bruce Wayne",
    "Wayne Enterprises",
    "Wayne Foundation",
    "Gotham University",
    "bruce@wayne.example",
    "+1 555 0100",
    "in/bruce-wayne",
    "AWS-1234",
    "Amazon Web Services",
    "2019-03",
    "2016-01",
    "2014-06",
    "Magister informatyki",
    "Master of Science in Computer Science",
)


@pytest.fixture
def seeded_homes(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")


def _draft() -> dict:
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
        "skill_category_list": [{"category_name": "Backend", "skill_id_list": ["s_001", "s_005"]}],
        "project_id_list": ["p_001"],
    }


def _key_set(node) -> set[str]:
    if isinstance(node, dict):
        return {str(key) for key in node} | {key for child in node.values() for key in _key_set(child)}
    if isinstance(node, list):
        return {key for child in node for key in _key_set(child)}
    return set()


def _envelope_list() -> list[dict]:
    created = dispatch_tool_call("create_application", _draft())
    dispatch_tool_call("create_cv_revision", {"application_id": created["application_id"]})
    return [
        dispatch_tool_call("load_writing_guidelines", {"language": "pl"}),
        dispatch_tool_call("load_qualification_catalog", {}),
        created,
        dispatch_tool_call("find_application_list", {}),
        dispatch_tool_call("load_application", {"application_id": created["application_id"]}),
        dispatch_tool_call("create_cv_revision", {"application_id": created["application_id"]}),
    ]


def test_no_tool_returns_forbidden_or_personal_key(seeded_homes):
    for envelope in _envelope_list():
        assert _key_set(envelope) & FORBIDDEN_KEY_SET == set(), envelope


def test_no_tool_leaks_private_values(seeded_homes):
    for envelope in _envelope_list():
        serialized = json.dumps(envelope, ensure_ascii=False)
        leaked_list = [private_value for private_value in PRIVATE_VALUE_LIST if private_value in serialized]
        assert leaked_list == []


def test_no_tool_opens_personal_database(seeded_homes, monkeypatch):
    def exploding_connect_personal():
        raise AssertionError("proces MCP sięgnął po personal.db")

    for module in (core.application, core.merge, core.personal):
        if hasattr(module, "connect_personal"):
            monkeypatch.setattr(module, "connect_personal", exploding_connect_personal)

    _envelope_list()


def test_mcp_schema_does_not_create_personal_database(tmp_path, monkeypatch):
    from core.db import init_qualification_schema, personal_home

    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))

    init_qualification_schema()

    assert (tmp_path / "qualifications" / "resuai.db").is_file()
    assert not personal_home().exists()
