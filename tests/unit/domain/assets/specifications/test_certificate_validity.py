"""Tests for certificate validity periods."""

from dataclasses import FrozenInstanceError
from datetime import datetime, timezone

import pytest

from pqc_inventory.domain.assets.specifications import CertificateValidity


def test_create_certificate_validity():
    """Create a valid certificate validity period."""

    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2027, 1, 1, tzinfo=timezone.utc)

    validity = CertificateValidity(
        not_before=start,
        not_after=end,
    )

    assert validity.not_before == start
    assert validity.not_after == end


def test_certificate_validity_allows_unknown_dates():
    """Allow unavailable certificate validity dates."""

    validity = CertificateValidity()

    assert validity.not_before is None
    assert validity.not_after is None


@pytest.mark.parametrize(
    ("not_before", "not_after"),
    [
        (datetime(2026, 1, 1, tzinfo=timezone.utc), None),
        (None, datetime(2027, 1, 1, tzinfo=timezone.utc)),
    ],
)
def test_certificate_validity_allows_one_known_date(
    not_before,
    not_after,
):
    """Allow partially available validity information."""

    validity = CertificateValidity(
        not_before=not_before,
        not_after=not_after,
    )

    assert validity.not_before == not_before
    assert validity.not_after == not_after


@pytest.mark.parametrize("field_name", ["not_before", "not_after"])
def test_certificate_validity_rejects_naive_datetime(field_name):
    """Require timezone-aware validity timestamps."""

    with pytest.raises(ValueError, match="timezone-aware"):
        CertificateValidity(**{field_name: datetime(2026, 1, 1)})


@pytest.mark.parametrize("field_name", ["not_before", "not_after"])
@pytest.mark.parametrize("invalid_value", ["2026-01-01", 123, True])
def test_certificate_validity_rejects_invalid_datetime_type(
    field_name,
    invalid_value,
):
    """Require datetime objects for validity timestamps."""

    with pytest.raises(TypeError, match="datetime"):
        CertificateValidity(**{field_name: invalid_value})


def test_certificate_validity_rejects_reversed_dates():
    """Reject validity periods whose end precedes their start."""

    start = datetime(2027, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 1, 1, tzinfo=timezone.utc)

    with pytest.raises(ValueError, match="not_before"):
        CertificateValidity(
            not_before=start,
            not_after=end,
        )


def test_certificate_validity_allows_equal_dates():
    """Allow validity periods with identical boundary timestamps."""

    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)

    validity = CertificateValidity(
        not_before=timestamp,
        not_after=timestamp,
    )

    assert validity.not_before == timestamp
    assert validity.not_after == timestamp


@pytest.mark.parametrize("field_name", ["not_before", "not_after"])
def test_certificate_validity_is_immutable(field_name):
    """Prevent modification of certificate validity dates."""

    validity = CertificateValidity()

    with pytest.raises(FrozenInstanceError):
        setattr(
            validity,
            field_name,
            datetime(2026, 1, 1, tzinfo=timezone.utc),
        )
