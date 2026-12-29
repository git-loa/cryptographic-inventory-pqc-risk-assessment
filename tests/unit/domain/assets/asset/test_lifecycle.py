"""Tests for Asset lifecycle construction and validation."""

from dataclasses import FrozenInstanceError
from datetime import datetime, timezone

import pytest

from pqc_inventory.domain.assets.asset import (
    Asset,
    AssetLifecycle,
)
from pqc_inventory.domain.assets.enums import (
    AssetLifecycleStatus,
    AssetType,
)

# =========================================================
# Lifecycle construction
# =========================================================


def test_asset_creates_default_lifecycle():
    """Generate default lifecycle information."""

    asset = Asset(
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
    )

    assert asset.lifecycle_status is AssetLifecycleStatus.UNKNOWN
    assert isinstance(asset.created_at, datetime)
    assert isinstance(asset.updated_at, datetime)
    assert asset.created_at.tzinfo is not None
    assert asset.updated_at.tzinfo is not None
    assert asset.updated_at >= asset.created_at


def test_asset_accepts_supplied_lifecycle():
    """Accept an explicitly supplied lifecycle object."""

    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)

    lifecycle = AssetLifecycle(
        status=AssetLifecycleStatus.ACTIVE,
        created_at=timestamp,
        updated_at=timestamp,
    )

    asset = Asset(
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
        lifecycle=lifecycle,
    )

    assert asset.lifecycle is lifecycle
    assert asset.lifecycle_status is AssetLifecycleStatus.ACTIVE


def test_asset_rejects_invalid_lifecycle():
    """Require an AssetLifecycle instance."""

    with pytest.raises(TypeError, match="AssetLifecycle"):
        Asset(
            asset_type=AssetType.APPLICATION,
            name="Payment Application",
            lifecycle="active",
        )


# =========================================================
# Lifecycle validation
# =========================================================


def test_lifecycle_rejects_invalid_status():
    """Require a valid lifecycle status."""

    with pytest.raises(TypeError, match="AssetLifecycleStatus"):
        AssetLifecycle(status="active")


@pytest.mark.parametrize(
    "field_name",
    ["created_at", "updated_at"],
)
def test_lifecycle_rejects_naive_timestamps(field_name):
    """Require timezone-aware lifecycle timestamps."""

    with pytest.raises(ValueError, match="timezone-aware"):
        AssetLifecycle(**{field_name: datetime(2026, 1, 1)})


@pytest.mark.parametrize(
    "field_name",
    ["created_at", "updated_at"],
)
@pytest.mark.parametrize(
    "value",
    [None, "2026-01-01", 123, True],
)
def test_lifecycle_rejects_invalid_timestamp_types(field_name, value):
    """Require datetime objects for lifecycle timestamps."""

    with pytest.raises(TypeError, match=f"{field_name} must be a datetime"):
        AssetLifecycle(**{field_name: value})


def test_lifecycle_rejects_reversed_timestamps():
    """Reject an update timestamp preceding the creation timestamp."""

    created = datetime(2026, 2, 1, tzinfo=timezone.utc)
    updated = datetime(2026, 1, 1, tzinfo=timezone.utc)

    with pytest.raises(ValueError, match="created_at"):
        AssetLifecycle(
            created_at=created,
            updated_at=updated,
        )


# =========================================================
# Lifecycle properties and immutability
# =========================================================


def test_asset_exposes_lifecycle_status():
    """Expose lifecycle status through the Asset entity."""

    asset = Asset(
        asset_type=AssetType.APPLICATION,
        name="Payment Application",
    )

    assert asset.lifecycle_status is AssetLifecycleStatus.UNKNOWN


def test_lifecycle_is_immutable():
    """Prevent modification of lifecycle attributes."""

    lifecycle = AssetLifecycle()

    with pytest.raises(FrozenInstanceError):
        lifecycle.status = AssetLifecycleStatus.ACTIVE
