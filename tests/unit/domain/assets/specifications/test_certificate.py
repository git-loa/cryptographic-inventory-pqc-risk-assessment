"""Tests for X.509 certificate specifications."""

from dataclasses import FrozenInstanceError
from datetime import datetime, timezone

import pytest

from pqc_inventory.domain.assets.specifications import (
    CertificateSpecification,
    CertificateValidity,
    PublicKeyInfo,
)


def test_create_certificate_specification():
    """Create a certificate specification with nested metadata."""

    validity = CertificateValidity(
        not_before=datetime(2026, 1, 1, tzinfo=timezone.utc),
        not_after=datetime(2027, 1, 1, tzinfo=timezone.utc),
    )

    public_key = PublicKeyInfo(
        algorithm="RSA",
        key_size_bits=2048,
    )

    specification = CertificateSpecification(
        serial_number="123456789",
        subject="CN=example.com",
        issuer="CN=Example CA",
        validity=validity,
        signature_algorithm="sha256WithRSAEncryption",
        public_key=public_key,
    )

    assert specification.serial_number == "123456789"
    assert specification.subject == "CN=example.com"
    assert specification.issuer == "CN=Example CA"
    assert specification.validity == validity
    assert specification.signature_algorithm == "sha256WithRSAEncryption"
    assert specification.public_key == public_key


def test_certificate_specification_allows_missing_metadata():
    """Allow unavailable optional certificate metadata."""

    specification = CertificateSpecification(serial_number="123456789")

    assert specification.subject is None
    assert specification.issuer is None
    assert specification.validity is None
    assert specification.signature_algorithm is None
    assert specification.public_key is None


@pytest.mark.parametrize("serial_number", ["", " ", "\t", "\n"])
def test_certificate_specification_rejects_empty_serial(serial_number):
    """Require a non-empty certificate serial number."""

    with pytest.raises(ValueError, match="serial_number"):
        CertificateSpecification(serial_number=serial_number)


@pytest.mark.parametrize("serial_number", [None, 123, True, b"12345"])
def test_certificate_specification_rejects_invalid_serial_type(serial_number):
    """Require the serial number to be a string."""

    with pytest.raises(TypeError, match="serial_number"):
        CertificateSpecification(serial_number=serial_number)


@pytest.mark.parametrize(
    "field_name",
    ["subject", "issuer", "signature_algorithm"],
)
def test_certificate_specification_rejects_empty_optional_text(field_name):
    """Reject empty optional certificate attributes."""

    with pytest.raises(ValueError, match=field_name):
        CertificateSpecification(
            serial_number="123456789",
            **{field_name: "   "},
        )


@pytest.mark.parametrize(
    "field_name",
    ["subject", "issuer", "signature_algorithm"],
)
def test_certificate_specification_rejects_invalid_optional_text(field_name):
    """Require optional certificate attributes to be strings."""

    with pytest.raises(TypeError, match=field_name):
        CertificateSpecification(
            serial_number="123456789",
            **{field_name: 123},
        )


@pytest.mark.parametrize(
    ("field_name", "expected_type"),
    [
        ("validity", "CertificateValidity"),
        ("public_key", "PublicKeyInfo"),
    ],
)
def test_certificate_specification_rejects_invalid_nested_metadata(
    field_name,
    expected_type,
):
    """Require the appropriate nested metadata types."""

    with pytest.raises(TypeError, match=expected_type):
        CertificateSpecification(
            serial_number="123456789",
            **{field_name: "invalid"},
        )


def test_certificate_specification_is_immutable():
    """Prevent modification of certificate metadata."""

    specification = CertificateSpecification(serial_number="123456789")

    with pytest.raises(FrozenInstanceError):
        specification.serial_number = "987654321"
