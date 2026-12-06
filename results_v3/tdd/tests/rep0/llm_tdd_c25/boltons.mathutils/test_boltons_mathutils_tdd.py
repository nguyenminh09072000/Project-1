import inspect

import pytest

import boltons.mathutils
from boltons.mathutils import Bits, ceil, clamp, floor


VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_returned_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_only_upper_given_value_above_upper_returns_upper():
    assert clamp(123, upper=5) == 5


def test_clamp_only_upper_given_value_below_upper_unchanged():
    assert clamp(3, upper=5) == 3


def test_clamp_only_lower_given_value_below_lower_returns_lower():
    assert clamp(-7, lower=-3) == -3


def test_clamp_only_lower_given_value_above_lower_unchanged():
    assert clamp(10, lower=0) == 10


def test_clamp_no_bounds_returns_value_unchanged():
    assert clamp(42) == 42
    assert clamp(-42.5) == -42.5


def test_clamp_value_equal_to_lower_boundary_returns_lower():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_boundary_returns_upper():
    assert clamp(5, 0, 5) == 5


def test_clamp_value_at_both_ends_of_range_unchanged():
    assert clamp(0, 0, 5) == 0
    assert clamp(5, 0, 5) == 5


def test_clamp_mixed_int_and_float_types():
    assert clamp(2.5, 1, 3) == 2.5
    assert clamp(0.5, 1, 3) == 1
    assert clamp(3.5, 1, 3) == 3


def test_clamp_result_is_within_bounds_for_several_values():
    lower, upper = -2, 7
    for x in [-100, -2, -1.5, 0, 6.9, 7, 8, 1000]:
        result = clamp(x, lower, upper)
        assert lower <= result <= upper


def test_clamp_negative_range():
    assert clamp(-10, -5, -1) == -5
    assert clamp(-3, -5, -1) == -3
    assert clamp(0, -5, -1) == -1


# ---------------------------------------------------------------------------
# ceil / floor with options
#
# The docstrings of ceil and floor are internally inconsistent in their
# prose, so only the concrete examples from the documentation are tested
# here (floor(3.5) -> 2.5, ceil(3.5) -> 4, and the exact-match cases).
# ---------------------------------------------------------------------------

def test_floor_with_options_returns_example_value():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5


def test_ceil_with_options_returns_example_value():
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4


def test_floor_with_options_exact_match_returns_same_value():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5


def test_ceil_with_options_exact_match_returns_same_value():
    assert ceil(4, options=VALID_CABLE_CSA) == 4


def test_floor_with_options_result_is_member_of_options():
    result = floor(7.2, options=VALID_CABLE_CSA)
    assert result in VALID_CABLE_CSA


def test_ceil_with_options_result_is_member_of_options():
    result = ceil(7.2, options=VALID_CABLE_CSA)
    assert result in VALID_CABLE_CSA


def test_floor_with_options_accepts_tuple():
    assert floor(3.5, options=(1.5, 2.5, 4)) == 2.5


def test_ceil_with_options_accepts_tuple():
    assert ceil(3.5, options=(1.5, 2.5, 4)) == 4


def test_floor_with_options_accepts_generator():
    options = (opt for opt in [1.5, 2.5, 4, 6])
    assert floor(5, options=options) == 4


def test_ceil_with_options_accepts_generator():
    options = (opt for opt in [1.5, 2.5, 4, 6])
    assert ceil(5, options=options) == 6


# ---------------------------------------------------------------------------
# Bits
# ---------------------------------------------------------------------------

def test_bits_is_a_class():
    assert inspect.isclass(Bits)


def test_module_exposes_public_names():
    for name in ("clamp", "ceil", "floor", "Bits"):
        assert hasattr(boltons.mathutils, name)
