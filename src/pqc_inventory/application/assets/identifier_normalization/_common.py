"""Private helpers for identifier normalization."""


def _require_identifier_text(
    value: object,
    field_name: str,
) -> str:
    """Require non-empty text without surrounding whitespace."""

    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string.")

    if not value:
        raise ValueError(f"{field_name} cannot be empty.")

    if value != value.strip():
        raise ValueError(f"{field_name} cannot contain surrounding whitespace.")

    return value
