from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from app.status_rules import compute_overall, compute_status

NOW = datetime(2026, 11, 26, 12, 0, tzinfo=UTC)


def check(is_up, minutes_ago):
    return SimpleNamespace(is_up=is_up, checked_at=NOW - timedelta(minutes=minutes_ago))


@pytest.mark.parametrize(
    "last_check, in_maintenance, expected",
    [
        (check(True, 1), False, "operational"),
        (check(False, 1), False, "down"),
        (None, False, "unknown"),
        (check(True, 1), True, "maintenance"),
        (check(False, 1), True, "maintenance"),
        (check(True, 30), False, "unknown"),
    ],
)
def test_compute_status(last_check, in_maintenance, expected):
    assert compute_status(last_check, in_maintenance, NOW) == expected


@pytest.mark.parametrize(
    "statuses, expected",
    [
        (["operational"], "operational"),
        (["operational", "unknown"], "unknown"),
        (["unknown", "maintenance"], "maintenance"),
        (["operational", "maintenance"], "maintenance"),
        (["maintenance", "down"], "down"),
        (["unknown", "operational", "down"], "down"),
        (["down", "down"], "down"),
        ([], "unknown"),
    ],
)
def test_compute_overall(statuses, expected):
    assert compute_overall(statuses) == expected
