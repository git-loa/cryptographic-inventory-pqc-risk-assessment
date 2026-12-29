"""Tests for required and optional datetime validation."""

from datetime import datetime, timedelta, timezone, tzinfo

import pytest

from pqc_inventory.domain.assets._validation import (
    validate_datetime_interval,
    validate_optional_datetime,
    validate_required_datetime,
    validate_required_datetime_interval,
)

_START = datetime(2026, 1, 1, tzinfo=timezone.utc)
_END = datetime(2026, 2, 1, tzinfo=timezone.utc)


class _UndefinedOffset(tzinfo):
    """Represent timezone information without a defined UTC offset."""

    def utcoffset(self, dt: datetime | None) -> timedelta | None:
        """Return an undefined UTC offset."""
        return None

    def dst(self, dt: datetime | None) -> timedelta | None:
        """Return an undefined daylight-saving adjustment."""
        return None

    def tzname(self, dt: datetime | None) -> str | None:
        """Return an undefined timezone name."""
        return None


@pytest.mark.parametrize(
    "validator",
    [validate_required_datetime, validate_optional_datetime],
)
@pytest.mark.parametrize(
    "value",
    [
        _START,
        datetime(
            2026,
            1,
            1,
            tzinfo=timezone(timedelta(hours=-5)),
        ),
    ],
)
def test_datetime_accepts_aware_value(validator, value):
    """Accept timezone-aware datetime values."""

    validator(value, "timestamp")


@pytest.mark.parametrize(
    "validator",
    [validate_required_datetime, validate_optional_datetime],
)
@pytest.mark.parametrize(
    "value",
    [
        datetime(2026, 1, 1),
        datetime(2026, 1, 1, tzinfo=_UndefinedOffset()),
    ],
)
def test_datetime_rejects_naive_value(validator, value):
    """Reject timestamps without a defined UTC offset."""

    with pytest.raises(ValueError, match="timezone-aware"):
        validator(value, "timestamp")


@pytest.mark.parametrize(
    "validator",
    [validate_required_datetime, validate_optional_datetime],
)
@pytest.mark.parametrize("value", ["2026-01-01", 123, True])
def test_datetime_rejects_invalid_types(validator, value):
    """Require datetime objects when values are supplied."""

    with pytest.raises(TypeError, match="timestamp must be a datetime"):
        validator(value, "timestamp")


def test_required_datetime_rejects_none():
    """Reject a missing mandatory timestamp."""

    with pytest.raises(TypeError, match="timestamp must be a datetime"):
        validate_required_datetime(None, "timestamp")


def test_optional_datetime_accepts_none():
    """Accept an unavailable optional timestamp."""

    validate_optional_datetime(None, "timestamp")


@pytest.mark.parametrize(
    "validator",
    [
        validate_required_datetime_interval,
        validate_datetime_interval,
    ],
)
@pytest.mark.parametrize(
    ("start", "end"),
    [
        (_START, _END),
        (_START, _START),
    ],
)
def test_interval_accepts_valid_boundaries(validator, start, end):
    """Accept chronological and equal interval boundaries."""

    validator(start, end, "start", "end")


@pytest.mark.parametrize(
    "validator",
    [
        validate_required_datetime_interval,
        validate_datetime_interval,
    ],
)
def test_interval_rejects_reversed_boundaries(validator):
    """Reject an end timestamp preceding the start."""

    with pytest.raises(ValueError, match="start cannot be later than end"):
        validator(_END, _START, "start", "end")


@pytest.mark.parametrize(
    ("start", "end"),
    [
        (None, None),
        (None, _END),
        (_START, None),
    ],
)
def test_optional_interval_accepts_missing_boundaries(start, end):
    """Allow unavailable optional interval boundaries."""

    validate_datetime_interval(start, end, "start", "end")


@pytest.mark.parametrize(
    ("start", "end", "field_name"),
    [
        (None, _END, "start"),
        (_START, None, "end"),
        (None, None, "start"),
    ],
)
def test_required_interval_rejects_missing_boundaries(start, end, field_name):
    """Require both interval boundaries."""

    with pytest.raises(TypeError, match=f"{field_name} must be a datetime"):
        validate_required_datetime_interval(start, end, "start", "end")


@pytest.mark.parametrize(
    "validator",
    [
        validate_required_datetime_interval,
        validate_datetime_interval,
    ],
)
@pytest.mark.parametrize(
    ("start", "end"),
    [
        (datetime(2026, 1, 1), _END),
        (_START, datetime(2026, 2, 1)),
    ],
)
def test_interval_rejects_naive_boundaries(validator, start, end):
    """Require timezone-aware interval boundaries."""

    with pytest.raises(ValueError, match="timezone-aware"):
        validator(start, end, "start", "end")


@pytest.mark.parametrize(
    "validator",
    [
        validate_required_datetime_interval,
        validate_datetime_interval,
    ],
)
@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("2026-01-01", _END),
        (_START, "2026-02-01"),
    ],
)
def test_interval_rejects_invalid_boundary_types(validator, start, end):
    """Require datetime objects for supplied boundaries."""

    with pytest.raises(TypeError, match="datetime"):
        validator(start, end, "start", "end")
