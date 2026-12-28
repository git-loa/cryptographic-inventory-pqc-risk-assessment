"""Tests for AssetRelationship validity periods."""

from datetime import datetime, timezone
from uuid import uuid4

import pytest

from pqc_inventory.domain.assets.enums import RelationshipType
from pqc_inventory.domain.assets.relationships import AssetRelationship

# =========================================================
# Validity period construction
# =========================================================


def test_relationship_accepts_validity_period():
    """Accept a valid relationship validity period."""

    valid_from = datetime(2026, 1, 1, tzinfo=timezone.utc)
    valid_until = datetime(2026, 12, 31, tzinfo=timezone.utc)

    relationship = AssetRelationship(
        source_asset_id=uuid4(),
        target_asset_id=uuid4(),
        relationship_type=RelationshipType.USES,
        valid_from=valid_from,
        valid_until=valid_until,
    )

    assert relationship.valid_from == valid_from
    assert relationship.valid_until == valid_until


def test_relationship_allows_open_ended_validity():
    """Allow a known start date without an end date."""

    valid_from = datetime(2026, 1, 1, tzinfo=timezone.utc)

    relationship = AssetRelationship(
        source_asset_id=uuid4(),
        target_asset_id=uuid4(),
        relationship_type=RelationshipType.USES,
        valid_from=valid_from,
    )

    assert relationship.valid_from == valid_from
    assert relationship.valid_until is None


def test_relationship_allows_unknown_validity():
    """Allow relationships with unknown validity timestamps."""

    relationship = AssetRelationship(
        source_asset_id=uuid4(),
        target_asset_id=uuid4(),
        relationship_type=RelationshipType.USES,
    )

    assert relationship.valid_from is None
    assert relationship.valid_until is None


# =========================================================
# Validity timestamp validation
# =========================================================


@pytest.mark.parametrize(
    "field_name",
    ["valid_from", "valid_until"],
)
def test_relationship_rejects_naive_datetime(field_name):
    """Require timezone-aware validity timestamps."""

    with pytest.raises(ValueError, match="timezone-aware"):
        AssetRelationship(
            source_asset_id=uuid4(),
            target_asset_id=uuid4(),
            relationship_type=RelationshipType.USES,
            **{field_name: datetime(2026, 1, 1)},
        )


@pytest.mark.parametrize(
    "field_name",
    ["valid_from", "valid_until"],
)
def test_relationship_rejects_invalid_datetime_type(field_name):
    """Require datetime objects for validity timestamps."""

    with pytest.raises(TypeError, match="datetime"):
        AssetRelationship(
            source_asset_id=uuid4(),
            target_asset_id=uuid4(),
            relationship_type=RelationshipType.USES,
            **{field_name: "2026-01-01"},
        )


def test_relationship_rejects_reversed_validity_period():
    """Reject periods whose end precedes their start."""

    valid_from = datetime(2026, 12, 31, tzinfo=timezone.utc)
    valid_until = datetime(2026, 1, 1, tzinfo=timezone.utc)

    with pytest.raises(ValueError, match="valid_from"):
        AssetRelationship(
            source_asset_id=uuid4(),
            target_asset_id=uuid4(),
            relationship_type=RelationshipType.USES,
            valid_from=valid_from,
            valid_until=valid_until,
        )
