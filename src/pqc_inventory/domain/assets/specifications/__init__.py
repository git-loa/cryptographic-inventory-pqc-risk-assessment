"""Public interface for asset specifications."""

from pqc_inventory.domain.assets.specifications.base import (
    AssetSpecification,
)
from pqc_inventory.domain.assets.specifications.certificate import (
    CertificateSpecification,
    CertificateValidity,
    PublicKeyInfo,
)
from pqc_inventory.domain.assets.specifications.cryptographic_key_reference import (
    CryptographicKeyReferenceSpecification,
)
from pqc_inventory.domain.assets.specifications.network_endpoint import (
    NetworkEndpointSpecification,
)
from pqc_inventory.domain.assets.specifications.software_component import (
    SoftwareComponentSpecification,
)

__all__ = [
    "AssetSpecification",
    "CertificateSpecification",
    "CertificateValidity",
    "CryptographicKeyReferenceSpecification",
    "NetworkEndpointSpecification",
    "PublicKeyInfo",
    "SoftwareComponentSpecification",
]
