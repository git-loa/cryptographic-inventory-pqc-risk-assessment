"""Tests for Asset lifecycle status transitions."""

from datetime import datetime, timedelta, timezone

import pytest

from pqc_inventory.domain.assets.asset import Asset, AssetLifecycle
from pqc_inventory.domain.assets.enums import AssetLifecycleStatus, AssetType


@pytest.fixture
def asset() -> Asset:
    """Create an asset with deterministic lifecycle timestamps."""

    created = datetime(2026, 1, 1, tzinfo=timezone.utc)

    return Asset(
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
        lifecycle=AssetLifecycle(
            created_at=created,
            updated_at=created,
        ),
    )


# pylint: disable=redefined-outer-name
@pytest.mark.parametrize(
    "status",
    [
        AssetLifecycleStatus.ACTIVE,
        AssetLifecycleStatus.INACTIVE,
        AssetLifecycleStatus.DECOMMISSIONED,
    ],
)
def test_lifecycle_update_changes_status(asset, status):
    """Update the asset to the requested lifecycle status."""

    updated_asset = asset.with_lifecycle_status(status)

    assert updated_asset.lifecycle_status is status


def test_lifecycle_update_preserves_asset_attributes(asset):
    """Preserve asset attributes unrelated to the lifecycle update."""

    updated_asset = asset.with_lifecycle_status(
        AssetLifecycleStatus.ACTIVE,
    )

    assert updated_asset.asset_id == asset.asset_id
    assert updated_asset.asset_type is asset.asset_type
    assert updated_asset.name == asset.name
    assert updated_asset.created_at == asset.created_at


def test_lifecycle_update_uses_supplied_timestamp(asset):
    """Allow deterministic timestamps for lifecycle updates."""

    updated = asset.updated_at + timedelta(days=1)

    updated_asset = asset.with_lifecycle_status(
        AssetLifecycleStatus.ACTIVE,
        updated_at=updated,
    )

    assert updated_asset.updated_at == updated


def test_lifecycle_update_does_not_modify_original(asset):
    """Preserve the original asset during a lifecycle transition."""

    original_lifecycle = asset.lifecycle
    updated = asset.updated_at + timedelta(days=1)

    updated_asset = asset.with_lifecycle_status(
        AssetLifecycleStatus.ACTIVE,
        updated_at=updated,
    )

    assert updated_asset is not asset
    assert asset.lifecycle == original_lifecycle
    assert asset.lifecycle_status is AssetLifecycleStatus.UNKNOWN
    assert asset.updated_at == original_lifecycle.updated_at
    assert updated_asset.lifecycle_status is AssetLifecycleStatus.ACTIVE


@pytest.mark.parametrize("status", list(AssetLifecycleStatus))
def test_same_lifecycle_status_returns_original_asset(asset, status):
    """Return the original asset when its status is unchanged."""

    current_asset = asset.with_lifecycle_status(status)

    result = current_asset.with_lifecycle_status(status)

    assert result is current_asset


@pytest.mark.parametrize("invalid_status", ["active", None, 123, True])
def test_lifecycle_update_rejects_invalid_status(asset, invalid_status):
    """Require an AssetLifecycleStatus member."""

    with pytest.raises(TypeError, match="AssetLifecycleStatus"):
        asset.with_lifecycle_status(invalid_status)


def test_lifecycle_update_rejects_timestamp_before_creation(asset):
    """Prevent lifecycle updates from preceding asset creation."""

    earlier_update = asset.created_at - timedelta(days=1)

    with pytest.raises(ValueError, match="earlier"):
        asset.with_lifecycle_status(
            AssetLifecycleStatus.ACTIVE,
            updated_at=earlier_update,
        )


def test_lifecycle_update_rejects_timestamp_before_previous_update(asset):
    """Prevent lifecycle timestamps from moving backwards."""

    previous_update = asset.created_at + timedelta(days=30)
    earlier_update = asset.created_at + timedelta(days=15)

    current_asset = asset.with_lifecycle_status(
        AssetLifecycleStatus.ACTIVE,
        updated_at=previous_update,
    )

    with pytest.raises(ValueError, match="previous update timestamp"):
        current_asset.with_lifecycle_status(
            AssetLifecycleStatus.INACTIVE,
            updated_at=earlier_update,
        )
