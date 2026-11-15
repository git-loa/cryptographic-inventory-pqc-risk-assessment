"""Tests for the public asset identity resolver."""

import pytest

from pqc_inventory.application.assets.identity_resolution.result import (
    IdentityResolutionStatus,
)
from pqc_inventory.application.assets.identifier_normalization import (
    X509_FINGERPRINT_SHA1_NAMESPACE,
    X509_FINGERPRINT_SHA256_NAMESPACE,
)
from pqc_inventory.domain.assets.asset import Asset
from pqc_inventory.domain.assets.enums import AssetType

# =========================================================
# Input validation
# =========================================================


def test_resolver_rejects_invalid_discovered_asset(resolver):
    """Require an Asset instance for the discovered object."""

    with pytest.raises(TypeError, match="discovered_asset"):
        resolver.resolve("invalid", [])


@pytest.mark.parametrize(
    "candidates",
    [None, "invalid", b"invalid", 123],
)
def test_resolver_rejects_invalid_candidate_collections(
    resolver,
    certificate_factory,
    candidates,
):
    """Require a sequence of candidate assets."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    with pytest.raises(TypeError, match="sequence"):
        resolver.resolve(discovered, candidates)


def test_resolver_rejects_invalid_candidate_objects(
    resolver,
    certificate_factory,
):
    """Require every candidate to be an Asset."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    with pytest.raises(TypeError, match="Every candidate"):
        resolver.resolve(discovered, [123])


def test_resolver_rejects_duplicate_candidate_ids(
    resolver,
    certificate_factory,
):
    """Reject candidates with duplicate internal asset identifiers."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    candidate = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "BB" * 32),))

    duplicate = Asset(
        asset_type=candidate.asset_type,
        name="Duplicate certificate",
        asset_id=candidate.asset_id,
        identifiers=candidate.identifiers,
    )

    with pytest.raises(ValueError, match="must be unique"):
        resolver.resolve(discovered, [candidate, duplicate])


# =========================================================
# Discovered asset classification
# =========================================================


def test_resolver_rejects_unsupported_discovered_asset(
    resolver,
    other_asset,
):
    """Restrict the initial resolver to certificate assets."""

    with pytest.raises(NotImplementedError, match="certificates only"):
        resolver.resolve(other_asset, [])


# =========================================================
# Confirmed matches
# =========================================================


def test_resolver_confirms_unique_strong_match(
    resolver,
    certificate_factory,
):
    """Confirm exactly one strong fingerprint match."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    candidate = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.CONFIRMED_MATCH
    assert result.matched_asset_id == candidate.asset_id


def test_resolver_ignores_candidates_ruled_out_by_strong_conflicts(
    resolver,
    certificate_factory,
):
    """Confirm identity when other candidates are conclusively different."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    matching = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    different = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "BB" * 32),))

    result = resolver.resolve(discovered, [matching, different])

    assert result.status == IdentityResolutionStatus.CONFIRMED_MATCH
    assert result.matched_asset_id == matching.asset_id


# =========================================================
# Possible matches
# =========================================================


def test_resolver_returns_possible_match_for_multiple_strong_matches(
    resolver,
    certificate_factory,
):
    """Require review when multiple assets match strongly."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    first = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    second = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    result = resolver.resolve(discovered, [first, second])

    assert result.status == IdentityResolutionStatus.POSSIBLE_MATCH
    assert set(result.candidate_asset_ids) == {
        first.asset_id,
        second.asset_id,
    }


def test_resolver_preserves_uncomparable_candidates(
    resolver,
    certificate_factory,
):
    """Require review when another candidate cannot be ruled out."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    matching = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    uncomparable = certificate_factory((("x509-fingerprint-sha384", "BB" * 48),))

    result = resolver.resolve(discovered, [matching, uncomparable])

    assert result.status == IdentityResolutionStatus.POSSIBLE_MATCH

    assert set(result.candidate_asset_ids) == {
        matching.asset_id,
        uncomparable.asset_id,
    }


# =========================================================
# No match
# =========================================================


def test_resolver_returns_no_match_for_conflicting_fingerprints(
    resolver,
    certificate_factory,
):
    """Return no match when all candidates are ruled out."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    candidate = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "BB" * 32),))

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.NO_MATCH


def test_resolver_returns_no_match_without_candidates(
    resolver,
    certificate_factory,
):
    """Return no match when the candidate collection is empty."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    result = resolver.resolve(discovered, [])

    assert result.status == IdentityResolutionStatus.NO_MATCH


def test_resolver_ignores_non_certificate_candidates(
    resolver,
    certificate_factory,
    other_asset,
):
    """Ignore candidates that are not certificates."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    matching = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    result = resolver.resolve(discovered, [other_asset, matching])

    assert result.status == IdentityResolutionStatus.CONFIRMED_MATCH
    assert result.matched_asset_id == matching.asset_id


def test_resolver_returns_no_match_for_only_other_asset_types(
    resolver,
    certificate_factory,
    other_asset,
):
    """Return no match when no certificate candidates exist."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    result = resolver.resolve(discovered, [other_asset])

    assert result.status == IdentityResolutionStatus.NO_MATCH


# =========================================================
# Insufficient information
# =========================================================


def test_resolver_handles_discovered_certificate_without_fingerprints(
    resolver,
):
    """Return insufficient information when discovery lacks fingerprints."""

    discovered = Asset(
        asset_type=AssetType.CERTIFICATE,
        name="Certificate without fingerprints",
    )

    result = resolver.resolve(discovered, [])

    assert result.status == IdentityResolutionStatus.INSUFFICIENT_INFORMATION


def test_resolver_returns_insufficient_information_for_uncomparable_candidates(
    resolver,
    certificate_factory,
):
    """Retain candidates with no common fingerprint namespaces."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    candidate = certificate_factory((("x509-fingerprint-sha384", "BB" * 48),))

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.INSUFFICIENT_INFORMATION
    assert result.candidate_asset_ids == (candidate.asset_id,)


# =========================================================
# Deterministic candidate ordering
# =========================================================


def test_resolver_sorts_candidate_ids(
    resolver,
    certificate_factory,
):
    """Return candidate identifiers in deterministic order."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA1_NAMESPACE, "AA" * 20),))

    candidates = [
        certificate_factory(((X509_FINGERPRINT_SHA1_NAMESPACE, "AA" * 20),))
        for _ in range(3)
    ]

    result = resolver.resolve(discovered, candidates)

    expected_ids = tuple(
        sorted(
            (candidate.asset_id for candidate in candidates),
            key=str,
        )
    )

    assert result.status == IdentityResolutionStatus.POSSIBLE_MATCH
    assert result.candidate_asset_ids == expected_ids
