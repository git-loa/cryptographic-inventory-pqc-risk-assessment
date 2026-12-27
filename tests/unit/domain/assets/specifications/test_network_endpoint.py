"""Tests for network endpoint specifications."""

import pytest

from pqc_inventory.domain.assets.specifications import (
    NetworkEndpointSpecification,
)

# =========================================================
# Construction
# =========================================================


def test_create_network_endpoint_specification():
    """Create a valid network endpoint specification."""

    specification = NetworkEndpointSpecification(
        service_protocol="https",
        port=443,
    )

    assert specification.service_protocol == "https"
    assert specification.port == 443
    assert specification.transport_protocol == "tcp"


def test_network_endpoint_accepts_custom_transport_protocol():
    """Allow an explicitly specified transport protocol."""

    specification = NetworkEndpointSpecification(
        service_protocol="https",
        port=443,
        transport_protocol="udp",
    )

    assert specification.transport_protocol == "udp"


# =========================================================
# Port validation
# =========================================================


@pytest.mark.parametrize(
    "port",
    [1, 80, 443, 65535],
)
def test_network_endpoint_accepts_valid_ports(port):
    """Accept integer ports within the permitted range."""

    NetworkEndpointSpecification(
        service_protocol="https",
        port=port,
    )


@pytest.mark.parametrize(
    "port",
    [0, -1, 65536],
)
def test_network_endpoint_rejects_out_of_range_ports(port):
    """Reject integer ports outside the permitted range."""

    with pytest.raises(ValueError, match="between 1 and 65535"):
        NetworkEndpointSpecification(
            service_protocol="https",
            port=port,
        )


@pytest.mark.parametrize(
    "port",
    [True, False, "443", 443.0, None],
)
def test_network_endpoint_rejects_invalid_port_types(port):
    """Require the port to be an integer."""

    with pytest.raises(TypeError, match="port must be an integer"):
        NetworkEndpointSpecification(
            service_protocol="https",
            port=port,
        )


# =========================================================
# Protocol validation
# =========================================================


@pytest.mark.parametrize(
    "field_name",
    ["service_protocol", "transport_protocol"],
)
@pytest.mark.parametrize(
    "value",
    ["", "   "],
)
def test_network_endpoint_rejects_empty_protocol(
    field_name,
    value,
):
    """Reject empty protocol names."""

    attributes = {
        "service_protocol": "https",
        "port": 443,
        "transport_protocol": "tcp",
    }
    attributes[field_name] = value

    with pytest.raises(ValueError):
        NetworkEndpointSpecification(**attributes)


@pytest.mark.parametrize(
    "field_name",
    ["service_protocol", "transport_protocol"],
)
@pytest.mark.parametrize(
    "value",
    [None, 123, True],
)
def test_network_endpoint_rejects_invalid_protocol_type(
    field_name,
    value,
):
    """Require protocol names to be strings."""

    attributes = {
        "service_protocol": "https",
        "port": 443,
        "transport_protocol": "tcp",
    }
    attributes[field_name] = value

    with pytest.raises(TypeError):
        NetworkEndpointSpecification(**attributes)
