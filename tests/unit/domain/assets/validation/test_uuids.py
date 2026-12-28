"""Tests for UUID validation."""

from uuid import uuid4

import pytest

from pqc_inventory.domain.assets._validation import validate_uuid

# =========================================================
# Valid UUID values
# =========================================================


def test_uuid_validator_accepts_uuid():
    """Accept a valid UUID instance."""

    validate_uuid(uuid4(), "asset_id")


# =========================================================
# Invalid UUID values
# =========================================================


@pytest.mark.parametrize(
    "value",
    [None, "invalid", 123, True, b"invalid"],
)
def test_uuid_validator_rejects_invalid_values(value):
    """Require an actual UUID instance."""

    with pytest.raises(TypeError, match="UUID"):
        validate_uuid(value, "asset_id")
