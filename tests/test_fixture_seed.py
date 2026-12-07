"""Seed fixtures odmawia, gdy w bazach są już dane użytkownika."""

from fixtures.seed import has_seeded_data, seed_personal_profile, seed_qualification_note


def test_empty_homes_accept_the_fixture():
    assert has_seeded_data() is False


def test_seeded_homes_refuse_a_second_seed():
    seed_qualification_note("bruce_wayne")
    seed_personal_profile("bruce_wayne")

    assert has_seeded_data() is True
