import math
from fractions import Fraction

import pytest

from boltons.mathutils import Bits, ceil, clamp, floor

CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_is_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_upper_only_keyword_limits_value():
    assert clamp(123, upper=5) == 5


def test_clamp_upper_only_keyword_leaves_small_value_unchanged():
    assert clamp(-7, upper=5) == -7


def test_clamp_lower_only_keyword_limits_value():
    assert clamp(-10, lower=0) == 0


def test_clamp_lower_only_keyword_leaves_large_value_unchanged():
    assert clamp(10, lower=0) == 10


def test_clamp_no_bounds_returns_finite_value_unchanged():
    assert clamp(42) == 42
    assert clamp(-3.5) == -3.5


def test_clamp_value_equal_to_lower_is_returned():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_is_returned():
    assert clamp(5, 0, 5) == 5


def test_clamp_result_is_within_bounds_for_many_values():
    lower, upper = -2.5, 7
    for x in [-100, -2.5, -2.4, 0, 3.3, 7, 7.0001, 1e9]:
        result = clamp(x, lower, upper)
        assert lower <= result <= upper


def test_clamp_mixes_int_and_float_bounds_and_value():
    assert clamp(2, 0.5, 3.5) == 2
    assert clamp(0, 0.5, 3.5) == 0.5
    assert clamp(4.0, 0.5, 3) == 3


def test_clamp_accepts_fraction_values():
    assert clamp(Fraction(1, 2), 0, 1) == Fraction(1, 2)
    assert clamp(Fraction(3, 2), 0, 1) == 1
    assert clamp(Fraction(-1, 2), 0, 1) == 0


def test_clamp_very_large_finite_value_with_default_bounds():
    big = 10 ** 300
    assert clamp(big) == big
    assert clamp(-big) == -big


def test_clamp_infinite_value_is_limited_by_bounds():
    assert clamp(float("inf"), 0, 5) == 5
    assert clamp(float("-inf"), 0, 5) == 0


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------

def test_ceil_without_options_returns_ceiling():
    assert ceil(3.5) == 4


def test_ceil_without_options_negative_value():
    assert ceil(-3.5) == -3


def test_ceil_without_options_integer_value_unchanged():
    assert ceil(4) == 4


def test_ceil_with_options_returns_smallest_option_at_or_above_x():
    assert ceil(3.5, options=CABLE_CSA) == 4


def test_ceil_with_options_returns_value_when_exactly_an_option():
    assert ceil(4, options=CABLE_CSA) == 4


def test_ceil_with_options_float_option_equal_to_x():
    assert ceil(2.5, options=CABLE_CSA) == 2.5


def test_ceil_with_options_value_below_smallest_option():
    assert ceil(0, options=CABLE_CSA) == 1.5


def test_ceil_with_options_value_just_above_option_picks_next_option():
    assert ceil(2.6, options=CABLE_CSA) == 4


def test_ceil_with_options_unordered_iterable():
    assert ceil(3.5, options=[50, 4, 1.5, 25]) == 4


def test_ceil_with_options_accepts_tuple():
    assert ceil(3.5, options=tuple(CABLE_CSA)) == 4


def test_ceil_with_options_result_is_member_of_options():
    for x in [0, 1.5, 3.5, 7, 20, 49.9]:
        result = ceil(x, options=CABLE_CSA)
        assert result in CABLE_CSA
        assert result >= x


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_without_options_returns_floor():
    assert floor(3.5) == 3


def test_floor_without_options_negative_value():
    assert floor(-3.5) == -4


def test_floor_without_options_integer_value_unchanged():
    assert floor(4) == 4


def test_floor_with_options_returns_largest_option_at_or_below_x():
    assert floor(3.5, options=CABLE_CSA) == 2.5


def test_floor_with_options_returns_value_when_exactly_an_option():
    assert floor(2.5, options=CABLE_CSA) == 2.5


def test_floor_with_options_integer_option_equal_to_x():
    assert floor(4, options=CABLE_CSA) == 4


def test_floor_with_options_just_below_option_picks_previous_option():
    assert floor(3.9, options=CABLE_CSA) == 2.5


def test_floor_with_options_unordered_iterable():
    assert floor(3.5, options=[50, 4, 1.5, 2.5]) == 2.5


def test_floor_with_options_accepts_tuple():
    assert floor(3.5, options=tuple(CABLE_CSA)) == 2.5


def test_floor_with_options_result_is_member_of_options():
    for x in [1.5, 3.5, 7, 20, 49.9]:
        result = floor(x, options=CABLE_CSA)
        assert result in CABLE_CSA
        assert result <= x


# ---------------------------------------------------------------------------
# Bits
# ---------------------------------------------------------------------------

def test_bits_is_a_class():
    assert isinstance(Bits, type)
