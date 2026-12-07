"""Golden path: notatka → draft → zapis → odczyt → nowa rewizja → kompozycja z profilem."""

from core.merge import compose_application
from mcp_server import dispatch_tool_call
from tests.support import valid_draft


def test_full_path_from_note_to_revision(seeded_homes):
    note_envelope = dispatch_tool_call("load_qualification_note", {})
    assert note_envelope["status"] == "ok"
    assert "Wayne Enterprises" in note_envelope["note"]

    created = dispatch_tool_call("create_application", valid_draft())
    assert created["status"] == "ok"
    assert created["revision"] == 1
    assert "/cv/" in created["preview_url"]

    loaded = dispatch_tool_call("load_application", {"application_id": created["application_id"]})
    assert loaded["status"] == "ok"
    assert loaded["revision"] == 1
    assert loaded["cv_draft"]["experience"][0]["company_name"] == "Wayne Enterprises"
    assert loaded["guidelines_hash"]

    revision = dispatch_tool_call("create_cv_revision", {"application_id": created["application_id"]})
    assert revision["status"] == "ok"
    assert revision["revision"] == 2

    composition = compose_application(created["application_id"])
    assert composition["full_name"] == "Bruce Wayne"
    assert composition["experience_list"][0]["company_name"] == "Wayne Enterprises"
    assert composition["education_list"][0]["university_pl"]


def test_application_list_shows_company_from_the_draft(seeded_homes):
    dispatch_tool_call("create_application", valid_draft())

    envelope = dispatch_tool_call("find_application_list", {})

    assert envelope["status"] == "ok"
    assert envelope["application_list"][0]["company_name"] == "Wayne Enterprises"
    assert envelope["application_list"][0]["title_presented"] == "Backend Developer"
