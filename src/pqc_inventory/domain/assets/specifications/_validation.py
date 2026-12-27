"""Shared validation for asset specifications."""

from pqc_inventory.domain.assets._validation import (
    validate_optional_text,
    validate_positive_integer,
    validate_required_text,
)


def validate_key_characteristics(
    algorithm: str,
    key_size_bits: int | None,
    curve: str | None,
) -> None:
    """Validate common cryptographic key characteristics."""

    validate_required_text(algorithm, "algorithm")
    validate_positive_integer(key_size_bits, "key_size_bits")
    validate_optional_text(curve, "curve")
