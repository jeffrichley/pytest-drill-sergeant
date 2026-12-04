"""Near-misses: a loop over a literal written in place with exactly one element runs
once, so it can't run zero times and hides no later value. Modelled on pandas
`test_logical_ops.py`. The same loop over two elements, a starred item, or a name
bound to a one-element literal still is flagged (see `test_bad_one_element_near_misses`).
Analysed, never run."""

import pytest

pytestmark = pytest.mark.unit


def test_one_nan(left):
    for value in [float("nan")]:
        assert left & value == 0


def test_one_tuple_item(left):
    for value in (1,):
        assert left & value == 0


def test_one_set_item(left):
    for value in {1}:
        assert left & value == 0
