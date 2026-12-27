"""X.509 certificate asset specification."""

from dataclasses import dataclass
from datetime import datetime
from typing import ClassVar

from pqc_inventory.domain.assets._validation import (
    validate_datetime_interval,
    validate_optional_text,
    validate_positive_integer,
    validate_required_text,
)
from pqc_inventory.domain.assets.enums import AssetType
from pqc_inventory.domain.assets.specifications.base import (
    AssetSpecification,
)

# =========================================================
# Certificate validity
# =========================================================


@dataclass(frozen=True, slots=True)
class CertificateValidity:
    """Represent an X.509 certificate validity period."""

    not_before: datetime | None = None
    not_after: datetime | None = None

    def __post_init__(self) -> None:
        """Validate certificate validity dates."""

        validate_datetime_interval(
            self.not_before,
            self.not_after,
            "not_before",
            "not_after",
        )


# =========================================================
# Public key information
# =========================================================


@dataclass(frozen=True, slots=True)
class PublicKeyInfo:
    """Describe the public-key characteristics of a certificate."""

    algorithm: str
    key_size_bits: int | None = None
    curve: str | None = None

    def __post_init__(self) -> None:
        """Validate public-key metadata."""

        validate_required_text(self.algorithm, "algorithm")

        validate_positive_integer(
            self.key_size_bits,
            "key_size_bits",
        )

        validate_optional_text(self.curve, "curve")


# =========================================================
# Certificate specification
# =========================================================


@dataclass(frozen=True, slots=True)
class CertificateSpecification(AssetSpecification):
    """Describe technical metadata associated with an X.509 certificate."""

    SUPPORTED_ASSET_TYPES: ClassVar[frozenset[AssetType]] = frozenset(
        {AssetType.CERTIFICATE}
    )

    serial_number: str
    subject: str | None = None
    issuer: str | None = None
    validity: CertificateValidity | None = None
    signature_algorithm: str | None = None
    public_key: PublicKeyInfo | None = None

    def __post_init__(self) -> None:
        """Validate certificate metadata."""

        self._validate_text_attributes()
        self._validate_nested_objects()

    def _validate_text_attributes(self) -> None:
        """Validate required and optional certificate attributes."""

        validate_required_text(
            self.serial_number,
            "serial_number",
        )
        validate_optional_text(self.subject, "subject")
        validate_optional_text(self.issuer, "issuer")
        validate_optional_text(
            self.signature_algorithm,
            "signature_algorithm",
        )

    def _validate_nested_objects(self) -> None:
        """Validate nested certificate value objects."""

        if self.validity is not None and not isinstance(
            self.validity,
            CertificateValidity,
        ):
            raise TypeError("validity must be a CertificateValidity.")

        if self.public_key is not None and not isinstance(
            self.public_key,
            PublicKeyInfo,
        ):
            raise TypeError("public_key must be a PublicKeyInfo.")
