"""Tests for AssetRelationship identity and classification."""

from dataclasses import FrozenInstanceError
from uuid import UUID, uuid4

import pytest

from pqc_inventory.domain.assets.enums import RelationshipType
from pqc_inventory.domain.assets.relationships import AssetRelationship

# =========================================================
# Relationship construction
# =========================================================


def test_create_asset_relationship():
    """Create a valid directed asset relationship."""

    source_id = uuid4()
    target_id = uuid4()

    relationship = AssetRelationship(
        source_asset_id=source_id,
        target_asset_id=target_id,
        relationship_type=RelationshipType.USES,
    )

    assert isinstance(relationship.relationship_id, UUID)
    assert relationship.source_asset_id == source_id
    assert relationship.target_asset_id == target_id
    assert relationship.relationship_type is RelationshipType.USES


def test_relationship_generates_unique_uuid():
    """Generate a distinct UUID for each relationship."""

    source_id = uuid4()
    target_id = uuid4()

    first = AssetRelationship(
        source_asset_id=source_id,
        target_asset_id=target_id,
        relationship_type=RelationshipType.USES,
    )

    second = AssetRelationship(
        source_asset_id=source_id,
        target_asset_id=target_id,
        relationship_type=RelationshipType.DEPENDS_ON,
    )

    assert first.relationship_id != second.relationship_id


def test_relationship_accepts_supplied_uuid():
    """Accept an explicitly supplied relationship UUID."""

    relationship_id = uuid4()

    relationship = AssetRelationship(
        relationship_id=relationship_id,
        source_asset_id=uuid4(),
        target_asset_id=uuid4(),
        relationship_type=RelationshipType.HOSTS,
    )

    assert relationship.relationship_id == relationship_id


# =========================================================
# Relationship identity validation
# =========================================================


@pytest.mark.parametrize(
    "field_name",
    [
        "relationship_id",
        "source_asset_id",
        "target_asset_id",
    ],
)
def test_relationship_rejects_invalid_uuid(field_name):
    """Require UUID values for relationship identifiers."""

    attributes = {
        "source_asset_id": uuid4(),
        "target_asset_id": uuid4(),
        "relationship_type": RelationshipType.USES,
    }
    attributes[field_name] = "invalid"

    with pytest.raises(TypeError, match="UUID"):
        AssetRelationship(**attributes)


def test_relationship_rejects_self_reference():
    """Require different source and target assets."""

    asset_id = uuid4()

    with pytest.raises(ValueError, match="different"):
        AssetRelationship(
            source_asset_id=asset_id,
            target_asset_id=asset_id,
            relationship_type=RelationshipType.USES,
        )


def test_relationship_rejects_invalid_relationship_type():
    """Require a RelationshipType enumeration member."""

    with pytest.raises(TypeError, match="RelationshipType"):
        AssetRelationship(
            source_asset_id=uuid4(),
            target_asset_id=uuid4(),
            relationship_type="uses",
        )


# =========================================================
# Immutability
# =========================================================


def test_relationship_is_immutable():
    """Prevent modification of relationship attributes."""

    relationship = AssetRelationship(
        source_asset_id=uuid4(),
        target_asset_id=uuid4(),
        relationship_type=RelationshipType.USES,
    )

    with pytest.raises(FrozenInstanceError):
        relationship.relationship_type = RelationshipType.HOSTS
