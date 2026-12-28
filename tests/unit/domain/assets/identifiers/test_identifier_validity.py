"""Tests for AssetIdentifier validity periods."""

from datetime import datetime, timezone

import pytest

from pqc_inventory.domain.assets.identifiers import AssetIdentifier

# =========================================================
# Validity period construction
# =========================================================


def test_identifier_accepts_validity_period():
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


def test_identifier_allows_unknown_validity():
    """Allow identifiers without known validity information."""

    identifier = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
    )

    assert identifier.valid_from is None
    assert identifier.valid_until is None


# =========================================================
# Timestamp validation
# =========================================================


@pytest.mark.parametrize(
    "field_name",
    ["valid_from", "valid_until"],
)
def test_identifier_rejects_naive_datetime(field_name):
    """Require timezone-aware validity timestamps."""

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
def test_identifier_rejects_invalid_datetime_type(field_name):
    """Require datetime objects for validity timestamps."""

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


# =========================================================
# Immutability
# =========================================================


def test_identifier_validity_is_immutable():
    """Prevent modification of validity timestamps."""

    identifier = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        valid_from=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )

    with pytest.raises(AttributeError):
        identifier.valid_from = datetime(2026, 2, 1, tzinfo=timezone.utc)
