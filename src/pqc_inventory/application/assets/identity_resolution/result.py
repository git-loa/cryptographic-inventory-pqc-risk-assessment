"""Identity resolution outcomes and their validation."""

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID

# =========================================================
# Resolution status
# =========================================================


class IdentityResolutionStatus(StrEnum):
    """Represent the outcome of asset identity resolution."""

    CONFIRMED_MATCH = "confirmed_match"
    POSSIBLE_MATCH = "possible_match"
    NO_MATCH = "no_match"
    INSUFFICIENT_INFORMATION = "insufficient_information"


# =========================================================
# Result attribute validation
# =========================================================


def _validate_unique_tuple(
    values: object,
    expected_type: type,
    field_name: str,
) -> None:
    """Validate a tuple containing unique values of the expected type."""

    if not isinstance(values, tuple):
        raise TypeError(f"{field_name} must be a tuple.")

    if any(not isinstance(value, expected_type) for value in values):
        raise TypeError(
            f"All {field_name} entries must be " f"{expected_type.__name__} values."
        )

    if len(set(values)) != len(values):
        raise ValueError(f"{field_name} entries must be unique.")


def _validate_namespaces(
    matched: tuple[str, ...],
    conflicting: tuple[str, ...],
) -> None:
    """Validate matched and conflicting identifier namespaces."""

    namespaces = matched + conflicting

    if any(not namespace.strip() for namespace in namespaces):
        raise ValueError("Identifier namespaces cannot be empty.")


# =========================================================
# Identity resolution result
# =========================================================


@dataclass(frozen=True, slots=True)
class IdentityResolutionResult:
    """Record the outcome of an asset identity resolution attempt.

    A confirmed match identifies exactly one existing asset.

    A possible match identifies candidates requiring further investigation.

    A no-match result indicates that no candidate has matching evidence.

    An insufficient-information result indicates that the available
    identifiers cannot establish whether a candidate matches.
    """

    status: IdentityResolutionStatus
    reason: str

    matched_asset_id: UUID | None = None
    candidate_asset_ids: tuple[UUID, ...] = ()
    matched_identifier_namespaces: tuple[str, ...] = ()
    conflicting_identifier_namespaces: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate result attributes and their consistency."""

        self._validate_attributes()
        self._validate_result_consistency()

    def _validate_attributes(self) -> None:
        """Validate the types and basic constraints of result attributes."""

        if not isinstance(self.status, IdentityResolutionStatus):
            raise TypeError("status must be an IdentityResolutionStatus.")

        if not isinstance(self.reason, str):
            raise TypeError("reason must be a string.")

        if not self.reason.strip():
            raise ValueError("reason cannot be empty.")

        if self.matched_asset_id is not None and not isinstance(
            self.matched_asset_id,
            UUID,
        ):
            raise TypeError("matched_asset_id must be a UUID or None.")

        _validate_unique_tuple(
            self.candidate_asset_ids,
            UUID,
            "candidate_asset_ids",
        )

        _validate_unique_tuple(
            self.matched_identifier_namespaces,
            str,
            "matched_identifier_namespaces",
        )

        _validate_unique_tuple(
            self.conflicting_identifier_namespaces,
            str,
            "conflicting_identifier_namespaces",
        )

        _validate_namespaces(
            self.matched_identifier_namespaces,
            self.conflicting_identifier_namespaces,
        )

    def _validate_result_consistency(self) -> None:
        """Ensure result attributes agree with the resolution status."""

        if self.status == IdentityResolutionStatus.CONFIRMED_MATCH:
            self._validate_confirmed_match()
            return

        if self.status == IdentityResolutionStatus.POSSIBLE_MATCH:
            self._validate_possible_match()
            return

        if self.status == IdentityResolutionStatus.NO_MATCH:
            self._validate_no_match()
            return

        self._validate_insufficient_information()

    def _validate_confirmed_match(self) -> None:
        """Validate a confirmed identity resolution."""

        if self.matched_asset_id is None:
            raise ValueError("A confirmed match requires matched_asset_id.")

        if self.candidate_asset_ids:
            raise ValueError("A confirmed match cannot contain unresolved candidates.")

        if not self.matched_identifier_namespaces:
            raise ValueError(
                "A confirmed match requires matching identifier namespaces."
            )

        if self.conflicting_identifier_namespaces:
            raise ValueError(
                "A confirmed match cannot contain conflicting identifiers."
            )

    def _validate_possible_match(self) -> None:
        """Validate an ambiguous identity resolution."""

        if self.matched_asset_id is not None:
            raise ValueError(
                "A possible match cannot have a confirmed matched_asset_id."
            )

        if not self.candidate_asset_ids:
            raise ValueError("A possible match requires at least one candidate asset.")

        if not self.matched_identifier_namespaces:
            raise ValueError(
                "A possible match requires matching identifier namespaces."
            )

    def _validate_no_match(self) -> None:
        """Validate a resolution with no matching candidates."""

        if self.matched_asset_id is not None:
            raise ValueError("A no-match result cannot contain matched_asset_id.")

        if (
            self.candidate_asset_ids
            or self.matched_identifier_namespaces
            or self.conflicting_identifier_namespaces
        ):
            raise ValueError(
                "A no-match result cannot contain candidate assets "
                "or identifier information."
            )

    def _validate_insufficient_information(self) -> None:
        """Validate a resolution with insufficient comparison evidence."""

        if self.matched_asset_id is not None:
            raise ValueError(
                "An insufficient-information result cannot have matched_asset_id."
            )

        if self.matched_identifier_namespaces or self.conflicting_identifier_namespaces:
            raise ValueError(
                "An insufficient-information result cannot contain "
                "matched or conflicting identifiers."
            )
