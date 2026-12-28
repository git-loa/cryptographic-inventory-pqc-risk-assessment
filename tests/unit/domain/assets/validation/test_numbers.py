"""Tests for positive integer validation."""

import pytest

from pqc_inventory.domain.assets._validation import (
    validate_positive_integer,
)

# =========================================================
# Valid values
# =========================================================


@pytest.mark.parametrize(
    "value",
    [1, 2048, 4096, 65535],
)
def test_positive_integer_accepts_valid_values(value):
    """Accept positive integers."""

    validate_positive_integer(value, "key_size_bits")


def test_positive_integer_accepts_none():
    """Allow unavailable optional integer values."""

    validate_positive_integer(None, "key_size_bits")


# =========================================================
# Invalid values
# =========================================================


@pytest.mark.parametrize(
    "value",
    [0, -1, -2048],
)
def test_positive_integer_rejects_non_positive_values(value):
    """Reject zero and negative integers."""

    with pytest.raises(ValueError, match="positive integer"):
        validate_positive_integer(value, "key_size_bits")


@pytest.mark.parametrize(
    "value",
    [True, False, 2048.0, "2048", b"2048"],
)
def test_positive_integer_rejects_invalid_types(value):
    """Reject booleans and non-integer values."""

    with pytest.raises(TypeError, match="must be an integer"):
        validate_positive_integer(value, "key_size_bits")
