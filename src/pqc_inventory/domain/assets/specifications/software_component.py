"""Software component asset specification."""

from dataclasses import dataclass
from typing import ClassVar

from pqc_inventory.domain.assets._validation import (
    validate_optional_text,
    validate_required_text,
)
from pqc_inventory.domain.assets.enums import AssetType
from pqc_inventory.domain.assets.specifications.base import (
    AssetSpecification,
)


@dataclass(frozen=True, slots=True)
class SoftwareComponentSpecification(AssetSpecification):
    """Describe an installed or referenced software component."""

    SUPPORTED_ASSET_TYPES: ClassVar[frozenset[AssetType]] = frozenset(
        {AssetType.SOFTWARE_COMPONENT}
    )

    name: str
    version: str | None = None
    vendor: str | None = None
    ecosystem: str | None = None

    def __post_init__(self) -> None:
        """Validate software component metadata."""

        validate_required_text(self.name, "name")
        validate_optional_text(self.version, "version")
        validate_optional_text(self.vendor, "vendor")
        validate_optional_text(self.ecosystem, "ecosystem")
