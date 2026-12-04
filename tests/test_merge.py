"""Scalanie: treść agenta plus dane osobowe, których agent nie widzi."""

import pytest

from core.application import create_application_record
from core.errors import MissingTranslationError
from core.merge import compose_application, merge_cv
from core.personal import load_personal_profile, save_personal_profile
from tests.support import valid_draft


def test_composition_joins_agent_content_with_personal_data(seeded_homes):
    created = create_application_record(valid_draft())

    composition = compose_application(created["application_id"])

    assert composition["full_name"] == "Bruce Wayne"
    assert composition["contact_item_list"][0]["value"] == "bruce@wayne.example"
    assert composition["experience_list"][0]["company_name"] == "Wayne Enterprises"
    assert composition["experience_list"][0]["bullet_list"][0].startswith("Wdrożyłem")
    assert composition["education_list"][0]["university_pl"]
    assert composition["certification_list"][0]["name_pl"]


def test_experience_is_ordered_by_period_desc(seeded_homes):
    draft = valid_draft()
    draft["experience"].append(
        {
            "title_presented": "Systems Analyst",
            "company_name": "Wayne Foundation",
            "period_start": "2016-01",
            "period_end": "2019-02",
            "bullet_list": ["Opisałem 40 procesów biznesowych", "Skróciłem wdrożenie analityka"],
        }
    )

    composition = merge_cv(draft)

    assert [experience["company_name"] for experience in composition["experience_list"]] == [
        "Wayne Enterprises",
        "Wayne Foundation",
    ]


def test_english_composition_without_translation_is_a_hard_error(seeded_homes):
    payload = load_personal_profile()
    payload["education_list"][0]["university_en"] = ""
    with pytest.raises(Exception):
        save_personal_profile({**payload, "education_list": payload["education_list"]})


def test_english_composition_uses_english_personal_fields(seeded_homes):
    composition = merge_cv(valid_draft("en"))

    assert composition["education_list"][0]["university_en"] == "Gotham University"
    assert composition["certification_list"][0]["name_en"]
