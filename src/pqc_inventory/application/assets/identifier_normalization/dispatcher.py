"""Dispatch external identifier normalization by namespace."""

from collections.abc import Callable, Mapping
from types import MappingProxyType

from pqc_inventory.application.assets.identifier_normalization.dns import (
    normalize_dns_name,
)
from pqc_inventory.application.assets.identifier_normalization.fingerprints import (
    X509_FINGERPRINT_NAMESPACES,
    normalize_x509_fingerprint,
)
from pqc_inventory.application.assets.identifier_normalization.ip import (
    normalize_ip_address,
)
from pqc_inventory.domain.assets.identifiers import AssetIdentifier

# =========================================================
# Identifier namespaces
# =========================================================

DNS_NAME_NAMESPACE = "dns-name"
IP_ADDRESS_NAMESPACE = "ip-address"


# =========================================================
# Normalizer registry
# =========================================================

_IdentifierNormalizer = Callable[[str], str]

_IDENTIFIER_NORMALIZERS: Mapping[
    str,
    _IdentifierNormalizer,
] = MappingProxyType(
    {
        DNS_NAME_NAMESPACE: normalize_dns_name,
        IP_ADDRESS_NAMESPACE: normalize_ip_address,
    }
)


# =========================================================
# Identifier dispatcher
# =========================================================


def normalize_identifier(identifier: AssetIdentifier) -> str:
    """Normalize a supported external identifier for comparison.

    Dispatches normalization according to the identifier namespace.

    The original AssetIdentifier remains unchanged.

    Args:
        identifier: External asset identifier to normalize.

    Returns:
        Canonical representation of the identifier.

    Raises:
        TypeError: If the supplied object is not an AssetIdentifier.
        ValueError: If the namespace is unsupported or its value is invalid.
    """

    if not isinstance(identifier, AssetIdentifier):
        raise TypeError("identifier must be an AssetIdentifier.")

    namespace = identifier.namespace

    normalizer = _IDENTIFIER_NORMALIZERS.get(namespace)

    if normalizer is not None:
        return normalizer(identifier.value)

    if namespace in X509_FINGERPRINT_NAMESPACES:
        return normalize_x509_fingerprint(
            identifier.value,
            namespace,
        )

    raise ValueError(f"Unsupported identifier namespace: {namespace!r}.")
