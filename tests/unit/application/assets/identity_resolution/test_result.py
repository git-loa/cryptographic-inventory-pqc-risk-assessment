"""Tests for identity resolution result validation."""

from uuid import uuid4

import pytest

from pqc_inventory.application.assets.identity_resolution.result import (
    IdentityResolutionResult,
    IdentityResolutionStatus,
)

# =========================================================
# Valid resolution outcomes
# =========================================================


def test_confirmed_match_result():
    """Represent a confirmed identity match."""

    asset_id = uuid4()

    result = IdentityResolutionResult(
        status=IdentityResolutionStatus.CONFIRMED_MATCH,
        matched_asset_id=asset_id,
        matched_identifier_namespaces=("sha256",),
        reason="Certificate fingerprints match.",
    )

    assert result.matched_asset_id == asset_id
    assert result.status == IdentityResolutionStatus.CONFIRMED_MATCH


def test_possible_match_result():
    """Represent an ambiguous identity match."""

    candidate_id = uuid4()

    result = IdentityResolutionResult(
        status=IdentityResolutionStatus.POSSIBLE_MATCH,
        candidate_asset_ids=(candidate_id,),
        matched_identifier_namespaces=("sha1",),
        reason="Further investigation is required.",
    )

    assert result.candidate_asset_ids == (candidate_id,)
    assert result.matched_asset_id is None


@pytest.mark.parametrize(
    "status",
    [
        IdentityResolutionStatus.NO_MATCH,
        IdentityResolutionStatus.INSUFFICIENT_INFORMATION,
    ],
)
def test_unresolved_result_statuses(status):
    """Represent outcomes without a confirmed identity."""

    result = IdentityResolutionResult(
        status=status,
        reason="No reliable matching information is available.",
    )

    assert result.status == status
    assert result.matched_asset_id is None
    assert not result.candidate_asset_ids


def test_insufficient_information_retains_candidate_ids():
    """Retain candidates whose identities cannot be compared."""

    candidate_id = uuid4()

    result = IdentityResolutionResult(
        status=IdentityResolutionStatus.INSUFFICIENT_INFORMATION,
        candidate_asset_ids=(candidate_id,),
        reason="No comparable fingerprint is available.",
    )

    assert result.candidate_asset_ids == (candidate_id,)


# =========================================================
# Attribute validation
# =========================================================


def test_invalid_status_is_rejected():
    """Require an IdentityResolutionStatus instance."""

    with pytest.raises(TypeError, match="IdentityResolutionStatus"):
        IdentityResolutionResult(
            status="confirmed_match",
            reason="Confirmed match.",
        )


@pytest.mark.parametrize("reason", [None, 123])
def test_invalid_reason_type_is_rejected(reason):
    """Require resolution reasons to be strings."""

    with pytest.raises(TypeError, match="reason"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            reason=reason,
        )


@pytest.mark.parametrize("reason", ["", " ", "\t"])
def test_empty_reason_is_rejected(reason):
    """Require a non-empty explanation."""

    with pytest.raises(ValueError, match="reason"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            reason=reason,
        )


def test_invalid_matched_asset_id_is_rejected():
    """Require matched_asset_id to be a UUID or None."""

    with pytest.raises(TypeError, match="matched_asset_id"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            matched_asset_id="invalid",
            reason="No match.",
        )


@pytest.mark.parametrize(
    "candidate_ids",
    [[], "invalid", None],
)
def test_candidate_ids_must_be_tuples(candidate_ids):
    """Require candidate identifiers to be tuples."""

    with pytest.raises(TypeError, match="candidate_asset_ids"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            candidate_asset_ids=candidate_ids,
            reason="No match.",
        )


def test_candidate_ids_must_contain_uuids():
    """Require UUID entries in candidate identifiers."""

    with pytest.raises(TypeError, match="UUID"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            candidate_asset_ids=("invalid",),
            reason="No match.",
        )


def test_candidate_ids_must_be_unique():
    """Reject duplicate candidate identifiers."""

    candidate_id = uuid4()

    with pytest.raises(ValueError, match="must be unique"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.INSUFFICIENT_INFORMATION,
            candidate_asset_ids=(candidate_id, candidate_id),
            reason="Candidates cannot be compared.",
        )


@pytest.mark.parametrize(
    "namespaces",
    [[], "invalid", None],
)
def test_namespace_collections_must_be_tuples(namespaces):
    """Require namespace collections to be tuples."""

    with pytest.raises(TypeError, match="namespaces"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            matched_identifier_namespaces=namespaces,
            reason="No match.",
        )


