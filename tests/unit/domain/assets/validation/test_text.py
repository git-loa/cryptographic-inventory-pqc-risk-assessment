"""Tests for text validation."""

import pytest

from pqc_inventory.domain.assets._validation import (
    validate_optional_text,
    validate_required_text,
)

# =========================================================
# Required text
# =========================================================


@pytest.mark.parametrize(
    "value",
    ["example.com", "OpenSSL", "RSA"],
)
def test_required_text_accepts_valid_values(value):
    """Accept non-empty strings."""

    validate_required_text(value, "name")


@pytest.mark.parametrize(
    "value",
    ["", " ", "\t", "\n"],
)
def test_required_text_rejects_empty_values(value):
    """Reject empty and whitespace-only strings."""

    with pytest.raises(ValueError, match="cannot be empty"):
        validate_required_text(value, "name")


@pytest.mark.parametrize(
    "value",
    [None, 123, True, b"example.com"],
)
def test_required_text_rejects_invalid_types(value):
    """Require string values."""

    with pytest.raises(TypeError, match="must be a string"):
        validate_required_text(value, "name")


# =========================================================
# Optional text
# =========================================================


def test_optional_text_accepts_none():
    """Allow unavailable optional text."""

    validate_optional_text(None, "description")


def test_optional_text_accepts_valid_value():
    """Accept populated optional text."""

    validate_optional_text(
        "Cryptographic service",
        "description",
    )


def test_optional_text_rejects_empty_value():
    """Reject empty optional text when supplied."""

    with pytest.raises(ValueError, match="description"):
        validate_optional_text("", "description")


def test_optional_text_rejects_invalid_type():
    """Require optional text to be a string when supplied."""

    with pytest.raises(TypeError, match="description"):
        validate_optional_text(123, "description")
