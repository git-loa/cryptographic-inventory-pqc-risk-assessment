"""Network endpoint asset specification."""

from dataclasses import dataclass
from typing import ClassVar

from pqc_inventory.domain.assets._validation import (
    validate_required_text,
)
from pqc_inventory.domain.assets.enums import AssetType
from pqc_inventory.domain.assets.specifications.base import (
    AssetSpecification,
)


@dataclass(frozen=True, slots=True)
class NetworkEndpointSpecification(AssetSpecification):
    """Describe the technical properties of a network endpoint."""

    SUPPORTED_ASSET_TYPES: ClassVar[frozenset[AssetType]] = frozenset(
        {AssetType.NETWORK_SERVICE}
    )

    service_protocol: str
    port: int
    transport_protocol: str = "tcp"

    def __post_init__(self) -> None:
        """Validate network endpoint properties."""

        validate_required_text(
            self.service_protocol,
            "service_protocol",
        )
        validate_required_text(
            self.transport_protocol,
            "transport_protocol",
        )

        self._validate_port()

    def _validate_port(self) -> None:
        """Validate the network transport port."""

        if isinstance(self.port, bool) or not isinstance(self.port, int):
            raise TypeError("port must be an integer.")

        if not 1 <= self.port <= 65535:
            raise ValueError("port must be between 1 and 65535.")
