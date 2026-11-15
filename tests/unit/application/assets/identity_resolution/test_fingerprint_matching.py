"""Tests for certificate fingerprint matching."""

import pytest

from pqc_inventory.domain.assets.asset import Asset
from pqc_inventory.domain.assets.enums import AssetType
from pqc_inventory.domain.assets.identifiers import AssetIdentifier
from pqc_inventory.application.assets.identity_resolution.result import (
    IdentityResolutionStatus,
)
from pqc_inventory.application.assets.identifier_normalization import (
    X509_FINGERPRINT_SHA1_NAMESPACE,
    X509_FINGERPRINT_SHA256_NAMESPACE,
    X509_FINGERPRINT_SHA384_NAMESPACE,
)

# =========================================================
# Fingerprint extraction and normalization
# =========================================================


def test_equivalent_fingerprint_representations_match(
    resolver,
    certificate_factory,
):
    """Recognize equivalent normalized fingerprint representations."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    candidate = certificate_factory(
        (
            (
                X509_FINGERPRINT_SHA256_NAMESPACE,
                ":".join(["AA"] * 32),
            ),
        )
    )

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.CONFIRMED_MATCH


def test_unsupported_identifiers_are_ignored(
    resolver,
    certificate_factory,
):
    """Ignore identifiers that are not fingerprint namespaces."""

    discovered = Asset(
        asset_type=AssetType.CERTIFICATE,
        name="Discovered certificate",
        identifiers=(
            AssetIdentifier(
                namespace="dns-name",
                value="example.com",
            ),
            AssetIdentifier(
                namespace=X509_FINGERPRINT_SHA256_NAMESPACE,
                value="AA" * 32,
            ),
        ),
    )

    candidate = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.CONFIRMED_MATCH


# =========================================================
# Fingerprint consistency
# =========================================================


@pytest.mark.parametrize("position", ["discovered", "candidate"])
def test_conflicting_fingerprints_are_rejected(
    resolver,
    certificate_factory,
    position,
):
    """Reject different values for one fingerprint namespace."""

    conflicting = (
        (X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),
        (X509_FINGERPRINT_SHA256_NAMESPACE, "BB" * 32),
    )

    matching = ((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),)

    discovered = certificate_factory(
        conflicting if position == "discovered" else matching
    )

    candidate = certificate_factory(
        conflicting if position == "candidate" else matching
    )

    with pytest.raises(ValueError, match="conflicting values"):
        resolver.resolve(discovered, [candidate])


# =========================================================
# Strong fingerprint comparison
# =========================================================


def test_matching_strong_fingerprint_confirms_identity(
    resolver,
    certificate_factory,
):
    """Recognize an exact strong fingerprint match."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    candidate = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.CONFIRMED_MATCH
    assert result.matched_identifier_namespaces == (X509_FINGERPRINT_SHA256_NAMESPACE,)


def test_conflicting_strong_fingerprints_are_different(
    resolver,
    certificate_factory,
):
    """Recognize conflicting strong fingerprints."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    candidate = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "BB" * 32),))

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.NO_MATCH


def test_matching_and_conflicting_strong_fingerprints_require_review(
    resolver,
    certificate_factory,
):
    """Require review when strong fingerprint evidence conflicts."""

    discovered = certificate_factory(
        (
            (X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),
            (X509_FINGERPRINT_SHA384_NAMESPACE, "BB" * 48),
        )
    )

    candidate = certificate_factory(
        (
            (X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),
            (X509_FINGERPRINT_SHA384_NAMESPACE, "CC" * 48),
        )
    )

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.POSSIBLE_MATCH
    assert result.matched_identifier_namespaces == (X509_FINGERPRINT_SHA256_NAMESPACE,)
    assert result.conflicting_identifier_namespaces == (
        X509_FINGERPRINT_SHA384_NAMESPACE,
    )


# =========================================================
# Legacy fingerprint comparison
# =========================================================


def test_legacy_match_requires_review(
    resolver,
    certificate_factory,
):
    """Prevent a matching SHA-1 fingerprint from confirming identity."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA1_NAMESPACE, "AA" * 20),))

    candidate = certificate_factory(((X509_FINGERPRINT_SHA1_NAMESPACE, "AA" * 20),))

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.POSSIBLE_MATCH


def test_conflicting_legacy_fingerprints_are_different(
    resolver,
    certificate_factory,
):
    """Reject candidates with conflicting legacy fingerprints."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA1_NAMESPACE, "AA" * 20),))

    candidate = certificate_factory(((X509_FINGERPRINT_SHA1_NAMESPACE, "BB" * 20),))

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.NO_MATCH


def test_legacy_match_with_strong_conflict_is_different(
    resolver,
    certificate_factory,
):
    """Let conflicting strong evidence rule out a legacy match."""

    discovered = certificate_factory(
        (
            (X509_FINGERPRINT_SHA1_NAMESPACE, "AA" * 20),
            (X509_FINGERPRINT_SHA256_NAMESPACE, "BB" * 32),
        )
    )

    candidate = certificate_factory(
        (
            (X509_FINGERPRINT_SHA1_NAMESPACE, "AA" * 20),
            (X509_FINGERPRINT_SHA256_NAMESPACE, "CC" * 32),
        )
    )

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.NO_MATCH


# =========================================================
# Uncomparable fingerprints
# =========================================================


def test_different_fingerprint_namespaces_are_uncomparable(
    resolver,
    certificate_factory,
):
    """Recognize candidates without common fingerprint namespaces."""

    discovered = certificate_factory(((X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),))

    candidate = certificate_factory(((X509_FINGERPRINT_SHA384_NAMESPACE, "BB" * 48),))

    result = resolver.resolve(discovered, [candidate])

    assert result.status == IdentityResolutionStatus.INSUFFICIENT_INFORMATION
    assert result.candidate_asset_ids == (candidate.asset_id,)


# =========================================================
# Evidence aggregation
# =========================================================


def test_evidence_from_different_candidates_can_overlap(
    resolver,
    certificate_factory,
):
    """Retain matched and conflicting namespaces across candidates."""

    discovered = certificate_factory(
        (
            (X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),
            (X509_FINGERPRINT_SHA384_NAMESPACE, "BB" * 48),
        )
    )

    first = certificate_factory(
        (
            (X509_FINGERPRINT_SHA256_NAMESPACE, "AA" * 32),
            (X509_FINGERPRINT_SHA384_NAMESPACE, "CC" * 48),
        )
    )

    second = certificate_factory(
        (
            (X509_FINGERPRINT_SHA256_NAMESPACE, "DD" * 32),
            (X509_FINGERPRINT_SHA384_NAMESPACE, "BB" * 48),
        )
    )

    result = resolver.resolve(discovered, [first, second])

    assert result.status == IdentityResolutionStatus.POSSIBLE_MATCH

    assert set(result.matched_identifier_namespaces) == {
        X509_FINGERPRINT_SHA256_NAMESPACE,
        X509_FINGERPRINT_SHA384_NAMESPACE,
    }

    assert set(result.conflicting_identifier_namespaces) == {
        X509_FINGERPRINT_SHA256_NAMESPACE,
        X509_FINGERPRINT_SHA384_NAMESPACE,
    }
