"""Tests for IP address normalization."""

import pytest

from pqc_inventory.application.assets.identifier_normalization import (
    normalize_ip_address,
)

# =========================================================
# Valid IP addresses
# =========================================================


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("192.0.2.1", "192.0.2.1"),
        ("203.0.113.10", "203.0.113.10"),
        (
            "2001:0db8:0000:0000:0000:0000:0000:0001",
            "2001:db8::1",
        ),
        ("2001:DB8::1", "2001:db8::1"),
        ("::1", "::1"),
        ("::", "::"),
    ],
)
def test_normalize_ip_address(value, expected):
    """Return canonical IPv4 and IPv6 representations."""

    assert normalize_ip_address(value) == expected


# =========================================================
# Invalid IP addresses
# =========================================================


@pytest.mark.parametrize(
    "value",
    [
        "",
        " ",
        "192.0.2.999",
        "example.com",
        "2001:db8:::1",
        "fe80::1%eth0",
        "fe80::1%1",
        "192.0.2.1%eth0",
        " 192.0.2.1",
        "192.0.2.1 ",
        "192.0.2.1:443",
        "192.0.2.1/24",
        "01.2.3.4",
    ],
)
def test_normalize_ip_address_rejects_invalid_values(value):
    """Reject malformed or unsupported IP representations."""

    with pytest.raises(ValueError):
        normalize_ip_address(value)


# =========================================================
# Input type validation
# =========================================================


@pytest.mark.parametrize(
    "value",
    [
        123,
        None,
        b"192.0.2.1",
        ["192.0.2.1"],
    ],
)
def test_normalize_ip_address_rejects_non_string(value):
    """Require IP addresses to be strings."""

    with pytest.raises(TypeError):
        normalize_ip_address(value)
