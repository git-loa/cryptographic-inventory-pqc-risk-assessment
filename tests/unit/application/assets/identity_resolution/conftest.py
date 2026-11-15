"""Shared fixtures for identity resolution tests."""

import pytest

from pqc_inventory.application.assets.identity_resolution.resolver import (
    AssetIdentityResolver,
)
from pqc_inventory.domain.assets.asset import Asset
from pqc_inventory.domain.assets.enums import AssetType
from pqc_inventory.domain.assets.identifiers import AssetIdentifier

# =========================================================
# Resolver fixture
# =========================================================


@pytest.fixture
def resolver():
    """Provide an asset identity resolver."""

    return AssetIdentityResolver()


# =========================================================
# Certificate factory
# =========================================================


@pytest.fixture
def certificate_factory():
    """Create certificate assets with configurable fingerprints."""

    def create(fingerprints):
        identifiers = tuple(
            AssetIdentifier(
                namespace=namespace,
                value=value,
            )
            for namespace, value in fingerprints
        )

        return Asset(
            asset_type=AssetType.CERTIFICATE,
            name="Test certificate",
            identifiers=identifiers,
        )

    return create


# =========================================================
# Other asset fixture
# =========================================================


@pytest.fixture
def other_asset():
    """Provide a non-certificate asset."""

    return Asset(
        asset_type=AssetType.NETWORK_SERVICE,
        name="Test network service",
    )
