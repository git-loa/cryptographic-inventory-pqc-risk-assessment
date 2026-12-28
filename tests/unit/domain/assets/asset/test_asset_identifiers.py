"""Tests for external identifiers associated with assets."""

import pytest

from pqc_inventory.domain.assets.asset import Asset
from pqc_inventory.domain.assets.enums import AssetType
from pqc_inventory.domain.assets.identifiers import AssetIdentifier

# =========================================================
# Identifier association
# =========================================================


def test_asset_accepts_external_identifiers():
    """Associate multiple external identifiers with an asset."""

    identifiers = (
        AssetIdentifier(
            namespace="hostname",
            value="example.com",
        ),
        AssetIdentifier(
            namespace="ip_address",
            value="192.0.2.10",
        ),
    )

    asset = Asset(
        asset_type=AssetType.NETWORK_SERVICE,
        name="Example HTTPS Service",
        identifiers=identifiers,
    )

    assert asset.identifiers == identifiers
    assert len(asset.identifiers) == 2


def test_asset_allows_no_external_identifiers():
    """Allow an asset without externally assigned identifiers."""

    asset = Asset(
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
    )

    assert not asset.identifiers


# =========================================================
# Identifier collection validation
# =========================================================


def test_asset_rejects_list_of_identifiers():
    """Require an immutable tuple of identifiers."""

    identifier = AssetIdentifier(
        namespace="hostname",
        value="example.com",
    )

    with pytest.raises(TypeError, match="tuple"):
        Asset(
            asset_type=AssetType.APPLICATION,
            name="Payment Application",
            identifiers=[identifier],
        )


def test_asset_rejects_invalid_identifier_objects():
    """Require AssetIdentifier instances."""

    with pytest.raises(TypeError, match="AssetIdentifier"):
        Asset(
            asset_type=AssetType.APPLICATION,
            name="Payment Application",
            identifiers=("example.com",),
        )


def test_asset_rejects_duplicate_identifiers():
    """Prevent duplicate external identifiers."""

    identifier = AssetIdentifier(
        namespace="hostname",
        value="example.com",
    )

    with pytest.raises(ValueError, match="unique"):
        Asset(
            asset_type=AssetType.NETWORK_SERVICE,
            name="Example HTTPS Service",
            identifiers=(identifier, identifier),
        )
