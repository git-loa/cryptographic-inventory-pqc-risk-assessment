"""Tests for relationship compatibility rule definitions."""

import pytest

from pqc_inventory.domain.assets.enums import RelationshipType
from pqc_inventory.domain.assets.relationship_rules import (
    _RELATIONSHIP_RULES,
    _RelationshipRule,
)

# =========================================================
# Rule completeness
# =========================================================


def test_relationship_rules_cover_all_relationship_types():
    """Define a compatibility rule for every relationship type."""

    assert set(_RELATIONSHIP_RULES) == set(RelationshipType)


# =========================================================
# Rule immutability
# =========================================================


def test_relationship_rules_use_immutable_values():
    """Store compatibility definitions using immutable collections."""

    for rule in _RELATIONSHIP_RULES.values():
        assert isinstance(rule, _RelationshipRule)
        assert isinstance(rule.source_types, frozenset)
        assert isinstance(rule.target_types, frozenset)


def test_relationship_rules_mapping_is_immutable():
    """Prevent modification of the compatibility mapping."""

    with pytest.raises(TypeError):
        _RELATIONSHIP_RULES[RelationshipType.USES] = _RELATIONSHIP_RULES[
            RelationshipType.HOSTS
        ]
