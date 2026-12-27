"""Tests for cryptographic key reference specifications."""

import pytest

from pqc_inventory.domain.assets.specifications import (
    CryptographicKeyReferenceSpecification,
)

# =========================================================
# Construction
# =========================================================


def test_create_cryptographic_key_reference():
    """Create cryptographic key metadata."""

    specification = CryptographicKeyReferenceSpecification(
        algorithm="RSA",
        key_size_bits=2048,
        key_usage=("digital_signature", "key_encipherment"),
    )

    assert specification.algorithm == "RSA"
    assert specification.key_size_bits == 2048
    assert specification.curve is None
    assert specification.key_usage == (
        "digital_signature",
        "key_encipherment",
    )


def test_cryptographic_key_allows_missing_optional_metadata():
    """Allow unavailable key size, curve and usage information."""

    specification = CryptographicKeyReferenceSpecification(
        algorithm="ML-KEM-768",
    )

    assert specification.key_size_bits is None
    assert specification.curve is None
    assert not specification.key_usage


# =========================================================
# Key usage validation
# =========================================================


def test_cryptographic_key_usage_requires_tuple():
    """Require immutable key usage collections."""

    with pytest.raises(TypeError, match="key_usage"):
        CryptographicKeyReferenceSpecification(
            algorithm="RSA",
            key_usage=["digital_signature"],
        )


@pytest.mark.parametrize(
    "usage",
    ["", "   "],
)
def test_cryptographic_key_rejects_empty_usage(usage):
    """Reject empty key usage entries."""

    with pytest.raises(ValueError, match="key_usage entry"):
        CryptographicKeyReferenceSpecification(
            algorithm="RSA",
            key_usage=(usage,),
        )


@pytest.mark.parametrize(
    "usage",
    [123, True, None],
)
def test_cryptographic_key_rejects_invalid_usage_type(usage):
    """Require key usage entries to be strings."""

    with pytest.raises(TypeError, match="key_usage entry"):
        CryptographicKeyReferenceSpecification(
            algorithm="RSA",
            key_usage=(usage,),
        )


# =========================================================
# Key characteristics
# =========================================================


@pytest.mark.parametrize(
    "key_size",
    [0, -1],
)
def test_cryptographic_key_rejects_non_positive_key_size(key_size):
    """Require positive integer key sizes."""

    with pytest.raises(ValueError, match="positive integer"):
        CryptographicKeyReferenceSpecification(
            algorithm="RSA",
            key_size_bits=key_size,
        )


@pytest.mark.parametrize(
    "key_size",
    [True, False, "2048", 2048.0],
)
def test_cryptographic_key_rejects_invalid_key_size_type(key_size):
    """Require the key size to be an integer."""

    with pytest.raises(TypeError, match="key_size_bits"):
        CryptographicKeyReferenceSpecification(
            algorithm="RSA",
            key_size_bits=key_size,
        )


# =========================================================
# Immutability
# =========================================================


def test_cryptographic_key_specification_is_immutable():
    """Prevent modification of cryptographic key metadata."""

    specification = CryptographicKeyReferenceSpecification(
        algorithm="RSA",
        key_size_bits=2048,
    )

    with pytest.raises(AttributeError):
        specification.algorithm = "ECDSA"
