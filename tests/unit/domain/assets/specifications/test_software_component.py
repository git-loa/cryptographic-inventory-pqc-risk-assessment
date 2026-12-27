"""Tests for software component specifications."""

import pytest

from pqc_inventory.domain.assets.specifications import (
    SoftwareComponentSpecification,
)

# =========================================================
# Construction
# =========================================================


def test_create_software_component_specification():
    """Create software component metadata."""

    specification = SoftwareComponentSpecification(
        name="OpenSSL",
        version="3.5.5",
        vendor="OpenSSL Project",
        ecosystem="system_package",
    )

    assert specification.name == "OpenSSL"
    assert specification.version == "3.5.5"
    assert specification.vendor == "OpenSSL Project"
    assert specification.ecosystem == "system_package"


def test_software_component_allows_missing_metadata():
    """Allow unavailable optional software metadata."""

    specification = SoftwareComponentSpecification(
        name="OpenSSL",
    )

    assert specification.version is None
    assert specification.vendor is None
    assert specification.ecosystem is None


# =========================================================
# Attribute validation
# =========================================================


@pytest.mark.parametrize(
    "name",
    ["", "   "],
)
def test_software_component_rejects_empty_name(name):
    """Require a non-empty component name."""

    with pytest.raises(ValueError, match="name"):
        SoftwareComponentSpecification(name=name)


@pytest.mark.parametrize(
    "name",
    [None, 123, True],
)
def test_software_component_rejects_invalid_name_type(name):
    """Require the component name to be a string."""

    with pytest.raises(TypeError, match="name"):
        SoftwareComponentSpecification(name=name)


@pytest.mark.parametrize(
    "field_name",
    ["version", "vendor", "ecosystem"],
)
def test_software_component_rejects_empty_optional_text(field_name):
    """Reject empty optional software metadata."""

    with pytest.raises(ValueError):
        SoftwareComponentSpecification(
            name="OpenSSL",
            **{field_name: "   "},
        )


@pytest.mark.parametrize(
    "field_name",
    ["version", "vendor", "ecosystem"],
)
def test_software_component_rejects_invalid_optional_text_type(field_name):
    """Require optional software metadata to be strings."""

    with pytest.raises(TypeError):
        SoftwareComponentSpecification(
            name="OpenSSL",
            **{field_name: 123},
        )


# =========================================================
# Immutability
# =========================================================


def test_software_component_is_immutable():
    """Prevent modification of software component metadata."""

    specification = SoftwareComponentSpecification(
        name="OpenSSL",
        version="3.5.5",
    )

    with pytest.raises(AttributeError):
        specification.version = "3.6.0"
