"""Scalanie: role_id łączy świat agenta ze światem człowieka, kolejność narzuca serwer."""

import pytest

from core.db import connect_personal, init_schema
from core.merge import merge_cv
from fixtures.seed import seed_personal_profile, seed_qualification_catalog


def _draft(experience_list: list[dict]) -> dict:
    return {
        "posting_url": "https://justjoin.it/offers/backend-acme",
        "language": "pl",
        "posting_summary": "Backend do płatności.",
        "experience": experience_list,
        "skill_category_list": [{"category_name": "Backend", "skill_id_list": ["s_001"]}],
        "project_id_list": ["p_001"],
    }


def _experience(role_id: str, title: str, qualification_id_list: list[str]) -> dict:
    return {
        "role_id": role_id,
        "title_presented": title,
        "qualification_id_list": qualification_id_list,
    }


@pytest.fixture
def seeded_homes(tmp_path, monkeypatch):
    monkeypatch.setenv("RESUAI_QUALIFICATION_HOME", str(tmp_path / "qualifications"))
    monkeypatch.setenv("RESUAI_PERSONAL_HOME", str(tmp_path / "personal"))
    init_schema()
    seed_qualification_catalog("bruce_wayne")
    seed_personal_profile("bruce_wayne")
    return tmp_path


def test_composition_carries_personal_data_for_each_role(seeded_homes):
    composition = merge_cv(
        _draft([_experience("r_001", "Backend Developer", ["q_001", "q_002"])])
    )

    role = composition["experience_list"][0]
    assert role["company_name"] == "Wayne Enterprises"
    assert role["location"] == "Gotham"
    assert role["period_start"] == "2019-03"
    assert role["title_presented"] == "Backend Developer"
    assert composition["full_name"] == "Bruce Wayne"


def test_composition_includes_contact_education_and_certificates(seeded_homes):
    composition = merge_cv(_draft([_experience("r_001", "Backend Developer", ["q_001"])]))

    assert any(item["type"] == "email" for item in composition["contact_item_list"])
    assert composition["education_list"][0]["university_pl"]
    assert composition["certification_list"][0]["name_pl"]


def test_role_order_follows_dates_not_draft_order(seeded_homes):
    draft_order = [
        _experience("r_002", "Systems Analyst", ["q_004"]),
        _experience("r_001", "Backend Developer", ["q_001"]),
    ]

    composition = merge_cv(_draft(draft_order))

    assert [role["role_id"] for role in composition["experience_list"]] == ["r_001", "r_002"]


def test_role_without_personal_row_fails_loudly(seeded_homes):
    from core.db import connect_personal
    from core.errors import MissingRolePrivateError

    with connect_personal() as connection:
        connection.execute("DELETE FROM role_private WHERE role_id = 'r_002'")
        connection.commit()

    with pytest.raises(MissingRolePrivateError) as raised:
        merge_cv(_draft([_experience("r_002", "Systems Analyst", ["q_004"])]))

    assert raised.value.code == "missing_role_private"
    assert raised.value.role_id == "r_002"
