"""Tests for Asset identity and basic attributes."""

from dataclasses import FrozenInstanceError
from uuid import UUID

import pytest

from pqc_inventory.domain.assets.asset import Asset
from pqc_inventory.domain.assets.enums import AssetType

# =========================================================
# Asset identity
# =========================================================


def test_asset_generates_uuid():
    """Generate an internal UUID when none is supplied."""

    asset = Asset(
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
    )

    assert isinstance(asset.asset_id, UUID)


def test_asset_accepts_supplied_uuid():
    """Accept an explicitly supplied UUID."""

    asset_id = UUID("12345678-1234-5678-1234-567812345678")

    asset = Asset(
        asset_id=asset_id,
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
    )

    assert asset.asset_id == asset_id


def test_assets_receive_distinct_identifiers():
    """Generate distinct identifiers for different assets."""

    first = Asset(
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
    )
    second = Asset(
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
    )

    assert first.asset_id != second.asset_id


def test_asset_rejects_invalid_uuid():
    """Require an actual UUID for asset identity."""

    with pytest.raises(TypeError, match="UUID"):
        Asset(
            asset_id="invalid",
            asset_type=AssetType.APPLICATION,
            name="Payment Application",
        )


# =========================================================
# Asset classification
# =========================================================


def test_asset_rejects_invalid_asset_type():
    """Require an AssetType enumeration member."""

    with pytest.raises(TypeError, match="AssetType"):
        Asset(
            asset_type="application",
            name="Payment Application",
        )


# =========================================================
# Asset attributes
# =========================================================


@pytest.mark.parametrize("name", ["", "   "])
def test_asset_rejects_empty_name(name):
    """Require a non-empty asset name."""

    with pytest.raises(ValueError, match="name"):
        Asset(
            asset_type=AssetType.APPLICATION,
            name=name,
        )


def test_asset_rejects_non_string_name():
    """Require the asset name to be a string."""

    with pytest.raises(TypeError, match="name"):
        Asset(
            asset_type=AssetType.APPLICATION,
            name=123,
        )


def test_asset_allows_missing_description():
    """Allow an asset without a description."""

    asset = Asset(
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
    )

    assert asset.description is None


def test_asset_rejects_empty_description():
    """Reject whitespace-only descriptions."""

    with pytest.raises(ValueError, match="description"):
        Asset(
            asset_type=AssetType.APPLICATION,
            name="Payment Application",
            description="   ",
        )


# =========================================================
# Immutability
# =========================================================


def test_asset_is_immutable():
    """Prevent modification of Asset attributes."""

    asset = Asset(
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
    )

    with pytest.raises(FrozenInstanceError):
        asset.name = "Another Application"
