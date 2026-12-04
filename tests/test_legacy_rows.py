"""Stare aplikacje w wolumenie: draft z poprzedniego kontraktu nie może wywalić listy."""

import json

from core.application import find_application_list, load_application
from core.db import connect_qualification


def _insert_legacy_application() -> str:
    from core.ids import new_id

    posting_id = new_id()
    application_id = new_id()
    cv_version_id = new_id()
    legacy_draft = {
        "posting_url": "https://justjoin.it/offers/legacy",
        "language": "pl",
        "posting_summary": "Stara aplikacja.",
        "experience": [
            {"role_id": "r_001", "title_presented": "Backend Developer", "qualification_id_list": ["q_001"]}
        ],
        "skill_category_list": [],
        "project_id_list": [],
    }

    with connect_qualification() as connection, connection:
        connection.execute(
            "INSERT INTO postings (posting_id, url, saved_at, language_code, posting_summary)"
            " VALUES (?, ?, ?, ?, ?)",
            (posting_id, legacy_draft["posting_url"], "2024-01-01T00:00:00+00:00", "pl", "stara"),
        )
        connection.execute(
            "INSERT INTO applications (application_id, posting_id, language_code, created_at, current_version_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (application_id, posting_id, "pl", "2024-01-01T00:00:00+00:00", cv_version_id),
        )
        connection.execute(
            "INSERT INTO cv_versions (cv_version_id, application_id, revision, cv_draft_json, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (cv_version_id, application_id, 1, json.dumps(legacy_draft), "2024-01-01T00:00:00+00:00"),
        )

    return application_id


def test_legacy_draft_does_not_break_the_application_list(seeded_homes):
    application_id = _insert_legacy_application()

    application_list = find_application_list()

    entry = next(entry for entry in application_list if entry["application_id"] == application_id)
    assert entry["company_name"] == ""
    assert entry["title_presented"] == "Backend Developer"


def test_legacy_draft_is_still_readable(seeded_homes):
    application_id = _insert_legacy_application()

    record = load_application(application_id)

    assert record["revision"] == 1
    assert record["guidelines_hash"] is None


def test_legacy_draft_cannot_be_composed_but_fails_with_a_clear_error(seeded_homes):
    import pytest

    from core.errors import InvalidPayloadError
    from core.merge import compose_application

    application_id = _insert_legacy_application()

    with pytest.raises(InvalidPayloadError) as raised:
        compose_application(application_id)

    assert raised.value.error_list() == ["experience[0].company_name"]
