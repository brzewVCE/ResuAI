"""Golden path: katalog → draft → zapis → odczyt → nowa rewizja, bez przeglądarki i bez wolumenów."""

import pytest

from core.db import init_schema
from core.merge import compose_application
from fixtures.seed import seed_personal_profile, seed_qualification_catalog
from mcp_server import dispatch_tool_call


@pytest.fixture
def seeded_homes(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")


def _draft_from_catalog(catalog: dict) -> dict:
    role = catalog["role_list"][0]
    skill = catalog["skill_list"][0]
    return {
        "posting_url": "https://justjoin.it/offers/backend-acme",
        "language": "pl",
        "posting_summary": "Backend do płatności: Python, PostgreSQL, Docker.",
        "experience": [
            {
                "role_id": role["role_id"],
                "title_presented": role["title_official"],
                "qualification_id_list": [
                    qualification["qualification_id"] for qualification in role["qualification_list"][:2]
                ],
            }
        ],
        "skill_category_list": [{"category_name": "Backend", "skill_id_list": [skill["skill_id"]]}],
        "project_id_list": [catalog["project_list"][0]["project_id"]],
    }


def test_full_path_from_catalog_to_revision(seeded_homes):
    catalog_envelope = dispatch_tool_call("load_qualification_catalog", {})
    assert catalog_envelope["status"] == "ok"
    catalog = {key: value for key, value in catalog_envelope.items() if key != "status"}

    created = dispatch_tool_call("create_application", _draft_from_catalog(catalog))
    assert created["status"] == "ok"
    assert created["revision"] == 1
    assert "/cv/" in created["preview_url"]

    loaded = dispatch_tool_call("load_application", {"application_id": created["application_id"]})
    assert loaded["status"] == "ok"
    assert loaded["revision"] == 1
    assert loaded["cv_draft"]["experience"][0]["role_id"] == catalog["role_list"][0]["role_id"]

    revision = dispatch_tool_call("create_cv_revision", {"application_id": created["application_id"]})
    assert revision["status"] == "ok"
    assert revision["revision"] == 2

    composition = compose_application(created["application_id"])
    assert composition["full_name"] == "Bruce Wayne"
    assert composition["experience_list"][0]["company_name"] == "Wayne Enterprises"
    assert composition["education_list"][0]["university_pl"]
    assert composition["certification_list"][0]["name_pl"]
