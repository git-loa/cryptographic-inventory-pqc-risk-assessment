"""Public interface for asset identifier normalization."""

from pqc_inventory.application.assets.identifier_normalization.dispatcher import (
    DNS_NAME_NAMESPACE,
    IP_ADDRESS_NAMESPACE,
    normalize_identifier,
)
from pqc_inventory.application.assets.identifier_normalization.dns import (
    normalize_dns_name,
)
from pqc_inventory.application.assets.identifier_normalization.fingerprints import (
    X509_FINGERPRINT_BLAKE2B_512_NAMESPACE,
    X509_FINGERPRINT_BLAKE2S_256_NAMESPACE,
    X509_FINGERPRINT_BLAKE3_256_NAMESPACE,
    X509_FINGERPRINT_LEGACY_NAMESPACES,
    X509_FINGERPRINT_NAMESPACES,
    X509_FINGERPRINT_SHA1_NAMESPACE,
    X509_FINGERPRINT_SHA256_NAMESPACE,
    X509_FINGERPRINT_SHA384_NAMESPACE,
    X509_FINGERPRINT_SHA3_256_NAMESPACE,
    X509_FINGERPRINT_SHA512_NAMESPACE,
    normalize_fingerprint,
    normalize_x509_fingerprint,
)
from pqc_inventory.application.assets.identifier_normalization.ip import (
    normalize_ip_address,
)

__all__ = [
    "DNS_NAME_NAMESPACE",
    "IP_ADDRESS_NAMESPACE",
    "X509_FINGERPRINT_BLAKE2B_512_NAMESPACE",
    "X509_FINGERPRINT_BLAKE2S_256_NAMESPACE",
    "X509_FINGERPRINT_BLAKE3_256_NAMESPACE",
    "X509_FINGERPRINT_LEGACY_NAMESPACES",
    "X509_FINGERPRINT_NAMESPACES",
    "X509_FINGERPRINT_SHA1_NAMESPACE",
    "X509_FINGERPRINT_SHA256_NAMESPACE",
    "X509_FINGERPRINT_SHA384_NAMESPACE",
    "X509_FINGERPRINT_SHA3_256_NAMESPACE",
    "X509_FINGERPRINT_SHA512_NAMESPACE",
    "normalize_dns_name",
    "normalize_fingerprint",
    "normalize_identifier",
    "normalize_ip_address",
    "normalize_x509_fingerprint",
]
