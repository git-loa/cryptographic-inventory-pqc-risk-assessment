"""Tests for datetime and interval validation."""

from datetime import datetime, timezone

import pytest

from pqc_inventory.domain.assets._validation import (
    validate_aware_datetime,
    validate_datetime_interval,
)

# =========================================================
# Timezone-aware datetime
# =========================================================


def test_aware_datetime_accepts_valid_value():
    """Accept a timezone-aware datetime."""

    value = datetime(2026, 1, 1, tzinfo=timezone.utc)

    validate_aware_datetime(value, "created_at")


def test_aware_datetime_accepts_none():
    """Allow an unavailable optional timestamp."""

    validate_aware_datetime(None, "created_at")


def test_aware_datetime_rejects_naive_value():
    """Require timezone-aware datetime values."""

    with pytest.raises(ValueError, match="timezone-aware"):
        validate_aware_datetime(
            datetime(2026, 1, 1),
            "created_at",
        )


@pytest.mark.parametrize(
    "value",
    ["2026-01-01", 123, True],
)
def test_aware_datetime_rejects_invalid_types(value):
    """Require datetime objects."""

    with pytest.raises(TypeError, match="datetime"):
        validate_aware_datetime(value, "created_at")


# =========================================================
# Datetime intervals
# =========================================================


def test_datetime_interval_accepts_valid_range():
    """Accept chronological timestamps."""

    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 2, 1, tzinfo=timezone.utc)

    validate_datetime_interval(start, end, "start", "end")


def test_datetime_interval_accepts_equal_boundaries():
    """Allow identical start and end timestamps."""

    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)

    validate_datetime_interval(
        timestamp,
        timestamp,
        "start",
        "end",
    )


@pytest.mark.parametrize(
    ("start", "end"),
    [
        (None, None),
        (None, datetime(2026, 1, 1, tzinfo=timezone.utc)),
        (datetime(2026, 1, 1, tzinfo=timezone.utc), None),
    ],
)
def test_datetime_interval_accepts_missing_boundaries(start, end):
    """Allow unknown interval boundaries."""

    validate_datetime_interval(start, end, "start", "end")


def test_datetime_interval_rejects_reversed_range():
    """Reject an end timestamp preceding the start."""

    start = datetime(2026, 2, 1, tzinfo=timezone.utc)
    end = datetime(2026, 1, 1, tzinfo=timezone.utc)

    with pytest.raises(ValueError, match="start"):
        validate_datetime_interval(start, end, "start", "end")


def test_datetime_interval_rejects_naive_boundary():
    """Require timezone-aware interval boundaries."""

    with pytest.raises(ValueError, match="timezone-aware"):
        validate_datetime_interval(
            datetime(2026, 1, 1),
            None,
            "start",
            "end",
        )


def test_datetime_interval_rejects_invalid_boundary_type():
    """Require datetime objects for interval boundaries."""

    with pytest.raises(TypeError, match="datetime"):
        validate_datetime_interval(
            "2026-01-01",
            None,
            "start",
            "end",
        )
