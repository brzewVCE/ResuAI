"""Katalog ról: firmy i okresy są stałe, draft agenta niesie tylko role_id i punkty."""

import pytest

from core.application import create_application_record, load_application
from core.errors import InvalidPayloadError, MissingRoleCatalogError
from core.role import build_experience_list, save_role_catalog
from tests.support import ROLE_ID_LIST, valid_draft, valid_role_catalog


def test_saved_catalog_is_read_back_newest_first():
    saved_role_list = save_role_catalog(valid_role_catalog())

    assert [role["role_id"] for role in saved_role_list] == list(ROLE_ID_LIST)
    assert saved_role_list[0]["period_start"] == "2019-03"


def test_role_without_company_is_rejected_with_path():
    with pytest.raises(InvalidPayloadError) as raised:
        save_role_catalog([{"company_name": "  ", "period_start": "2020-01", "description_text": "Opis."}])

    assert raised.value.error_list() == ["role_list[0].company_name"]


def test_experience_takes_company_and_period_from_the_catalog():
    experience_list = build_experience_list(valid_draft())

    assert [(experience["company_name"], experience["period_start"]) for experience in experience_list] == [
        ("Wayne Enterprises", "2019-03"),
        ("Gotham Labs", "2016-01"),
    ]


def test_empty_catalog_stops_the_agent():
    save_role_catalog([])

    with pytest.raises(MissingRoleCatalogError) as raised:
        build_experience_list(valid_draft())

    assert raised.value.error_list() == ["role"]


def test_saved_application_keeps_its_company_after_the_catalog_changes():
    created = create_application_record(valid_draft())
    renamed_role_list = [dict(role, company_name="Nowa Nazwa") for role in valid_role_catalog()]
    save_role_catalog(renamed_role_list)

    record = load_application(created["application_id"])

    assert [experience["company_name"] for experience in record["cv_draft"]["experience"]] == [
        "Wayne Enterprises",
        "Gotham Labs",
    ]
