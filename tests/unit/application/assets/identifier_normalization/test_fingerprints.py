"""Tests for generic and X.509 fingerprint normalization."""

import pytest

from pqc_inventory.application.assets.identifier_normalization import (
    X509_FINGERPRINT_BLAKE2B_512_NAMESPACE,
    X509_FINGERPRINT_BLAKE2S_256_NAMESPACE,
    X509_FINGERPRINT_BLAKE3_256_NAMESPACE,
    X509_FINGERPRINT_LEGACY_NAMESPACES,
    X509_FINGERPRINT_NAMESPACES,
    X509_FINGERPRINT_SHA1_NAMESPACE,
    X509_FINGERPRINT_SHA256_NAMESPACE,
    X509_FINGERPRINT_SHA384_NAMESPACE,
    X509_FINGERPRINT_SHA512_NAMESPACE,
    X509_FINGERPRINT_SHA3_256_NAMESPACE,
    normalize_fingerprint,
    normalize_x509_fingerprint,
)

# =========================================================
# Generic fingerprint normalization
# =========================================================


@pytest.mark.parametrize(
    "expected_bytes",
    [20, 32, 48, 64],
)
def test_normalize_fingerprint_accepts_valid_digest_lengths(expected_bytes):
    """Accept fingerprints with the expected digest length."""

    fingerprint = "AB" * expected_bytes

    assert (
        normalize_fingerprint(
            fingerprint,
            expected_bytes=expected_bytes,
        )
        == "ab" * expected_bytes
    )


def test_normalize_fingerprint_accepts_colon_separated_bytes():
    """Normalize colon-separated hexadecimal bytes."""

    fingerprint = ":".join(["AA"] * 32)

    assert (
        normalize_fingerprint(
            fingerprint,
            expected_bytes=32,
        )
        == "aa" * 32
    )


def test_normalize_fingerprint_accepts_mixed_hexadecimal_case():
    """Normalize uppercase and lowercase hexadecimal characters."""

    fingerprint = "aB" * 32

    assert (
        normalize_fingerprint(
            fingerprint,
            expected_bytes=32,
        )
        == "ab" * 32
    )


@pytest.mark.parametrize(
    "value",
    [
        "",
        " ",
        "AA:BB:C",
        "AA::BB",
        "GG" * 32,
        "A" * 63,
        "A" * 65,
        "AA BB",
        "AA" * 32 + ":",
        "AA" * 32 + "-",
        " AA" + "AA" * 31,
        "AA" * 31 + "AA ",
    ],
)
def test_normalize_fingerprint_rejects_invalid_values(value):
    """Reject malformed hexadecimal fingerprints."""

    with pytest.raises(ValueError):
        normalize_fingerprint(
            value,
            expected_bytes=32,
        )


@pytest.mark.parametrize(
    "value",
    [
        123,
        None,
        b"AA" * 32,
    ],
)
def test_normalize_fingerprint_rejects_non_string(value):
    """Require fingerprints to be strings."""

    with pytest.raises(TypeError):
        normalize_fingerprint(
            value,
            expected_bytes=32,
        )


# =========================================================
# Expected digest length validation
# =========================================================


@pytest.mark.parametrize(
    "expected_bytes",
    [0, -1],
)
def test_normalize_fingerprint_rejects_non_positive_lengths(expected_bytes):
    """Require a positive digest length."""

    with pytest.raises(ValueError, match="positive integer"):
        normalize_fingerprint(
            "AA" * 32,
            expected_bytes=expected_bytes,
        )


@pytest.mark.parametrize(
    "expected_bytes",
    [True, False, 32.0, "32", None],
)
def test_normalize_fingerprint_rejects_invalid_length_types(expected_bytes):
    """Reject invalid digest length types."""

    with pytest.raises(TypeError, match="integer"):
        normalize_fingerprint(
            "AA" * 32,
            expected_bytes=expected_bytes,
        )


# =========================================================
# X.509 fingerprint profiles
# =========================================================


