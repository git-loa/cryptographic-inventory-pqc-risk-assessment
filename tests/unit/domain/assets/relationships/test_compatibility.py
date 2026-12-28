"""Tests for asset relationship compatibility."""

import pytest

from pqc_inventory.domain.assets.asset import Asset
from pqc_inventory.domain.assets.enums import AssetType, RelationshipType
from pqc_inventory.domain.assets.relationship_rules import (
    validate_relationship_compatibility,
)
from pqc_inventory.domain.assets.relationships import AssetRelationship


def _create_asset(asset_type: AssetType) -> Asset:
    """Create an asset for relationship testing."""

    return Asset(
        asset_type=asset_type,
        name=f"Test {asset_type.value}",
    )


def _create_relationship(
    source: Asset,
    target: Asset,
    relationship_type: RelationshipType,
) -> AssetRelationship:
    """Create a relationship between two test assets."""

    return AssetRelationship(
        source_asset_id=source.asset_id,
        target_asset_id=target.asset_id,
        relationship_type=relationship_type,
    )


@pytest.mark.parametrize(
    ("source_type", "target_type", "relationship_type"),
    [
        (AssetType.COMPUTING_SYSTEM, AssetType.APPLICATION, RelationshipType.HOSTS),
        (AssetType.COMPUTING_SYSTEM, AssetType.NETWORK_SERVICE, RelationshipType.HOSTS),
        (AssetType.COMPUTING_SYSTEM, AssetType.APPLICATION, RelationshipType.RUNS),
        (AssetType.APPLICATION, AssetType.NETWORK_SERVICE, RelationshipType.EXPOSES),
        (AssetType.NETWORK_SERVICE, AssetType.CERTIFICATE, RelationshipType.PRESENTS),
        (AssetType.APPLICATION, AssetType.SOFTWARE_COMPONENT, RelationshipType.USES),
        (
            AssetType.SOFTWARE_COMPONENT,
            AssetType.CRYPTOGRAPHIC_SERVICE,
            RelationshipType.PROVIDES,
        ),
        (
            AssetType.CRYPTOGRAPHIC_MODULE,
            AssetType.RANDOMNESS_COMPONENT,
            RelationshipType.DEPENDS_ON,
        ),
        (
            AssetType.CRYPTOGRAPHIC_KEY_REFERENCE,
            AssetType.CRYPTOGRAPHIC_SERVICE,
            RelationshipType.MANAGED_BY,
        ),
        (
            AssetType.CERTIFICATE,
            AssetType.CRYPTOGRAPHIC_KEY_REFERENCE,
            RelationshipType.CONTAINS,
        ),
    ],
)
def test_valid_relationship_combinations_are_accepted(
    source_type,
    target_type,
    relationship_type,
):
    """Accept permitted asset classification combinations."""

    source = _create_asset(source_type)
    target = _create_asset(target_type)
    relationship = _create_relationship(source, target, relationship_type)

    validate_relationship_compatibility(relationship, source, target)


@pytest.mark.parametrize(
    ("source_type", "target_type", "relationship_type"),
    [
        (AssetType.CERTIFICATE, AssetType.COMPUTING_SYSTEM, RelationshipType.HOSTS),
        (AssetType.APPLICATION, AssetType.SOFTWARE_COMPONENT, RelationshipType.RUNS),
        (AssetType.NETWORK_SERVICE, AssetType.APPLICATION, RelationshipType.EXPOSES),
        (AssetType.CERTIFICATE, AssetType.NETWORK_SERVICE, RelationshipType.PRESENTS),
        (
            AssetType.APPLICATION,
            AssetType.CRYPTOGRAPHIC_SERVICE,
            RelationshipType.PROVIDES,
        ),
        (
            AssetType.RANDOMNESS_COMPONENT,
            AssetType.NETWORK_SERVICE,
            RelationshipType.MANAGED_BY,
        ),
        (
            AssetType.CRYPTOGRAPHIC_KEY_REFERENCE,
            AssetType.COMPUTING_SYSTEM,
            RelationshipType.CONTAINS,
        ),
    ],
)
def test_invalid_relationship_combinations_are_rejected(
    source_type,
    target_type,
    relationship_type,
):
    """Reject incompatible asset classification combinations."""

    source = _create_asset(source_type)
    target = _create_asset(target_type)
    relationship = _create_relationship(source, target, relationship_type)

    with pytest.raises(ValueError):
        validate_relationship_compatibility(relationship, source, target)


@pytest.mark.parametrize("argument", ["source_asset", "target_asset"])
def test_relationship_rejects_incorrect_asset_reference(argument):
    """Reject unrelated assets even when their classifications match."""

    source = _create_asset(AssetType.APPLICATION)
    target = _create_asset(AssetType.NETWORK_SERVICE)
    relationship = _create_relationship(source, target, RelationshipType.EXPOSES)

    arguments = {
        "relationship": relationship,
        "source_asset": source,
        "target_asset": target,
    }

    original_asset = arguments[argument]
    unrelated_asset = _create_asset(original_asset.asset_type)

    assert unrelated_asset.asset_id != original_asset.asset_id

    arguments[argument] = unrelated_asset

    with pytest.raises(ValueError, match=argument):
        validate_relationship_compatibility(**arguments)


@pytest.mark.parametrize(
    "argument",
    ["relationship", "source_asset", "target_asset"],
)
@pytest.mark.parametrize("invalid_value", [None, "invalid"])
def test_relationship_validator_rejects_invalid_objects(
    argument,
    invalid_value,
):
    """Reject objects that violate the validator contract."""

    source = _create_asset(AssetType.APPLICATION)
    target = _create_asset(AssetType.NETWORK_SERVICE)
    relationship = _create_relationship(source, target, RelationshipType.EXPOSES)

    arguments = {
        "relationship": relationship,
        "source_asset": source,
        "target_asset": target,
    }
    arguments[argument] = invalid_value

    with pytest.raises(TypeError):
        validate_relationship_compatibility(**arguments)
