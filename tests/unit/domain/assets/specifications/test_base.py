"""Tests for the asset specification base contract."""

import pytest

from pqc_inventory.domain.assets.enums import AssetType
from pqc_inventory.domain.assets.specifications import (
    AssetSpecification,
    CertificateSpecification,
    CryptographicKeyReferenceSpecification,
    NetworkEndpointSpecification,
    SoftwareComponentSpecification,
)


# pylint: disable=too-few-public-methods
class CertificateTestSpecification(AssetSpecification):
    """Provide a certificate specification for compatibility tests."""

    SUPPORTED_ASSET_TYPES = frozenset({AssetType.CERTIFICATE})


def _define_specification(supported_types=None):
    """Define a specification with the supplied compatibility declaration."""

    class CustomSpecification(AssetSpecification):
        """Represent a specification used to test subclass declarations."""

        if supported_types is not None:
            SUPPORTED_ASSET_TYPES = supported_types

    return CustomSpecification


# =========================================================
# Specification declarations
# =========================================================


def test_valid_specification_declaration():
    """Accept a specification with supported asset categories."""

    specification = _define_specification(
        frozenset(
            {
                AssetType.APPLICATION,
                AssetType.COMPUTING_SYSTEM,
            }
        )
    )

    assert specification.SUPPORTED_ASSET_TYPES == frozenset(
        {
            AssetType.APPLICATION,
            AssetType.COMPUTING_SYSTEM,
        }
    )


def test_specification_requires_non_empty_declaration():
    """Reject subclasses without supported asset categories."""

    with pytest.raises(TypeError, match="non-empty frozenset"):
        _define_specification()


def test_specification_rejects_mutable_declaration():
    """Require an immutable compatibility declaration."""

    with pytest.raises(TypeError, match="non-empty frozenset"):
        _define_specification({AssetType.CERTIFICATE})


def test_specification_rejects_empty_declaration():
    """Require at least one supported asset category."""

    with pytest.raises(TypeError, match="non-empty frozenset"):
        _define_specification(frozenset())


def test_specification_rejects_invalid_category_values():
    """Require AssetType members in the declaration."""

    with pytest.raises(TypeError, match="only AssetType values"):
        _define_specification(frozenset({"certificate"}))


# =========================================================
# Asset compatibility
# =========================================================


def test_supports_declared_asset_type():
    """Recognize a supported asset category."""

    assert CertificateTestSpecification.supports_asset_type(AssetType.CERTIFICATE)


def test_rejects_unsupported_asset_type():
    """Return false for a valid but unsupported asset category."""

    assert not CertificateTestSpecification.supports_asset_type(
        AssetType.NETWORK_SERVICE
    )


def test_rejects_invalid_asset_type_argument():
    """Require an AssetType argument."""

    with pytest.raises(TypeError, match="AssetType"):
        CertificateTestSpecification.supports_asset_type("certificate")


# =========================================================
# Specification instance storage
# =========================================================


@pytest.mark.parametrize(
    "specification",
    [
        CertificateSpecification(serial_number="1234"),
        CryptographicKeyReferenceSpecification(algorithm="ML-KEM-768"),
        NetworkEndpointSpecification(
            service_protocol="https",
            port=443,
        ),
        SoftwareComponentSpecification(name="OpenSSL"),
    ],
    ids=[
        "certificate",
        "cryptographic-key-reference",
        "network-endpoint",
        "software-component",
    ],
)
def test_builtin_specification_has_no_instance_dictionary(specification):
    """Ensure built-in specifications use slotted instance storage."""

    assert not hasattr(specification, "__dict__")
