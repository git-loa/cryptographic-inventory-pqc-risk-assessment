"""Tests for certificate public-key information."""

from dataclasses import FrozenInstanceError

import pytest

from pqc_inventory.domain.assets.specifications import PublicKeyInfo


@pytest.mark.parametrize(
    ("algorithm", "key_size_bits", "curve"),
    [
        ("RSA", 2048, None),
        ("ECDSA", None, "secp256r1"),
        ("ECDSA", 256, "secp256r1"),
        ("ML-DSA-65", None, None),
    ],
)
def test_create_public_key_info(algorithm, key_size_bits, curve):
    """Create public-key metadata for different algorithms."""

    public_key = PublicKeyInfo(
        algorithm=algorithm,
        key_size_bits=key_size_bits,
        curve=curve,
    )

    assert public_key.algorithm == algorithm
    assert public_key.key_size_bits == key_size_bits
    assert public_key.curve == curve


def test_public_key_info_allows_missing_optional_metadata():
    """Allow unknown public-key size and curve information."""

    public_key = PublicKeyInfo(algorithm="ML-DSA-65")

    assert public_key.algorithm == "ML-DSA-65"
    assert public_key.key_size_bits is None
    assert public_key.curve is None


@pytest.mark.parametrize("algorithm", ["", "   ", "\t", "\n"])
def test_public_key_info_rejects_empty_algorithm(algorithm):
    """Require a non-empty algorithm name."""

    with pytest.raises(ValueError, match="algorithm"):
        PublicKeyInfo(algorithm=algorithm)


@pytest.mark.parametrize("algorithm", [None, 123, True, b"RSA"])
def test_public_key_info_rejects_invalid_algorithm_type(algorithm):
    """Require the algorithm to be a string."""

    with pytest.raises(TypeError, match="algorithm"):
        PublicKeyInfo(algorithm=algorithm)


@pytest.mark.parametrize("key_size_bits", [0, -1])
def test_public_key_info_rejects_non_positive_key_size(key_size_bits):
    """Require positive integer key sizes."""

    with pytest.raises(ValueError, match="positive integer"):
        PublicKeyInfo(
            algorithm="RSA",
            key_size_bits=key_size_bits,
        )


@pytest.mark.parametrize("key_size_bits", [True, False, "2048", 2048.0])
def test_public_key_info_rejects_invalid_key_size_type(key_size_bits):
    """Require the key size to be an integer."""

    with pytest.raises(TypeError, match="key_size_bits"):
        PublicKeyInfo(
            algorithm="RSA",
            key_size_bits=key_size_bits,
        )


@pytest.mark.parametrize("curve", ["", "   ", "\t", "\n"])
def test_public_key_info_rejects_empty_curve(curve):
    """Require non-empty curve names when provided."""

    with pytest.raises(ValueError, match="curve"):
        PublicKeyInfo(
            algorithm="ECDSA",
            curve=curve,
        )


@pytest.mark.parametrize("curve", [123, True, b"secp256r1"])
def test_public_key_info_rejects_invalid_curve_type(curve):
    """Require curve names to be strings when provided."""

    with pytest.raises(TypeError, match="curve"):
        PublicKeyInfo(
            algorithm="ECDSA",
            curve=curve,
        )


@pytest.mark.parametrize(
    ("field_name", "new_value"),
    [
        ("algorithm", "RSA"),
        ("key_size_bits", 384),
        ("curve", "secp384r1"),
    ],
)
def test_public_key_info_is_immutable(field_name, new_value):
    """Prevent modification of public-key information."""

    public_key = PublicKeyInfo(
        algorithm="ECDSA",
        key_size_bits=256,
        curve="secp256r1",
    )

    with pytest.raises(FrozenInstanceError):
        setattr(public_key, field_name, new_value)
