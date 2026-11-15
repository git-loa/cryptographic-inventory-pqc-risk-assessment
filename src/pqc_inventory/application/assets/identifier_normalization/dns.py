"""DNS identifier normalization."""

import idna

from pqc_inventory.application.assets.identifier_normalization._common import (
    _require_identifier_text,
)


def normalize_dns_name(value: str) -> str:
    """Return the canonical ASCII representation of a DNS name.

    Applies IDNA UTS #46 processing with STD3 rules.

    A single trailing DNS root dot is accepted and removed.

    Args:
        value: DNS hostname to normalize.

    Returns:
        Lowercase ASCII representation of the hostname.

    Raises:
        TypeError: If the supplied value is not a string.
        ValueError: If the DNS name is invalid or unsupported.
    """

    hostname = _require_identifier_text(value, "DNS name")

    if any(character.isspace() for character in hostname):
        raise ValueError("DNS name cannot contain whitespace.")

    if "*" in hostname:
        raise ValueError("Wildcard DNS names are not valid asset identifiers.")

    hostname = hostname.removesuffix(".")

    if not hostname or hostname.endswith("."):
        raise ValueError("DNS name contains an empty label.")

    try:
        normalized = (
            idna.encode(
                hostname,
                uts46=True,
                std3_rules=True,
            )
            .decode("ascii")
            .lower()
        )
    except idna.IDNAError as error:
        raise ValueError(f"Invalid DNS name: {value!r}.") from error

    if len(normalized) > 253:
        raise ValueError("Normalized DNS name exceeds 253 characters.")

    return normalized
