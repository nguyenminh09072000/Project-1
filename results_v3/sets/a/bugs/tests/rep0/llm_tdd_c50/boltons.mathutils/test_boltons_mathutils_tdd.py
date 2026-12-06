import math
from fractions import Fraction

import pytest

from boltons.mathutils import clamp, ceil, floor


VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_returned_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_below_lower_returns_lower():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_only_upper_given_clamps_large_value():
    assert clamp(123, upper=5) == 5


def test_clamp_only_upper_given_leaves_small_value_unchanged():
    assert clamp(-123, upper=5) == -123


def test_clamp_only_lower_given_clamps_small_value():
    assert clamp(-7, lower=-2) == -2


def test_clamp_only_lower_given_leaves_large_value_unchanged():
    assert clamp(10, lower=-2) == 10


def test_clamp_no_bounds_returns_finite_value_unchanged():
    assert clamp(7) == 7
    assert clamp(-3.5) == -3.5


def test_clamp_no_bounds_returns_infinity_unchanged():
    assert clamp(float("inf")) == float("inf")
    assert clamp(float("-inf")) == float("-inf")


def test_clamp_value_equal_to_lower_returns_lower():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_returns_upper():
    assert clamp(5, 0, 5) == 5


def test_clamp_value_equal_to_both_bounds_when_bounds_equal():
    assert clamp(3, 4, 4) == 4


def test_clamp_mixed_int_and_float_bounds_upper_selected():
    assert clamp(3, 0.5, 2.5) == 2.5


def test_clamp_mixed_int_and_float_value_within_range():
    assert clamp(1.25, 1, 2) == 1.25


def test_clamp_fraction_value_mixed_with_int_bounds():
    assert clamp(Fraction(7, 2), 0, 3) == 3
    assert clamp(Fraction(1, 2), 0, 3) == Fraction(1, 2)


def test_clamp_result_is_between_lower_and_upper_for_sample_values():
    lower, upper = -2.5, 4
    for x in [-100, -3, -2.5, -2, 0, 1.5, 4, 4.5, 100]:
        result = clamp(x, lower, upper)
        assert lower <= result <= upper


def test_clamp_result_equals_x_when_x_within_bounds_for_sample_values():
    lower, upper = -2.5, 4
    for x in [-2.5, -2, 0, 1.5, 4]:
        assert clamp(x, lower, upper) == x


# ---------------------------------------------------------------------------
# floor / ceil with options (documented examples only)
# ---------------------------------------------------------------------------

def test_floor_with_options_returns_largest_option_at_or_below_x():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_returns_x_when_x_is_an_option():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5


def test_ceil_with_options_returns_smallest_option_at_or_above_x():
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_returns_int_option_equal_to_x():
    result = ceil(4, options=VALID_CABLE_CSA)
    assert result == 4
    assert type(result) is int
