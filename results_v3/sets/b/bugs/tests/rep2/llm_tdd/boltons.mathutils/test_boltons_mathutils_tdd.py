import math

import pytest

from boltons.mathutils import Bits, ceil, clamp, floor

VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_within_range_is_returned_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_upper_only_keyword_clamps_large_value():
    assert clamp(123, upper=5) == 5


def test_clamp_value_equal_to_lower_boundary_is_returned():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_boundary_is_returned():
    assert clamp(5, 0, 5) == 5


def test_clamp_value_equal_to_lower_float_boundary():
    assert clamp(0.0, 0, 5) == 0


def test_clamp_value_equal_to_upper_float_boundary():
    assert clamp(5.0, 0, 5) == 5


def test_clamp_lower_keyword_only_clamps_small_value():
    assert clamp(-10, lower=0) == 0


def test_clamp_lower_keyword_only_leaves_large_value_unchanged():
    assert clamp(10, lower=0) == 10


def test_clamp_no_bounds_returns_value_unchanged():
    assert clamp(42) == 42


def test_clamp_no_bounds_returns_negative_value_unchanged():
    assert clamp(-42.5) == -42.5


def test_clamp_mixed_int_and_float_types():
    assert clamp(7, 0.5, 5.5) == 5.5
    assert clamp(0, 0.5, 5.5) == 0.5
    assert clamp(3, 0.5, 5.5) == 3


def test_clamp_negative_range():
    assert clamp(-5, -3, -1) == -3
    assert clamp(-2, -3, -1) == -2
    assert clamp(0, -3, -1) == -1


def test_clamp_result_is_between_lower_and_upper_for_sample_values():
    lower, upper = -2, 2
    for x in [-100, -3, -2, -1, 0, 1, 2, 3, 100]:
        result = clamp(x, lower, upper)
        assert lower <= result <= upper


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------

def test_ceil_with_options_returns_smallest_option_not_less_than_x():
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_returns_value_when_exactly_an_option():
    assert ceil(4, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_float_exactly_an_option():
    assert ceil(2.5, options=VALID_CABLE_CSA) == 2.5


def test_ceil_with_options_between_first_two_options():
    assert ceil(1.0, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_just_above_an_option_picks_next_option():
    assert ceil(4.1, options=VALID_CABLE_CSA) == 6


def test_ceil_with_options_iterable_not_list():
    assert ceil(3.5, options=tuple(VALID_CABLE_CSA)) == 4


def test_ceil_with_options_unsorted_iterable_still_returns_smallest_candidate():
    assert ceil(3.5, options=[50, 4, 1.5, 25]) == 4


def test_ceil_without_options_returns_ceiling_of_float():
    assert ceil(3.5) == 4


def test_ceil_without_options_integer_is_unchanged():
    assert ceil(4) == 4


def test_ceil_without_options_negative_float():
    assert ceil(-3.5) == -3


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_with_options_returns_largest_option_not_greater_than_x():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_returns_value_when_exactly_an_option():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_integer_exactly_an_option():
    assert floor(4, options=VALID_CABLE_CSA) == 4


def test_floor_with_options_just_below_an_option_picks_previous_option():
    assert floor(3.9, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_iterable_not_list():
    assert floor(3.5, options=tuple(VALID_CABLE_CSA)) == 2.5


def test_floor_with_options_unsorted_iterable_still_returns_largest_candidate():
    assert floor(3.5, options=[50, 4, 1.5, 25]) == 1.5


def test_floor_without_options_returns_floor_of_float():
    assert floor(3.5) == 3


def test_floor_without_options_integer_is_unchanged():
    assert floor(4) == 4


def test_floor_without_options_negative_float():
    assert floor(-3.5) == -4


def test_floor_without_options_matches_math_floor_for_positive_float():
    assert floor(7.9) == math.floor(7.9)


# ---------------------------------------------------------------------------
# Bits
# ---------------------------------------------------------------------------

def test_bits_is_a_class():
    assert isinstance(Bits, type)
