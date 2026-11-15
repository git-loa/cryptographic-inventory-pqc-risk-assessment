"""Tests for DNS identifier normalization."""

import pytest

from pqc_inventory.application.assets.identifier_normalization import (
    normalize_dns_name,
)

# =========================================================
# Valid DNS names
# =========================================================


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("EXAMPLE.COM", "example.com"),
        ("Example.COM.", "example.com"),
        ("example.com.", "example.com"),
        ("Münich.example", "xn--mnich-kva.example"),
        ("localhost", "localhost"),
        ("sub.example.com", "sub.example.com"),
    ],
)
def test_normalize_dns_name(value, expected):
    """Normalize DNS names to lowercase ASCII."""

    assert normalize_dns_name(value) == expected


def test_normalize_dns_name_accepts_maximum_length():
    """Accept a DNS name with a 253-character ASCII representation."""

    value = ".".join(
        [
            "a" * 63,
            "b" * 63,
            "c" * 63,
            "d" * 61,
        ]
    )

    assert len(value) == 253
    assert normalize_dns_name(value) == value


# =========================================================
# Invalid DNS names
# =========================================================


@pytest.mark.parametrize(
    "value",
    [
        "",
        " ",
        " example.com",
        "example.com ",
        "example..com",
        ".example.com",
        "example.com..",
        "*.example.com",
        "example.*.com",
        "https://example.com",
        "example.com:443",
        "invalid_name.example",
        "example com",
        "example\t.com",
        "example\n.com",
        "a" * 64 + ".example",
        ".".join(["a" * 63] * 4),
    ],
)
def test_normalize_dns_name_rejects_invalid_values(value):
    """Reject malformed or unsupported DNS names."""

    with pytest.raises(ValueError):
        normalize_dns_name(value)


# =========================================================
# Input type validation
# =========================================================


@pytest.mark.parametrize(
    "value",
    [
        123,
        None,
        b"example.com",
        ["example.com"],
    ],
)
def test_normalize_dns_name_rejects_non_string(value):
    """Require DNS names to be strings."""

    with pytest.raises(TypeError):
        normalize_dns_name(value)
