"""Base contract for asset specifications."""

from typing import ClassVar

from pqc_inventory.domain.assets.enums import AssetType


class AssetSpecification:  # pylint: disable=too-few-public-methods
    """Define the compatibility contract for asset specifications."""

    __slots__ = ()

    SUPPORTED_ASSET_TYPES: ClassVar[frozenset[AssetType]] = frozenset()

    def __init_subclass__(cls, **kwargs: object) -> None:
        """Validate the asset categories declared by subclasses."""

        super().__init_subclass__(**kwargs)

        supported_types = cls.SUPPORTED_ASSET_TYPES

        if not isinstance(supported_types, frozenset) or not supported_types:
            raise TypeError(
                f"{cls.__name__}.SUPPORTED_ASSET_TYPES must be "
                "a non-empty frozenset of AssetType values."
            )

        if not all(isinstance(asset_type, AssetType) for asset_type in supported_types):
            raise TypeError(
                f"{cls.__name__}.SUPPORTED_ASSET_TYPES must contain "
                "only AssetType values."
            )

    @classmethod
    def supports_asset_type(cls, asset_type: AssetType) -> bool:
        """Check whether the specification supports an asset category."""

        if not isinstance(asset_type, AssetType):
            raise TypeError("asset_type must be an AssetType.")

        return asset_type in cls.SUPPORTED_ASSET_TYPES
