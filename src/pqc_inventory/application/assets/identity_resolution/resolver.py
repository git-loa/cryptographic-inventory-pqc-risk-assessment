"""Application service for resolving certificate asset identities."""

from collections.abc import Sequence
from uuid import UUID

from pqc_inventory.application.assets.identity_resolution.fingerprint_matching import (
    _CertificateMatchSummary,
    _compare_certificate_fingerprints,
    _get_certificate_fingerprints,
)
from pqc_inventory.application.assets.identity_resolution.result import (
    IdentityResolutionResult,
    IdentityResolutionStatus,
)
from pqc_inventory.domain.assets.asset import Asset
from pqc_inventory.domain.assets.enums import AssetType

# =========================================================
# Asset identity resolver
# =========================================================


class AssetIdentityResolver:  # pylint: disable=too-few-public-methods
    """Resolve certificate assets against existing inventory assets."""

    def resolve(
        self,
        discovered_asset: Asset,
        candidate_assets: Sequence[Asset],
    ) -> IdentityResolutionResult:
        """Resolve a discovered certificate against existing candidates.

        Args:
            discovered_asset: Newly discovered asset.
            candidate_assets: Existing assets considered for matching.

        Returns:
            The identity resolution outcome.

        Raises:
            TypeError: If supplied objects are invalid.
            ValueError: If candidate identifiers or fingerprint information
                are inconsistent.
            NotImplementedError: If the discovered asset type is unsupported.
        """

        self._validate_inputs(
            discovered_asset,
            candidate_assets,
        )

        if discovered_asset.asset_type != AssetType.CERTIFICATE:
            raise NotImplementedError(
                "Identity resolution currently supports certificates only."
            )

        discovered_fingerprints = _get_certificate_fingerprints(discovered_asset)

        if not discovered_fingerprints:
            return self._insufficient_information_result()

        summary = self._evaluate_candidates(
            discovered_fingerprints,
            candidate_assets,
        )

        return self._build_result(summary)

    # -----------------------------------------------------
    # Input validation
    # -----------------------------------------------------

    @staticmethod
    def _validate_inputs(
        discovered_asset: Asset,
        candidate_assets: Sequence[Asset],
    ) -> None:
        """Validate resolver input objects."""

        if not isinstance(discovered_asset, Asset):
            raise TypeError("discovered_asset must be an Asset.")

        if isinstance(candidate_assets, (str, bytes)) or not isinstance(
            candidate_assets,
            Sequence,
        ):
            raise TypeError("candidate_assets must be a sequence of Assets.")

        candidate_ids: set[UUID] = set()

        for candidate in candidate_assets:
            if not isinstance(candidate, Asset):
                raise TypeError("Every candidate must be an Asset.")

            if candidate.asset_id in candidate_ids:
                raise ValueError("Candidate asset identifiers must be unique.")

            candidate_ids.add(candidate.asset_id)

    # -----------------------------------------------------
    # Candidate evaluation
    # -----------------------------------------------------

    def _evaluate_candidates(
        self,
        discovered_fingerprints: dict[str, str],
        candidate_assets: Sequence[Asset],
    ) -> _CertificateMatchSummary:
        """Evaluate existing certificate candidates."""

        summary = _CertificateMatchSummary()

        for candidate in candidate_assets:
            if candidate.asset_type != AssetType.CERTIFICATE:
                continue

            candidate_fingerprints = _get_certificate_fingerprints(candidate)

            comparison = _compare_certificate_fingerprints(
                discovered_fingerprints,
                candidate_fingerprints,
            )

            summary.record(
                candidate.asset_id,
                comparison,
            )

        return summary

    # -----------------------------------------------------
    # Result construction
    # -----------------------------------------------------

    @staticmethod
    def _insufficient_information_result() -> IdentityResolutionResult:
        """Build a result when the discovered certificate lacks fingerprints."""

        return IdentityResolutionResult(
            status=IdentityResolutionStatus.INSUFFICIENT_INFORMATION,
            reason=(
                "The discovered certificate has no supported fingerprint identifier."
            ),
        )

    @staticmethod
    def _build_result(
        summary: _CertificateMatchSummary,
    ) -> IdentityResolutionResult:
        """Construct the final result from candidate comparisons."""

        confirmed_ids = summary.confirmed_asset_ids
        possible_ids = summary.possible_asset_ids
        uncomparable_ids = summary.uncomparable_asset_ids

        matched_namespaces = tuple(sorted(summary.matched_namespaces))

        conflicting_namespaces = tuple(sorted(summary.conflicting_namespaces))

        if len(confirmed_ids) == 1 and not possible_ids and not uncomparable_ids:
            return IdentityResolutionResult(
                status=IdentityResolutionStatus.CONFIRMED_MATCH,
                matched_asset_id=next(iter(confirmed_ids)),
                matched_identifier_namespaces=matched_namespaces,
                reason=(
                    "A strong certificate fingerprint matches exactly "
                    "one existing certificate asset."
                ),
            )

        candidate_ids = tuple(
            sorted(
                confirmed_ids | possible_ids | uncomparable_ids,
                key=str,
            )
        )

        if confirmed_ids or possible_ids:
            return IdentityResolutionResult(
                status=IdentityResolutionStatus.POSSIBLE_MATCH,
                candidate_asset_ids=candidate_ids,
                matched_identifier_namespaces=matched_namespaces,
                conflicting_identifier_namespaces=conflicting_namespaces,
                reason=(
                    "One or more existing certificate records require "
                    "review because the available fingerprint information "
                    "does not establish one unambiguous match."
                ),
            )

        if uncomparable_ids:
            return IdentityResolutionResult(
                status=IdentityResolutionStatus.INSUFFICIENT_INFORMATION,
                candidate_asset_ids=tuple(sorted(uncomparable_ids, key=str)),
                reason=(
                    "Existing certificate candidates could not be compared "
                    "because they do not share a supported fingerprint namespace."
                ),
            )

        return IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            reason="No existing certificate has a matching strong fingerprint.",
        )
