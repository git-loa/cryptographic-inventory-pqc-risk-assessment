"""Cryptographic key reference asset specification."""

from dataclasses import dataclass
from typing import ClassVar

from pqc_inventory.domain.assets._validation import (
    validate_optional_text,
    validate_positive_integer,
    validate_required_text,
)
from pqc_inventory.domain.assets.enums import AssetType
from pqc_inventory.domain.assets.specifications.base import (
    AssetSpecification,
)


@dataclass(frozen=True, slots=True)
class CryptographicKeyReferenceSpecification(AssetSpecification):
    """Describe cryptographic key metadata without storing key material."""

    SUPPORTED_ASSET_TYPES: ClassVar[frozenset[AssetType]] = frozenset(
        {AssetType.CRYPTOGRAPHIC_KEY_REFERENCE}
    )

    algorithm: str
    key_size_bits: int | None = None
    curve: str | None = None
    key_usage: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate cryptographic key metadata."""

        validate_required_text(self.algorithm, "algorithm")

        validate_positive_integer(
            self.key_size_bits,
            "key_size_bits",
        )

        validate_optional_text(self.curve, "curve")

        self._validate_key_usage()

    def _validate_key_usage(self) -> None:
        """Validate supplied key usage entries."""

        if not isinstance(self.key_usage, tuple):
            raise TypeError("key_usage must be a tuple of strings.")

        for usage in self.key_usage:
            validate_required_text(usage, "key_usage entry")
