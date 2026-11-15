"""Generic and X.509 fingerprint normalization."""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from pqc_inventory.application.assets.identifier_normalization._common import (
    _require_identifier_text,
)

# =========================================================
# X.509 fingerprint namespaces
# =========================================================

X509_FINGERPRINT_SHA1_NAMESPACE = "x509-fingerprint-sha1"
X509_FINGERPRINT_SHA256_NAMESPACE = "x509-fingerprint-sha256"
X509_FINGERPRINT_SHA384_NAMESPACE = "x509-fingerprint-sha384"
X509_FINGERPRINT_SHA512_NAMESPACE = "x509-fingerprint-sha512"

X509_FINGERPRINT_SHA3_256_NAMESPACE = "x509-fingerprint-sha3-256"
X509_FINGERPRINT_BLAKE2S_256_NAMESPACE = "x509-fingerprint-blake2s-256"
X509_FINGERPRINT_BLAKE2B_512_NAMESPACE = "x509-fingerprint-blake2b-512"
X509_FINGERPRINT_BLAKE3_256_NAMESPACE = "x509-fingerprint-blake3-256"


# =========================================================
# Generic fingerprint normalization
# =========================================================

_HEX_PATTERN = re.compile(r"[0-9a-fA-F]+")
_HEX_BYTE_PATTERN = re.compile(r"[0-9a-fA-F]{2}")


def normalize_fingerprint(
    value: str,
    *,
    expected_bytes: int,
) -> str:
    """Normalize a hexadecimal fingerprint.

    Accepts contiguous hexadecimal characters or colon-separated bytes.

    Returns lowercase hexadecimal without separators.

    Args:
        value: Fingerprint representation.
        expected_bytes: Expected digest length in bytes.

    Raises:
        TypeError: If the fingerprint or expected length has an
            invalid type.
        ValueError: If the fingerprint format or digest length is invalid.
    """

    fingerprint = _require_identifier_text(value, "fingerprint")

    if isinstance(expected_bytes, bool) or not isinstance(
        expected_bytes,
        int,
    ):
        raise TypeError("expected_bytes must be an integer.")

    if expected_bytes <= 0:
        raise ValueError("expected_bytes must be a positive integer.")

    if ":" in fingerprint:
        octets = fingerprint.split(":")

        if any(_HEX_BYTE_PATTERN.fullmatch(octet) is None for octet in octets):
            raise ValueError(
                "Colon-separated fingerprints must contain "
                "two hexadecimal characters per byte."
            )

        normalized = "".join(octets).lower()

    else:
        if _HEX_PATTERN.fullmatch(fingerprint) is None:
            raise ValueError("Fingerprint must contain hexadecimal characters.")

        normalized = fingerprint.lower()

    expected_characters = expected_bytes * 2

    if len(normalized) != expected_characters:
        raise ValueError(
            f"Fingerprint must contain exactly {expected_characters} "
            f"hexadecimal characters ({expected_bytes} bytes)."
        )

    return normalized


# =========================================================
# X.509 fingerprint profiles
# =========================================================


@dataclass(frozen=True, slots=True)
class _FingerprintProfile:
    """Describe the length and legacy classification of a fingerprint."""

    digest_bytes: int
    legacy: bool = False


_X509_FINGERPRINT_PROFILES: Mapping[
    str,
    _FingerprintProfile,
] = MappingProxyType(
    {
        X509_FINGERPRINT_SHA1_NAMESPACE: _FingerprintProfile(
            digest_bytes=20,
            legacy=True,
        ),
        X509_FINGERPRINT_SHA256_NAMESPACE: _FingerprintProfile(
            digest_bytes=32,
        ),
        X509_FINGERPRINT_SHA384_NAMESPACE: _FingerprintProfile(
            digest_bytes=48,
        ),
        X509_FINGERPRINT_SHA512_NAMESPACE: _FingerprintProfile(
            digest_bytes=64,
        ),
        X509_FINGERPRINT_SHA3_256_NAMESPACE: _FingerprintProfile(
            digest_bytes=32,
        ),
        X509_FINGERPRINT_BLAKE2S_256_NAMESPACE: _FingerprintProfile(
            digest_bytes=32,
        ),
        X509_FINGERPRINT_BLAKE2B_512_NAMESPACE: _FingerprintProfile(
            digest_bytes=64,
        ),
        X509_FINGERPRINT_BLAKE3_256_NAMESPACE: _FingerprintProfile(
            digest_bytes=32,
        ),
    }
)


# Derive namespace collections from the profile registry.

X509_FINGERPRINT_NAMESPACES = frozenset(_X509_FINGERPRINT_PROFILES)

X509_FINGERPRINT_LEGACY_NAMESPACES = frozenset(
    namespace
    for namespace, profile in _X509_FINGERPRINT_PROFILES.items()
    if profile.legacy
)


# =========================================================
# X.509 fingerprint normalization
# =========================================================


def normalize_x509_fingerprint(
    value: str,
    namespace: str,
) -> str:
    """Normalize an X.509 fingerprint using its registered profile.

    The namespace determines the expected digest length.

    Raises:
        TypeError: If the namespace or fingerprint has an invalid type.
        ValueError: If the namespace is unsupported or the fingerprint
            has an invalid representation or digest length.
    """

    fingerprint_namespace = _require_identifier_text(
        namespace,
        "fingerprint namespace",
    )

    profile = _X509_FINGERPRINT_PROFILES.get(fingerprint_namespace)

    if profile is None:
        raise ValueError(
            f"Unsupported X.509 fingerprint namespace: " f"{fingerprint_namespace!r}."
        )

    return normalize_fingerprint(
        value,
        expected_bytes=profile.digest_bytes,
    )