def test_namespaces_must_contain_strings():
    """Require string namespace entries."""

    with pytest.raises(TypeError, match="str"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            matched_identifier_namespaces=(123,),
            reason="No match.",
        )


@pytest.mark.parametrize("namespace", ["", " ", "\t"])
def test_namespaces_cannot_be_empty(namespace):
    """Reject empty namespace names."""

    with pytest.raises(ValueError, match="cannot be empty"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            matched_identifier_namespaces=(namespace,),
            reason="No match.",
        )


def test_namespaces_must_be_unique():
    """Reject repeated namespace entries."""

    with pytest.raises(ValueError, match="must be unique"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            matched_identifier_namespaces=("sha256", "sha256"),
            reason="No match.",
        )


# =========================================================
# Status consistency
# =========================================================


def test_confirmed_match_requires_asset_id():
    """Require an asset UUID for confirmed matches."""

    with pytest.raises(ValueError, match="matched_asset_id"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.CONFIRMED_MATCH,
            matched_identifier_namespaces=("sha256",),
            reason="Confirmed match.",
        )


def test_confirmed_match_requires_matching_evidence():
    """Require matching identifier namespaces."""

    with pytest.raises(ValueError, match="identifier namespaces"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.CONFIRMED_MATCH,
            matched_asset_id=uuid4(),
            reason="Confirmed match.",
        )


def test_confirmed_match_cannot_contain_candidates():
    """Prevent unresolved candidates in a confirmed result."""

    with pytest.raises(ValueError, match="unresolved candidates"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.CONFIRMED_MATCH,
            matched_asset_id=uuid4(),
            candidate_asset_ids=(uuid4(),),
            matched_identifier_namespaces=("sha256",),
            reason="Confirmed match.",
        )


def test_confirmed_match_cannot_have_conflicting_evidence():
    """Prevent conflicting evidence in a confirmed result."""

    with pytest.raises(ValueError, match="conflicting identifiers"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.CONFIRMED_MATCH,
            matched_asset_id=uuid4(),
            matched_identifier_namespaces=("sha256",),
            conflicting_identifier_namespaces=("sha512",),
            reason="Confirmed match.",
        )


def test_possible_match_requires_candidates():
    """Require candidate assets for a possible match."""

    with pytest.raises(ValueError, match="candidate asset"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.POSSIBLE_MATCH,
            matched_identifier_namespaces=("sha256",),
            reason="Possible match.",
        )


def test_possible_match_requires_matching_evidence():
    """Require positive matching evidence."""

    with pytest.raises(ValueError, match="identifier namespaces"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.POSSIBLE_MATCH,
            candidate_asset_ids=(uuid4(),),
            reason="Possible match.",
        )


def test_possible_match_cannot_have_confirmed_asset():
    """Prevent confirmed identity and possible candidates together."""

    with pytest.raises(ValueError, match="confirmed matched_asset_id"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.POSSIBLE_MATCH,
            matched_asset_id=uuid4(),
            candidate_asset_ids=(uuid4(),),
            matched_identifier_namespaces=("sha256",),
            reason="Possible match.",
        )


def test_no_match_cannot_contain_candidates():
    """Prevent unresolved candidates from being classified as no match."""

    with pytest.raises(ValueError, match="candidate assets"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.NO_MATCH,
            candidate_asset_ids=(uuid4(),),
            reason="No match.",
        )


def test_insufficient_information_cannot_contain_matching_evidence():
    """Prevent matching evidence in an insufficient-information result."""

    with pytest.raises(ValueError, match="matched or conflicting"):
        IdentityResolutionResult(
            status=IdentityResolutionStatus.INSUFFICIENT_INFORMATION,
            matched_identifier_namespaces=("sha256",),
            reason="Insufficient information.",
        )


def test_namespace_can_be_matched_and_conflicting_across_candidates():
    """Allow aggregate evidence to overlap across different candidates."""

    result = IdentityResolutionResult(
        status=IdentityResolutionStatus.POSSIBLE_MATCH,
        candidate_asset_ids=(uuid4(),),
        matched_identifier_namespaces=("sha256",),
        conflicting_identifier_namespaces=("sha256",),
        reason="Different candidates provide contradictory evidence.",
    )

    assert result.matched_identifier_namespaces == ("sha256",)
    assert result.conflicting_identifier_namespaces == ("sha256",)


# =========================================================
# Immutability
# =========================================================


def test_result_is_immutable():
    """Prevent modification of a resolution result."""

    result = IdentityResolutionResult(
        status=IdentityResolutionStatus.NO_MATCH,
        reason="No existing asset matches.",
    )

    with pytest.raises(AttributeError):
        result.status = IdentityResolutionStatus.CONFIRMED_MATCH
