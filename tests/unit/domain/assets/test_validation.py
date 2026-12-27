"""Tests for shared asset domain validation."""

from datetime import datetime, timezone
from uuid import uuid4

import pytest

from pqc_inventory.domain.assets._validation import (
    validate_aware_datetime,
    validate_datetime_interval,
    validate_optional_text,
    validate_positive_integer,
    validate_required_text,
    validate_uuid,
)

# =========================================================
# Required text validation
# =========================================================


@pytest.mark.parametrize(
    "value",
    [
        "example.com",
        "OpenSSL",
        "RSA",
    ],
)
def test_validate_required_text_accepts_valid_text(value):
    """Accept non-empty strings."""

    validate_required_text(value, "name")


@pytest.mark.parametrize(
    "value",
    [
        "",
        " ",
        "\t",
        "\n",
    ],
)
def test_validate_required_text_rejects_empty_text(value):
    """Reject empty and whitespace-only strings."""

    with pytest.raises(ValueError, match="cannot be empty"):
        validate_required_text(value, "name")


@pytest.mark.parametrize(
    "value",
    [
        None,
        123,
        True,
        b"example.com",
    ],
)
def test_validate_required_text_rejects_invalid_types(value):
    """Require a string value."""

    with pytest.raises(TypeError, match="must be a string"):
        validate_required_text(value, "name")


# =========================================================
# Optional text validation
# =========================================================


def test_validate_optional_text_accepts_none():
    """Allow an unavailable optional string."""

    validate_optional_text(None, "description")


def test_validate_optional_text_accepts_valid_text():
    """Accept a populated optional string."""

    validate_optional_text(
        "Cryptographic service",
        "description",
    )


def test_validate_optional_text_rejects_empty_text():
    """Reject empty optional strings when supplied."""

    with pytest.raises(ValueError, match="description"):
        validate_optional_text("", "description")


def test_validate_optional_text_rejects_invalid_type():
    """Require an optional string to have the correct type."""

    with pytest.raises(TypeError, match="description"):
        validate_optional_text(123, "description")


# =========================================================
# Positive integer validation
# =========================================================


@pytest.mark.parametrize(
    "value",
    [1, 2048, 4096, 65535],
)
def test_validate_positive_integer_accepts_valid_values(value):
    """Accept positive integers."""

    validate_positive_integer(value, "key_size_bits")


def test_validate_positive_integer_accepts_none():
    """Allow unavailable optional integer values."""

    validate_positive_integer(None, "key_size_bits")


@pytest.mark.parametrize(
    "value",
    [0, -1, -2048],
)
def test_validate_positive_integer_rejects_non_positive_values(value):
    """Require positive integer values."""

    with pytest.raises(ValueError, match="positive integer"):
        validate_positive_integer(value, "key_size_bits")


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        2048.0,
        "2048",
        b"2048",
    ],
)
def test_validate_positive_integer_rejects_invalid_types(value):
    """Reject booleans and non-integer values."""

    with pytest.raises(TypeError, match="must be an integer"):
        validate_positive_integer(value, "key_size_bits")


# =========================================================
# UUID validation
# =========================================================


def test_validate_uuid_accepts_uuid():
    """Accept a valid UUID."""

    validate_uuid(uuid4(), "asset_id")


@pytest.mark.parametrize(
    "value",
    [
        None,
        "invalid",
        123,
        True,
    ],
)
def test_validate_uuid_rejects_invalid_values(value):
    """Require an actual UUID instance."""

    with pytest.raises(TypeError, match="UUID"):
        validate_uuid(value, "asset_id")


# =========================================================
# Timezone-aware datetime validation
# =========================================================


def test_validate_aware_datetime_accepts_valid_value():
    """Accept a timezone-aware datetime."""

    value = datetime(2026, 1, 1, tzinfo=timezone.utc)

    validate_aware_datetime(value, "created_at")


def test_validate_aware_datetime_accepts_none():
    """Allow unavailable optional timestamps."""

    validate_aware_datetime(None, "created_at")


def test_validate_aware_datetime_rejects_naive_datetime():
    """Require timezone-aware datetime values."""

    with pytest.raises(ValueError, match="timezone-aware"):
        validate_aware_datetime(
            datetime(2026, 1, 1),
            "created_at",
        )


@pytest.mark.parametrize(
    "value",
    [
        "2026-01-01",
        123,
        True,
    ],
)
def test_validate_aware_datetime_rejects_invalid_types(value):
    """Require datetime objects."""

    with pytest.raises(TypeError, match="datetime"):
        validate_aware_datetime(value, "created_at")


# =========================================================
# Datetime interval validation
# =========================================================


def test_validate_datetime_interval_accepts_valid_range():
    """Accept chronological timestamps."""

    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 2, 1, tzinfo=timezone.utc)

    validate_datetime_interval(start, end, "start", "end")


def test_validate_datetime_interval_accepts_equal_boundaries():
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
def test_validate_datetime_interval_accepts_missing_boundaries(
    start,
    end,
):
    """Allow unknown interval boundaries."""

    validate_datetime_interval(start, end, "start", "end")


def test_validate_datetime_interval_rejects_reversed_range():
    """Reject an end timestamp preceding the start."""

    start = datetime(2026, 2, 1, tzinfo=timezone.utc)
    end = datetime(2026, 1, 1, tzinfo=timezone.utc)

    with pytest.raises(ValueError, match="start"):
        validate_datetime_interval(start, end, "start", "end")


def test_validate_datetime_interval_rejects_naive_boundary():
    """Require both interval boundaries to be timezone-aware."""

    start = datetime(2026, 1, 1)

    with pytest.raises(ValueError, match="timezone-aware"):
        validate_datetime_interval(
            start,
            None,
            "start",
            "end",
        )


def test_validate_datetime_interval_rejects_invalid_boundary_type():
    """Require datetime objects for interval boundaries."""

    with pytest.raises(TypeError, match="datetime"):
        validate_datetime_interval(
            "2026-01-01",
            None,
            "start",
            "end",
        )
