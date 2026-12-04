"""Near-misses of the one-element literal loop that stay flagged: two elements, a
starred item (which may be empty), and a one-element literal bound to a name.
Analysed, never run."""

import pytest

pytestmark = pytest.mark.unit


def test_two_elements(left):
    for value in [1, 2]:  # expect: DS107
        assert left & value == 0


def test_starred_item(left, xs):
    for value in [*xs]:  # expect: DS107
        assert left & value == 0


def test_one_element_bound_to_a_name(left):
    values = [1]
    for value in values:  # expect: DS107
        assert left & value == 0
