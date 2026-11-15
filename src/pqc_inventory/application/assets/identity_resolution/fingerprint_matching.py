"""Certificate fingerprint extraction and comparison."""

from dataclasses import dataclass, field
from enum import StrEnum
from typing import NamedTuple
from collections.abc import Mapping
from uuid import UUID

from pqc_inventory.application.assets.identifier_normalization import (
    X509_FINGERPRINT_LEGACY_NAMESPACES,
    X509_FINGERPRINT_NAMESPACES,
    normalize_identifier,
)
from pqc_inventory.domain.assets.asset import Asset

# =========================================================
# Candidate comparison outcomes
# =========================================================


class _CandidateMatchStatus(StrEnum):
    """Represent the comparison outcome for one candidate."""

    CONFIRMED = "confirmed"
    POSSIBLE = "possible"
    DIFFERENT = "different"
    UNCOMPARABLE = "uncomparable"


class _CandidateFingerprintComparison(NamedTuple):
    """Record fingerprint comparison results for one candidate."""

    status: _CandidateMatchStatus
    matched_namespaces: frozenset[str]
    conflicting_namespaces: frozenset[str]


# =========================================================
# Certificate fingerprint extraction
# =========================================================


def _get_certificate_fingerprints(
    asset: Asset,
) -> dict[str, str]:
    """Return normalized certificate fingerprints by namespace.

    Multiple representations of the same fingerprint are accepted
    when they normalize to the same value.

    Conflicting values within one namespace are rejected.
    """

    fingerprints: dict[str, str] = {}

    for identifier in asset.identifiers:
        namespace = identifier.namespace

        if namespace not in X509_FINGERPRINT_NAMESPACES:
            continue

        normalized = normalize_identifier(identifier)

        existing_value = fingerprints.get(namespace)

        if existing_value is not None and existing_value != normalized:
            raise ValueError(
                "A certificate cannot have conflicting values "
                f"for fingerprint namespace {namespace!r}."
            )

        fingerprints[namespace] = normalized

    return fingerprints


# =========================================================
# Certificate fingerprint comparison
# =========================================================


def _compare_certificate_fingerprints(
    discovered: Mapping[str, str],
    candidate: Mapping[str, str],
) -> _CandidateFingerprintComparison:
    """Compare fingerprint values shared by two certificates.

    Strong fingerprint matches can confirm identity when no
    conflicting fingerprints exist.

    Legacy fingerprint matches cannot independently confirm identity.

    Strong fingerprint conflicts without strong matching evidence
    classify the candidate as different.
    """

    shared_namespaces = discovered.keys() & candidate.keys()

    if not shared_namespaces:
        return _CandidateFingerprintComparison(
            status=_CandidateMatchStatus.UNCOMPARABLE,
            matched_namespaces=frozenset(),
            conflicting_namespaces=frozenset(),
        )

    matched = frozenset(
        namespace
        for namespace in shared_namespaces
        if discovered[namespace] == candidate[namespace]
    )

    conflicting = frozenset(
        namespace
        for namespace in shared_namespaces
        if discovered[namespace] != candidate[namespace]
    )

    strong_matches = matched - X509_FINGERPRINT_LEGACY_NAMESPACES
    strong_conflicts = conflicting - X509_FINGERPRINT_LEGACY_NAMESPACES

    if strong_conflicts:
        status = (
            _CandidateMatchStatus.POSSIBLE
            if strong_matches
            else _CandidateMatchStatus.DIFFERENT
        )

    elif strong_matches:
        status = (
            _CandidateMatchStatus.POSSIBLE
            if conflicting
            else _CandidateMatchStatus.CONFIRMED
        )

    elif matched:
        status = _CandidateMatchStatus.POSSIBLE

    else:
        status = _CandidateMatchStatus.DIFFERENT

    return _CandidateFingerprintComparison(
        status=status,
        matched_namespaces=matched,
        conflicting_namespaces=conflicting,
    )


# =========================================================
# Candidate comparison summary
# =========================================================


@dataclass(slots=True)
class _CertificateMatchSummary:
    """Accumulate comparison results across certificate candidates."""

    confirmed_asset_ids: set[UUID] = field(default_factory=set)
    possible_asset_ids: set[UUID] = field(default_factory=set)
    uncomparable_asset_ids: set[UUID] = field(default_factory=set)

    matched_namespaces: set[str] = field(default_factory=set)
    conflicting_namespaces: set[str] = field(default_factory=set)

    def record(
        self,
        asset_id: UUID,
        comparison: _CandidateFingerprintComparison,
    ) -> None:
        """Record the outcome of one candidate comparison."""

        if comparison.status == _CandidateMatchStatus.CONFIRMED:
            self.confirmed_asset_ids.add(asset_id)

        elif comparison.status == _CandidateMatchStatus.POSSIBLE:
            self.possible_asset_ids.add(asset_id)

        elif comparison.status == _CandidateMatchStatus.UNCOMPARABLE:
            self.uncomparable_asset_ids.add(asset_id)

        if comparison.status in {
            _CandidateMatchStatus.CONFIRMED,
            _CandidateMatchStatus.POSSIBLE,
        }:
            self.matched_namespaces.update(comparison.matched_namespaces)

            self.conflicting_namespaces.update(comparison.conflicting_namespaces)
