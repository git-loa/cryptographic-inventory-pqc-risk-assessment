"""Tests for asset identifiers."""

from datetime import datetime, timezone

import pytest

from pqc_inventory.domain.assets.identifiers import AssetIdentifier

# =========================================================
# Identifier construction
# =========================================================


def test_create_asset_identifier():
    """Create an identifier with all attributes."""

    identifier = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        issuer="DNS",
    )

    assert identifier.namespace == "dns-name"
    assert identifier.value == "example.com"
    assert identifier.issuer == "DNS"
    assert identifier.valid_from is None
    assert identifier.valid_until is None


def test_create_identifier_without_optional_attributes():
    """Allow identifiers without issuer or validity information."""

    identifier = AssetIdentifier(
        namespace="ip-address",
        value="192.0.2.10",
    )

    assert identifier.issuer is None
    assert identifier.valid_from is None
    assert identifier.valid_until is None


def test_create_identifier_with_validity_period():
    """Accept a defined identifier validity period."""

    valid_from = datetime(2026, 1, 1, tzinfo=timezone.utc)
    valid_until = datetime(2026, 6, 1, tzinfo=timezone.utc)

    identifier = AssetIdentifier(
        namespace="ip-address",
        value="192.0.2.10",
        valid_from=valid_from,
        valid_until=valid_until,
    )

    assert identifier.valid_from == valid_from
    assert identifier.valid_until == valid_until


def test_identifier_allows_open_ended_validity():
    """Allow an identifier association without an end date."""

    valid_from = datetime(2026, 1, 1, tzinfo=timezone.utc)

    identifier = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        valid_from=valid_from,
    )

    assert identifier.valid_from == valid_from
    assert identifier.valid_until is None


# =========================================================
# Namespace validation
# =========================================================


@pytest.mark.parametrize("namespace", ["", " ", "\t"])
def test_identifier_rejects_empty_namespace(namespace):
    """Reject empty or whitespace-only namespaces."""

    with pytest.raises(ValueError, match="namespace"):
        AssetIdentifier(
            namespace=namespace,
            value="example.com",
        )


@pytest.mark.parametrize("namespace", [None, 123, True])
def test_identifier_rejects_invalid_namespace_type(namespace):
    """Require the namespace to be a string."""

    with pytest.raises(TypeError, match="namespace"):
        AssetIdentifier(
            namespace=namespace,
            value="example.com",
        )


# =========================================================
# Identifier value validation
# =========================================================


@pytest.mark.parametrize("value", ["", " ", "\t"])
def test_identifier_rejects_empty_value(value):
    """Reject empty or whitespace-only identifier values."""

    with pytest.raises(ValueError, match="value"):
        AssetIdentifier(
            namespace="dns-name",
            value=value,
        )


@pytest.mark.parametrize("value", [None, 123, True, b"example.com"])
def test_identifier_rejects_invalid_value_type(value):
    """Require the identifier value to be a string."""

    with pytest.raises(TypeError, match="value"):
        AssetIdentifier(
            namespace="dns-name",
            value=value,
        )


# =========================================================
# Issuer validation
# =========================================================


@pytest.mark.parametrize("issuer", ["", " ", "\t"])
def test_identifier_rejects_empty_issuer(issuer):
    """Reject empty or whitespace-only issuer values."""

    with pytest.raises(ValueError, match="issuer"):
        AssetIdentifier(
            namespace="dns-name",
            value="example.com",
            issuer=issuer,
        )


@pytest.mark.parametrize("issuer", [123, True, b"DNS"])
def test_identifier_rejects_invalid_issuer_type(issuer):
    """Require an optional issuer to be a string when provided."""

    with pytest.raises(TypeError, match="issuer"):
        AssetIdentifier(
            namespace="dns-name",
            value="example.com",
            issuer=issuer,
        )


# =========================================================
# Validity timestamp validation
# =========================================================


@pytest.mark.parametrize(
    "field_name",
    ["valid_from", "valid_until"],
)
def test_identifier_rejects_naive_validity_datetime(field_name):
    """Require validity timestamps to be timezone-aware."""

    with pytest.raises(ValueError, match="timezone-aware"):
        AssetIdentifier(
            namespace="dns-name",
            value="example.com",
            **{field_name: datetime(2026, 1, 1)},
        )


@pytest.mark.parametrize(
    "field_name",
    ["valid_from", "valid_until"],
)
def test_identifier_rejects_invalid_validity_datetime_type(field_name):
    """Require validity timestamps to be datetime objects."""

    with pytest.raises(TypeError, match="datetime"):
        AssetIdentifier(
            namespace="dns-name",
            value="example.com",
            **{field_name: "2026-01-01"},
        )


def test_identifier_rejects_reversed_validity_period():
    """Reject a validity period whose end precedes its start."""

    with pytest.raises(ValueError, match="valid_from"):
        AssetIdentifier(
            namespace="dns-name",
            value="example.com",
            valid_from=datetime(2026, 6, 1, tzinfo=timezone.utc),
            valid_until=datetime(2026, 1, 1, tzinfo=timezone.utc),
        )


# =========================================================
# Value equality and preservation
# =========================================================


def test_identifiers_with_identical_attributes_are_equal():
    """Recognize identifiers with identical attributes as equal."""

    first = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        issuer="DNS",
    )

    second = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        issuer="DNS",
    )

    assert first == second
    assert hash(first) == hash(second)


def test_different_namespaces_produce_unequal_identifiers():
    """Include the namespace in identifier equality."""

    first = AssetIdentifier(
        namespace="dns-name",
        value="192.0.2.10",
    )

    second = AssetIdentifier(
        namespace="ip-address",
        value="192.0.2.10",
    )

    assert first != second


def test_different_issuers_produce_unequal_identifiers():
    """Include issuer information in identifier equality."""

    first = AssetIdentifier(
        namespace="certificate-serial",
        value="12345",
        issuer="Example CA",
    )

    second = AssetIdentifier(
        namespace="certificate-serial",
        value="12345",
        issuer="Another CA",
    )

    assert first != second


def test_different_validity_periods_produce_unequal_identifiers():
    """Include validity information in identifier equality."""

    first = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        valid_from=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )

    second = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        valid_from=datetime(2026, 2, 1, tzinfo=timezone.utc),
    )

    assert first != second


def test_identifier_preserves_original_namespace_and_value():
    """Preserve the original external identifier representation."""

    identifier = AssetIdentifier(
        namespace="x509-fingerprint-sha256",
        value="AA:BB:CC:DD",
    )

    assert identifier.namespace == "x509-fingerprint-sha256"
    assert identifier.value == "AA:BB:CC:DD"


# =========================================================
# Immutability
# =========================================================


def test_asset_identifier_is_immutable():
    """Prevent modification of identifier attributes."""

    identifier = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        valid_from=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )

    with pytest.raises(AttributeError):
        identifier.value = "other.com"

    with pytest.raises(AttributeError):
        identifier.valid_from = datetime(2026, 2, 1, tzinfo=timezone.utc)
