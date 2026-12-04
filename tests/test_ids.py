"""Identyfikatory: UUID v7 z bieżącym znacznikiem czasu, nadawane wyłącznie przez serwer."""

from datetime import UTC, datetime

from core.ids import new_id


def test_new_id_is_uuid7_with_current_timestamp():
    before_ms = int(datetime.now(UTC).timestamp() * 1000)
    identifier = new_id()
    after_ms = int(datetime.now(UTC).timestamp() * 1000)

    assert len(identifier) == 36
    assert identifier[14] == "7"
    assert identifier[19] in "89ab"

    timestamp_ms = int(identifier.replace("-", "")[:12], 16)
    assert before_ms - 1 <= timestamp_ms <= after_ms + 1


def test_new_id_does_not_repeat():
    assert len({new_id() for _ in range(1000)}) == 1000
