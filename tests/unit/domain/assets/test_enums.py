"""Tests for asset domain enumerations."""

from enum import StrEnum

import pytest

from pqc_inventory.domain.assets.enums import (
    AssetLifecycleStatus,
    AssetType,
    RelationshipType,
)

# =========================================================
# Asset type enumeration
# =========================================================


@pytest.mark.parametrize(
    "asset_type",
    [
        AssetType.COMPUTING_SYSTEM,
        AssetType.APPLICATION,
        AssetType.NETWORK_SERVICE,
        AssetType.SOFTWARE_COMPONENT,
        AssetType.CERTIFICATE,
        AssetType.CRYPTOGRAPHIC_KEY_REFERENCE,
        AssetType.CRYPTOGRAPHIC_MODULE,
        AssetType.RANDOMNESS_COMPONENT,
        AssetType.CRYPTOGRAPHIC_SERVICE,
    ],
)
def test_asset_type_is_string_enumeration(asset_type):
    """Represent asset classifications as string enumerations."""

    assert isinstance(asset_type, StrEnum)
    assert isinstance(asset_type, str)


def test_asset_type_values():
    """Preserve the defined asset classification values."""

    assert {member.value for member in AssetType} == {
        "computing_system",
        "application",
        "network_service",
        "software_component",
        "certificate",
        "cryptographic_key_reference",
        "cryptographic_module",
        "randomness_component",
        "cryptographic_service",
    }


def test_asset_type_values_are_unique():
    """Prevent duplicate asset classification values."""

    values = [member.value for member in AssetType]

    assert len(values) == len(set(values))


# =========================================================
# Asset lifecycle status enumeration
# =========================================================


@pytest.mark.parametrize(
    "status",
    [
        AssetLifecycleStatus.UNKNOWN,
        AssetLifecycleStatus.ACTIVE,
        AssetLifecycleStatus.INACTIVE,
        AssetLifecycleStatus.DECOMMISSIONED,
    ],
)
def test_asset_lifecycle_status_is_string_enumeration(status):
    """Represent lifecycle statuses as string enumerations."""

    assert isinstance(status, StrEnum)
    assert isinstance(status, str)


def test_asset_lifecycle_status_values():
    """Preserve the defined lifecycle status values."""

    assert {member.value for member in AssetLifecycleStatus} == {
        "unknown",
        "active",
        "inactive",
        "decommissioned",
    }


def test_asset_lifecycle_status_values_are_unique():
    """Prevent duplicate lifecycle status values."""

    values = [member.value for member in AssetLifecycleStatus]

    assert len(values) == len(set(values))


# =========================================================
# Relationship type enumeration
# =========================================================


@pytest.mark.parametrize(
    "relationship_type",
    [
        RelationshipType.HOSTS,
        RelationshipType.RUNS,
        RelationshipType.EXPOSES,
        RelationshipType.PRESENTS,
        RelationshipType.USES,
        RelationshipType.PROVIDES,
        RelationshipType.DEPENDS_ON,
        RelationshipType.MANAGED_BY,
        RelationshipType.CONTAINS,
    ],
)
def test_relationship_type_is_string_enumeration(relationship_type):
    """Represent relationship classifications as string enumerations."""

    assert isinstance(relationship_type, StrEnum)
    assert isinstance(relationship_type, str)


def test_relationship_type_values():
    """Preserve the defined relationship classification values."""

    assert {member.value for member in RelationshipType} == {
        "hosts",
        "runs",
        "exposes",
        "presents",
        "uses",
        "provides",
        "depends_on",
        "managed_by",
        "contains",
    }


def test_relationship_type_values_are_unique():
    """Prevent duplicate relationship classification values."""

    values = [member.value for member in RelationshipType]

    assert len(values) == len(set(values))


# =========================================================
# String representation
# =========================================================


@pytest.mark.parametrize(
    ("member", "expected"),
    [
        (AssetType.CERTIFICATE, "certificate"),
        (AssetLifecycleStatus.ACTIVE, "active"),
        (RelationshipType.PRESENTS, "presents"),
    ],
)
def test_enum_string_representation(member, expected):
    """Return the underlying string value when converted to a string."""

    assert str(member) == expected
