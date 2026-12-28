"""Tests for Asset specification compatibility."""

import pytest

from pqc_inventory.domain.assets.asset import Asset
from pqc_inventory.domain.assets.enums import AssetType
from pqc_inventory.domain.assets.specifications import (
    CertificateSpecification,
    CryptographicKeyReferenceSpecification,
    NetworkEndpointSpecification,
    SoftwareComponentSpecification,
)

# =========================================================
# Compatible specifications
# =========================================================


@pytest.mark.parametrize(
    ("asset_type", "specification"),
    [
        (
            AssetType.NETWORK_SERVICE,
            NetworkEndpointSpecification(
                service_protocol="https",
                port=443,
            ),
        ),
        (
            AssetType.CERTIFICATE,
            CertificateSpecification(
                serial_number="123456789",
            ),
        ),
        (
            AssetType.SOFTWARE_COMPONENT,
            SoftwareComponentSpecification(
                name="OpenSSL",
                version="3.5.5",
            ),
        ),
        (
            AssetType.CRYPTOGRAPHIC_KEY_REFERENCE,
            CryptographicKeyReferenceSpecification(
                algorithm="RSA",
                key_size_bits=2048,
            ),
        ),
    ],
)
def test_asset_accepts_compatible_specification(
    asset_type,
    specification,
):
    """Accept specifications supporting the asset category."""

    asset = Asset(
        asset_type=asset_type,
        name="Test Asset",
        specification=specification,
    )

    assert asset.specification is specification


def test_asset_allows_missing_specification():
    """Allow assets without available technical specifications."""

    asset = Asset(
        asset_type=AssetType.NETWORK_SERVICE,
        name="Discovered HTTPS Service",
    )

    assert asset.specification is None


# =========================================================
# Incompatible specifications
# =========================================================


@pytest.mark.parametrize(
    ("asset_type", "specification"),
    [
        (
            AssetType.NETWORK_SERVICE,
            CertificateSpecification(
                serial_number="123456789",
            ),
        ),
        (
            AssetType.CERTIFICATE,
            NetworkEndpointSpecification(
                service_protocol="https",
                port=443,
            ),
        ),
    ],
)
def test_asset_rejects_incompatible_specification(
    asset_type,
    specification,
):
    """Reject specifications that do not support the asset category."""

    with pytest.raises(TypeError, match="does not support"):
        Asset(
            asset_type=asset_type,
            name="Test Asset",
            specification=specification,
        )


# =========================================================
# Specification type validation
# =========================================================


def test_asset_rejects_object_that_is_not_a_specification():
    """Require an AssetSpecification instance."""

    with pytest.raises(TypeError, match="AssetSpecification"):
        Asset(
            asset_type=AssetType.CERTIFICATE,
            name="Example Certificate",
            specification="invalid",
        )
