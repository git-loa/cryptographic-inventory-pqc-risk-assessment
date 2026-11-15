"""Tests for identifier normalization dispatch."""

import pytest

from pqc_inventory.application.assets.identifier_normalization import (
    DNS_NAME_NAMESPACE,
    IP_ADDRESS_NAMESPACE,
    X509_FINGERPRINT_SHA256_NAMESPACE,
    normalize_identifier,
)
from pqc_inventory.domain.assets.identifiers import AssetIdentifier

# =========================================================
# Namespace dispatch
# =========================================================


@pytest.mark.parametrize(
    ("namespace", "value", "expected"),
    [
        (
            DNS_NAME_NAMESPACE,
            "EXAMPLE.COM.",
            "example.com",
        ),
        (
            IP_ADDRESS_NAMESPACE,
            "2001:0DB8::1",
            "2001:db8::1",
        ),
        (
            X509_FINGERPRINT_SHA256_NAMESPACE,
            "AA" * 32,
            "aa" * 32,
        ),
    ],
)
def test_normalize_identifier_dispatches_by_namespace(
    namespace,
    value,
    expected,
):
    """Dispatch to the appropriate identifier normalizer."""

    identifier = AssetIdentifier(
        namespace=namespace,
        value=value,
    )

    assert normalize_identifier(identifier) == expected


# =========================================================
# Original identifier preservation
# =========================================================


@pytest.mark.parametrize(
    ("namespace", "value"),
    [
        (DNS_NAME_NAMESPACE, "EXAMPLE.COM."),
        (IP_ADDRESS_NAMESPACE, "2001:0DB8::1"),
        (X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),
    ],
)
def test_normalize_identifier_preserves_original_value(namespace, value):
    """Normalize without modifying the original identifier."""

    identifier = AssetIdentifier(
        namespace=namespace,
        value=value,
    )

    normalize_identifier(identifier)

    assert identifier.value == value


# =========================================================
# Invalid identifiers
# =========================================================


@pytest.mark.parametrize(
    "identifier",
    [
        "example.com",
        None,
        123,
        b"example.com",
    ],
)
def test_normalize_identifier_rejects_invalid_objects(identifier):
    """Require an AssetIdentifier instance."""

    with pytest.raises(TypeError, match="AssetIdentifier"):
        normalize_identifier(identifier)


def test_normalize_identifier_rejects_unsupported_namespace():
    """Reject namespaces without a registered normalizer."""

    identifier = AssetIdentifier(
        namespace="unknown-namespace",
        value="example",
    )

    with pytest.raises(
        ValueError,
        match="Unsupported identifier namespace",
    ):
        normalize_identifier(identifier)