@pytest.mark.parametrize(
    ("namespace", "digest_bytes"),
    [
        (X509_FINGERPRINT_SHA1_NAMESPACE, 20),
        (X509_FINGERPRINT_SHA256_NAMESPACE, 32),
        (X509_FINGERPRINT_SHA384_NAMESPACE, 48),
        (X509_FINGERPRINT_SHA512_NAMESPACE, 64),
        (X509_FINGERPRINT_SHA3_256_NAMESPACE, 32),
        (X509_FINGERPRINT_BLAKE2S_256_NAMESPACE, 32),
        (X509_FINGERPRINT_BLAKE2B_512_NAMESPACE, 64),
        (X509_FINGERPRINT_BLAKE3_256_NAMESPACE, 32),
    ],
)
def test_normalize_x509_fingerprint_uses_registered_profiles(
    namespace,
    digest_bytes,
):
    """Normalize fingerprints using their registered profiles."""

    fingerprint = "AA" * digest_bytes

    assert (
        normalize_x509_fingerprint(
            fingerprint,
            namespace,
        )
        == "aa" * digest_bytes
    )


@pytest.mark.parametrize(
    ("namespace", "digest_bytes"),
    [
        (X509_FINGERPRINT_SHA1_NAMESPACE, 20),
        (X509_FINGERPRINT_SHA256_NAMESPACE, 32),
        (X509_FINGERPRINT_SHA384_NAMESPACE, 48),
        (X509_FINGERPRINT_SHA512_NAMESPACE, 64),
        (X509_FINGERPRINT_SHA3_256_NAMESPACE, 32),
        (X509_FINGERPRINT_BLAKE2S_256_NAMESPACE, 32),
        (X509_FINGERPRINT_BLAKE2B_512_NAMESPACE, 64),
        (X509_FINGERPRINT_BLAKE3_256_NAMESPACE, 32),
    ],
)
def test_normalize_x509_fingerprint_rejects_incorrect_length(
    namespace,
    digest_bytes,
):
    """Reject fingerprints with incorrect digest lengths."""

    fingerprint = "AA" * (digest_bytes - 1)

    with pytest.raises(ValueError, match="exactly"):
        normalize_x509_fingerprint(
            fingerprint,
            namespace,
        )


def test_fingerprint_namespaces_match_registered_profiles():
    """Expose all supported X.509 fingerprint namespaces."""

    expected = frozenset(
        {
            X509_FINGERPRINT_SHA1_NAMESPACE,
            X509_FINGERPRINT_SHA256_NAMESPACE,
            X509_FINGERPRINT_SHA384_NAMESPACE,
            X509_FINGERPRINT_SHA512_NAMESPACE,
            X509_FINGERPRINT_SHA3_256_NAMESPACE,
            X509_FINGERPRINT_BLAKE2S_256_NAMESPACE,
            X509_FINGERPRINT_BLAKE2B_512_NAMESPACE,
            X509_FINGERPRINT_BLAKE3_256_NAMESPACE,
        }
    )

    assert X509_FINGERPRINT_NAMESPACES == expected


def test_legacy_fingerprint_namespaces():
    """Classify SHA-1 as a legacy fingerprint."""

    assert X509_FINGERPRINT_LEGACY_NAMESPACES == frozenset(
        {X509_FINGERPRINT_SHA1_NAMESPACE}
    )


# =========================================================
# X.509 namespace validation
# =========================================================


def test_normalize_x509_fingerprint_rejects_unknown_namespace():
    """Reject namespaces without a registered profile."""

    with pytest.raises(
        ValueError,
        match="Unsupported X.509 fingerprint namespace",
    ):
        normalize_x509_fingerprint(
            "AA" * 32,
            "x509-fingerprint-unknown",
        )


@pytest.mark.parametrize(
    "namespace",
    [123, None, b"x509-fingerprint-sha256"],
)
def test_normalize_x509_fingerprint_rejects_invalid_namespace_type(namespace):
    """Require a string fingerprint namespace."""

    with pytest.raises(TypeError):
        normalize_x509_fingerprint(
            "AA" * 32,
            namespace,
        )


def test_normalize_x509_fingerprint_rejects_empty_namespace():
    """Reject an empty fingerprint namespace."""

    with pytest.raises(ValueError, match="cannot be empty"):
        normalize_x509_fingerprint(
            "AA" * 32,
            "",
        )
