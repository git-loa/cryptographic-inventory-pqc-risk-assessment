"""Tests for asset domain enumerations."""

from enum import StrEnum

import pytest

from pqc_inventory.domain.assets.enums import (
    AssetLifecycleStatus,
    AssetType,
    RelationshipType,
)


# pylint: disable=redefined-outer-name
@pytest.mark.parametrize(
    "enum_type",
    [AssetType, AssetLifecycleStatus, RelationshipType],
)
def test_asset_domain_enum_is_string_enumeration(enum_type):
    """Represent asset domain classifications as string enumerations."""

    assert issubclass(enum_type, StrEnum)


@pytest.mark.parametrize(
    ("enum_type", "expected_members"),
    [
        (
            AssetType,
            {
                "COMPUTING_SYSTEM": "computing_system",
                "APPLICATION": "application",
                "NETWORK_SERVICE": "network_service",
                "SOFTWARE_COMPONENT": "software_component",
                "CERTIFICATE": "certificate",
                "CRYPTOGRAPHIC_KEY_REFERENCE": "cryptographic_key_reference",
                "CRYPTOGRAPHIC_MODULE": "cryptographic_module",
                "RANDOMNESS_COMPONENT": "randomness_component",
                "CRYPTOGRAPHIC_SERVICE": "cryptographic_service",
            },
        ),
        (
            AssetLifecycleStatus,
            {
                "UNKNOWN": "unknown",
                "ACTIVE": "active",
                "INACTIVE": "inactive",
                "DECOMMISSIONED": "decommissioned",
            },
        ),
        (
            RelationshipType,
            {
                "HOSTS": "hosts",
                "RUNS": "runs",
                "EXPOSES": "exposes",
                "PRESENTS": "presents",
                "USES": "uses",
                "PROVIDES": "provides",
                "DEPENDS_ON": "depends_on",
                "MANAGED_BY": "managed_by",
                "CONTAINS": "contains",
            },
        ),
    ],
)
def test_asset_domain_enum_members(enum_type, expected_members):
    """Preserve enumeration member names and their associated values."""

    actual_members = {
        name: member.value for name, member in enum_type.__members__.items()
    }

    assert actual_members == expected_members


@pytest.mark.parametrize(
    "enum_type",
    [AssetType, AssetLifecycleStatus, RelationshipType],
)
def test_asset_domain_enum_values_are_unique(enum_type):
    """Prevent duplicate enumeration values and unintended aliases."""

    assert len(enum_type.__members__) == len(enum_type)


@pytest.mark.parametrize(
    "member",
    [
        *AssetType,
        *AssetLifecycleStatus,
        *RelationshipType,
    ],
)
def test_asset_domain_enum_string_representation(member):
    """Return the underlying value when converted to a string."""

    assert str(member) == member.value
