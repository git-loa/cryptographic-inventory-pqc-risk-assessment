"""Tests for X.509 certificate specifications."""

from datetime import datetime, timedelta, timezone

import pytest

from pqc_inventory.domain.assets.specifications import (
    CertificateSpecification,
    CertificateValidity,
    PublicKeyInfo,
)

# =========================================================
# Certificate validity
# =========================================================


def test_create_certificate_validity():
    """Create a valid certificate validity period."""

    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2027, 1, 1, tzinfo=timezone.utc)

    validity = CertificateValidity(
        not_before=start,
        not_after=end,
    )

    assert validity.not_before == start
    assert validity.not_after == end


def test_certificate_validity_allows_unknown_dates():
    """Allow unavailable certificate validity dates."""

    validity = CertificateValidity()

    assert validity.not_before is None
    assert validity.not_after is None


def test_certificate_validity_allows_one_known_date():
    """Allow partially available validity information."""

    start = datetime(2026, 1, 1, tzinfo=timezone.utc)

    validity = CertificateValidity(not_before=start)

    assert validity.not_before == start
    assert validity.not_after is None


@pytest.mark.parametrize(
    "field_name",
    ["not_before", "not_after"],
)
def test_certificate_validity_rejects_naive_datetime(field_name):
    """Require timezone-aware validity timestamps."""

    with pytest.raises(ValueError, match="timezone-aware"):
        CertificateValidity(**{field_name: datetime(2026, 1, 1)})


@pytest.mark.parametrize(
    "field_name",
    ["not_before", "not_after"],
)
def test_certificate_validity_rejects_invalid_datetime_type(field_name):
    """Require datetime objects for validity timestamps."""

    with pytest.raises(TypeError, match="datetime"):
        CertificateValidity(**{field_name: "2026-01-01"})


def test_certificate_validity_rejects_reversed_dates():
    """Reject validity periods whose end precedes their start."""

    start = datetime(2027, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 1, 1, tzinfo=timezone.utc)

    with pytest.raises(ValueError, match="not_before"):
        CertificateValidity(
            not_before=start,
            not_after=end,
        )


def test_certificate_validity_is_immutable():
    """Prevent modification of certificate validity dates."""

    validity = CertificateValidity(
        not_before=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )

    with pytest.raises(AttributeError):
        validity.not_before = datetime(
            2027,
            1,
            1,
            tzinfo=timezone.utc,
        )


# =========================================================
# Public key information
# =========================================================


def test_create_public_key_info():
    """Create RSA public-key metadata."""

    public_key = PublicKeyInfo(
        algorithm="RSA",
        key_size_bits=2048,
    )

    assert public_key.algorithm == "RSA"
    assert public_key.key_size_bits == 2048
    assert public_key.curve is None


def test_create_elliptic_curve_public_key_info():
    """Describe an elliptic-curve public key."""

    public_key = PublicKeyInfo(
        algorithm="ECDSA",
        curve="secp256r1",
    )

    assert public_key.algorithm == "ECDSA"
    assert public_key.key_size_bits is None
    assert public_key.curve == "secp256r1"


def test_public_key_info_allows_missing_optional_metadata():
    """Allow unknown public-key size and curve information."""

    public_key = PublicKeyInfo(algorithm="ML-DSA-65")

    assert public_key.key_size_bits is None
    assert public_key.curve is None


@pytest.mark.parametrize(
    "algorithm",
    ["", "   "],
)
def test_public_key_info_rejects_empty_algorithm(algorithm):
    """Require a non-empty algorithm name."""

    with pytest.raises(ValueError, match="algorithm"):
        PublicKeyInfo(algorithm=algorithm)


@pytest.mark.parametrize(
    "algorithm",
    [None, 123, True],
)
def test_public_key_info_rejects_invalid_algorithm_type(algorithm):
    """Require the algorithm to be a string."""

    with pytest.raises(TypeError, match="algorithm"):
        PublicKeyInfo(algorithm=algorithm)


@pytest.mark.parametrize(
    "key_size",
    [0, -1],
)
def test_public_key_info_rejects_non_positive_key_size(key_size):
    """Require positive integer key sizes."""

    with pytest.raises(ValueError, match="positive integer"):
        PublicKeyInfo(
            algorithm="RSA",
            key_size_bits=key_size,
        )


@pytest.mark.parametrize(
    "key_size",
    [True, False, "2048", 2048.0],
)
def test_public_key_info_rejects_invalid_key_size_type(key_size):
    """Require the key size to be an integer."""

    with pytest.raises(TypeError, match="key_size_bits"):
        PublicKeyInfo(
            algorithm="RSA",
            key_size_bits=key_size,
        )


def test_public_key_info_is_immutable():
    """Prevent modification of public-key information."""

    public_key = PublicKeyInfo(
        algorithm="RSA",
        key_size_bits=2048,
    )

    with pytest.raises(AttributeError):
        public_key.key_size_bits = 4096


# =========================================================
# Certificate specification
# =========================================================


def test_create_certificate_specification():
    """Create a certificate specification with nested metadata."""

    now = datetime.now(timezone.utc)

    validity = CertificateValidity(
        not_before=now,
        not_after=now + timedelta(days=365),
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
    assert specification.public_key == public_key


def test_certificate_specification_allows_missing_metadata():
    """Allow unavailable optional certificate metadata."""

    specification = CertificateSpecification(
        serial_number="123456789",
    )

    assert specification.subject is None
    assert specification.issuer is None
    assert specification.validity is None
    assert specification.signature_algorithm is None
    assert specification.public_key is None


@pytest.mark.parametrize(
    "serial_number",
    ["", "   "],
)
def test_certificate_specification_rejects_empty_serial(serial_number):
    """Require a non-empty certificate serial number."""

    with pytest.raises(ValueError, match="serial_number"):
        CertificateSpecification(serial_number=serial_number)


@pytest.mark.parametrize(
    "field_name",
    ["subject", "issuer", "signature_algorithm"],
)
def test_certificate_specification_rejects_empty_optional_text(
    field_name,
):
    """Reject empty optional certificate attributes."""

    with pytest.raises(ValueError):
        CertificateSpecification(
            serial_number="123456789",
            **{field_name: "   "},
        )


def test_certificate_specification_rejects_invalid_validity():
    """Require a CertificateValidity instance."""

    with pytest.raises(TypeError, match="CertificateValidity"):
        CertificateSpecification(
            serial_number="123456789",
            validity="invalid",
        )


def test_certificate_specification_rejects_invalid_public_key():
    """Require a PublicKeyInfo instance."""

    with pytest.raises(TypeError, match="PublicKeyInfo"):
        CertificateSpecification(
            serial_number="123456789",
            public_key="invalid",
        )


def test_certificate_specification_is_immutable():
    """Prevent modification of certificate metadata."""

    specification = CertificateSpecification(
        serial_number="123456789",
    )

    with pytest.raises(AttributeError):
        specification.serial_number = "987654321"
