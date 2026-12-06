import math

import pytest

from boltons.mathutils import Bits, ceil, clamp, floor

VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# clamp

def test_clamp_value_within_range_is_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_only_upper_given_clamps_large_value():
    assert clamp(123, upper=5) == 5


def test_clamp_only_upper_given_leaves_small_value_unchanged():
    assert clamp(-123, upper=5) == -123


def test_clamp_only_lower_given_clamps_small_value():
    assert clamp(-7, lower=0) == 0


def test_clamp_only_lower_given_leaves_large_value_unchanged():
    assert clamp(10**9, lower=0) == 10**9


def test_clamp_defaults_leave_any_finite_value_unchanged():
    assert clamp(42) == 42
    assert clamp(-3.5) == -3.5


def test_clamp_defaults_leave_infinity_unchanged():
    assert clamp(float('inf')) == float('inf')
    assert clamp(float('-inf')) == float('-inf')


@pytest.mark.parametrize("x, expected", [
    (0, 0),
    (5, 5),
    (2.5, 2.5),
])
def test_clamp_boundary_values_inside_range(x, expected):
    assert clamp(x, 0, 5) == expected


def test_clamp_value_equal_to_lower_returns_lower():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_returns_upper():
    assert clamp(5, 0, 5) == 5


def test_clamp_mixed_int_and_float_bounds():
    assert clamp(-0.5, 0.0, 5) == 0.0
    assert clamp(7, 0.5, 5.5) == 5.5


def test_clamp_float_value_with_int_bounds_within_range():
    assert clamp(2.75, 1, 3) == 2.75


def test_clamp_negative_range():
    assert clamp(-10, -5, -1) == -5
    assert clamp(0, -5, -1) == -1
    assert clamp(-3, -5, -1) == -3


# ceil

def test_ceil_with_options_example_rounds_up_to_next_option():
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_exact_option_value_returned():
    assert ceil(4, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_value_below_smallest_option_returns_smallest():
    assert ceil(0, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_value_equal_to_largest_option_returns_largest():
    assert ceil(50, options=VALID_CABLE_CSA) == 50


def test_ceil_with_options_value_just_above_option_returns_next_option():
    assert ceil(4.0001, options=VALID_CABLE_CSA) == 6


def test_ceil_with_options_float_option_exact_match():
    assert ceil(2.5, options=VALID_CABLE_CSA) == 2.5


def test_ceil_with_options_unsorted_options_still_returns_smallest_candidate():
    assert ceil(3.5, options=[50, 4, 1.5, 25]) == 4


def test_ceil_with_options_accepts_tuple():
    assert ceil(3.5, options=tuple(VALID_CABLE_CSA)) == 4


def test_ceil_without_options_returns_ceiling():
    assert ceil(3.2) == math.ceil(3.2) == 4


def test_ceil_without_options_integer_unchanged():
    assert ceil(7) == 7


# floor

def test_floor_with_options_example_rounds_down_to_previous_option():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_exact_option_value_returned():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_value_above_largest_option_returns_largest():
    assert floor(100, options=VALID_CABLE_CSA) == 50


def test_floor_with_options_value_equal_to_smallest_option_returns_smallest():
    assert floor(1.5, options=VALID_CABLE_CSA) == 1.5


def test_floor_with_options_value_just_below_option_returns_previous_option():
    assert floor(3.9999, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_integer_option_exact_match():
    assert floor(4, options=VALID_CABLE_CSA) == 4


def test_floor_with_options_unsorted_options_still_returns_largest_candidate():
    assert floor(3.5, options=[50, 1.5, 25, 2.5]) == 2.5


def test_floor_with_options_accepts_tuple():
    assert floor(3.5, options=tuple(VALID_CABLE_CSA)) == 2.5


def test_floor_without_options_returns_floor():
    assert floor(3.7) == math.floor(3.7) == 3


def test_floor_without_options_integer_unchanged():
    assert floor(7) == 7


# Bits

def test_bits_is_a_class():
    assert isinstance(Bits, type)
