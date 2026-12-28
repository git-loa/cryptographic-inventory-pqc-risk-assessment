"""Tests for AssetIdentifier attributes and value semantics."""

from dataclasses import FrozenInstanceError

import pytest

from pqc_inventory.domain.assets.identifiers import AssetIdentifier


def test_create_asset_identifier():
    """Create an identifier with all basic attributes."""

    identifier = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        issuer="DNS",
    )

    assert identifier.namespace == "dns-name"
    assert identifier.value == "example.com"
    assert identifier.issuer == "DNS"


def test_identifier_allows_missing_issuer():
    """Allow identifiers without an issuer."""

    identifier = AssetIdentifier(
        namespace="ip-address",
        value="192.0.2.10",
    )

    assert identifier.issuer is None


@pytest.mark.parametrize("field_name", ["namespace", "value", "issuer"])
@pytest.mark.parametrize("invalid_value", ["", " ", "\t", "\n"])
def test_identifier_rejects_empty_text(field_name, invalid_value):
    """Reject empty or whitespace-only identifier attributes."""

    attributes = {
        "namespace": "dns-name",
        "value": "example.com",
        "issuer": "DNS",
    }
    attributes[field_name] = invalid_value

    with pytest.raises(ValueError, match=field_name):
        AssetIdentifier(**attributes)


@pytest.mark.parametrize("field_name", ["namespace", "value", "issuer"])
@pytest.mark.parametrize("invalid_value", [123, True, b"invalid"])
def test_identifier_rejects_invalid_text_type(field_name, invalid_value):
    """Require identifier attributes to be strings."""

    attributes = {
        "namespace": "dns-name",
        "value": "example.com",
        "issuer": "DNS",
    }
    attributes[field_name] = invalid_value

    with pytest.raises(TypeError, match=field_name):
        AssetIdentifier(**attributes)


@pytest.mark.parametrize("field_name", ["namespace", "value"])
def test_identifier_rejects_missing_required_text(field_name):
    """Reject None for required identifier attributes."""

    attributes = {
        "namespace": "dns-name",
        "value": "example.com",
    }
    attributes[field_name] = None

    with pytest.raises(TypeError, match=field_name):
        AssetIdentifier(**attributes)


def test_identifiers_with_identical_attributes_are_equal():
    """Recognize identical identifiers as equal and equally hashable."""

    first = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        issuer="DNS",
    )
    second = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        issuer="DNS",
    )

    assert first == second
    assert hash(first) == hash(second)


@pytest.mark.parametrize(
    ("field_name", "different_value"),
    [
        ("namespace", "custom-name"),
        ("value", "other.example.com"),
        ("issuer", "Another DNS"),
        ("issuer", None),
    ],
)
def test_different_attributes_produce_unequal_identifiers(
    field_name,
    different_value,
):
    """Include all basic attributes in identifier equality."""

    attributes = {
        "namespace": "dns-name",
        "value": "example.com",
        "issuer": "DNS",
    }

    first = AssetIdentifier(**attributes)

    attributes[field_name] = different_value
    second = AssetIdentifier(**attributes)

    assert first != second


def test_identifier_preserves_original_representation():
    """Preserve supplied attributes without implicit normalization."""

    identifier = AssetIdentifier(
        namespace="X509-Fingerprint-SHA256",
        value="AA:BB:CC:DD",
        issuer="Example CA",
    )

    assert identifier.namespace == "X509-Fingerprint-SHA256"
    assert identifier.value == "AA:BB:CC:DD"
    assert identifier.issuer == "Example CA"


@pytest.mark.parametrize(
    ("field_name", "new_value"),
    [
        ("namespace", "custom-name"),
        ("value", "other.example.com"),
        ("issuer", "Another DNS"),
    ],
)
def test_asset_identifier_is_immutable(field_name, new_value):
    """Prevent modification of identifier attributes."""

    identifier = AssetIdentifier(
        namespace="dns-name",
        value="example.com",
        issuer="DNS",
    )

    with pytest.raises(FrozenInstanceError):
        setattr(identifier, field_name, new_value)
