"""IP address normalization."""

import ipaddress

from pqc_inventory.application.assets.identifier_normalization._common import (
    _require_identifier_text,
)


def normalize_ip_address(value: str) -> str:
    """Return the canonical representation of an IPv4 or IPv6 address.

    Scoped IP addresses are deliberately unsupported because their
    scope identifiers are interface-dependent.

    Args:
        value: IPv4 or IPv6 address to normalize.

    Returns:
        Canonical IPv4 or compressed IPv6 representation.

    Raises:
        TypeError: If the supplied value is not a string.
        ValueError: If the IP address is invalid or scoped.
    """

    address = _require_identifier_text(value, "IP address")

    if "%" in address:
        raise ValueError("Scoped IP addresses are not supported.")

    try:
        return str(ipaddress.ip_address(address))
    except ValueError as error:
        raise ValueError(f"Invalid IP address: {value!r}.") from error
