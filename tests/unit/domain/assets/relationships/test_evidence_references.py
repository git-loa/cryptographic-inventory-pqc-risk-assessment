"""Tests for relationship evidence references."""

from uuid import uuid4

import pytest

from pqc_inventory.domain.assets.enums import RelationshipType
from pqc_inventory.domain.assets.relationships import AssetRelationship

# =========================================================
# Evidence reference association
# =========================================================


def test_relationship_accepts_evidence_references():
    """Associate multiple supporting evidence identifiers."""

    evidence_ids = (uuid4(), uuid4())

    relationship = AssetRelationship(
        source_asset_id=uuid4(),
        target_asset_id=uuid4(),
        relationship_type=RelationshipType.USES,
        evidence_references=evidence_ids,
    )

    assert relationship.evidence_references == evidence_ids


def test_relationship_allows_no_evidence_references():
    """Allow relationships without supporting evidence."""

    relationship = AssetRelationship(
        source_asset_id=uuid4(),
        target_asset_id=uuid4(),
        relationship_type=RelationshipType.HOSTS,
    )

    assert not relationship.evidence_references


# =========================================================
# Evidence reference validation
# =========================================================


def test_relationship_rejects_list_of_evidence_references():
    """Require an immutable tuple of evidence identifiers."""

    with pytest.raises(TypeError, match="tuple"):
        AssetRelationship(
            source_asset_id=uuid4(),
            target_asset_id=uuid4(),
            relationship_type=RelationshipType.USES,
            evidence_references=[uuid4()],
        )


def test_relationship_rejects_invalid_evidence_reference():
    """Require every evidence reference to be a UUID."""

    with pytest.raises(TypeError, match="UUID"):
        AssetRelationship(
            source_asset_id=uuid4(),
            target_asset_id=uuid4(),
            relationship_type=RelationshipType.USES,
            evidence_references=(uuid4(), "invalid"),
        )


def test_relationship_rejects_duplicate_evidence_references():
    """Prevent duplicate supporting evidence identifiers."""

    evidence_id = uuid4()

    with pytest.raises(ValueError, match="unique"):
        AssetRelationship(
            source_asset_id=uuid4(),
            target_asset_id=uuid4(),
            relationship_type=RelationshipType.USES,
            evidence_references=(evidence_id, evidence_id),
        )
