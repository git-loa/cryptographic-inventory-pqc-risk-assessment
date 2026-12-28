"""Tests for exhaustive relationship rule coverage."""

import pytest

from pqc_inventory.domain.assets.asset import Asset
from pqc_inventory.domain.assets.enums import (
    AssetType,
    RelationshipType,
)
from pqc_inventory.domain.assets.relationship_rules import (
    _RELATIONSHIP_RULES,
    validate_relationship_compatibility,
)
from pqc_inventory.domain.assets.relationships import AssetRelationship

# =========================================================
# Test helpers
# =========================================================


def _create_asset(asset_type: AssetType) -> Asset:
    """Create an Asset for compatibility testing."""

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


# =========================================================
# Exhaustive compatibility testing
# =========================================================


def test_relationship_validator_enforces_all_declared_rules():
    """Enforce every declared rule across all asset combinations."""

    for relationship_type, rule in _RELATIONSHIP_RULES.items():
        for source_type in AssetType:
            for target_type in AssetType:
                source = _create_asset(source_type)
                target = _create_asset(target_type)

                relationship = _create_relationship(
                    source,
                    target,
                    relationship_type,
                )

                is_compatible = (
                    source_type in rule.source_types
                    and target_type in rule.target_types
                )

                if is_compatible:
                    validate_relationship_compatibility(
                        relationship,
                        source,
                        target,
                    )
                    continue

                with pytest.raises(ValueError):
                    validate_relationship_compatibility(
                        relationship,
                        source,
                        target,
                    )
