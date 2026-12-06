import pytest

import boltons.mathutils
from boltons.mathutils import clamp, Bits


# --- clamp: documented examples -------------------------------------------

def test_clamp_value_inside_range_is_returned_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_inside_range_keeps_float_type():
    assert isinstance(clamp(1.0, 0, 5), float)


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_below_lower_returns_int_lower_type():
    assert isinstance(clamp(-1.0, 0, 5), int)


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_only_upper_given_clamps_large_value():
    assert clamp(123, upper=5) == 5


# --- clamp: defaults and partial bounds -----------------------------------

def test_clamp_without_bounds_returns_value_unchanged_positive():
    assert clamp(7) == 7


def test_clamp_without_bounds_returns_value_unchanged_negative():
    assert clamp(-7) == -7


def test_clamp_only_lower_given_clamps_small_value():
    assert clamp(-5, lower=0) == 0


def test_clamp_only_lower_given_leaves_large_value_unchanged():
    assert clamp(500, lower=0) == 500


def test_clamp_only_upper_given_leaves_small_value_unchanged():
    assert clamp(-500, upper=5) == -500


# --- clamp: boundaries ----------------------------------------------------

def test_clamp_value_equal_to_lower_is_unchanged():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_is_unchanged():
    assert clamp(5, 0, 5) == 5


def test_clamp_negative_infinity_returns_lower():
    assert clamp(float("-inf"), 0, 5) == 0


def test_clamp_positive_infinity_returns_upper():
    assert clamp(float("inf"), 0, 5) == 5


# --- clamp: mixed numeric types -------------------------------------------

def test_clamp_int_value_with_float_bounds_inside_range():
    assert clamp(2, 0.5, 3.5) == 2


def test_clamp_int_value_with_float_bounds_above_range_returns_upper():
    assert clamp(10, 0.5, 3.5) == 3.5


def test_clamp_float_value_with_int_bounds_below_range_returns_lower():
    assert clamp(-0.25, 0, 5) == 0


# --- clamp: result always lies within [lower, upper] ----------------------

@pytest.mark.parametrize(
    "x, lower, upper, expected",
    [
        (-100, 0, 10, 0),
        (0, 0, 10, 0),
        (4, 0, 10, 4),
        (10, 0, 10, 10),
        (100, 0, 10, 10),
        (-2.5, -1, 1, -1),
        (0.5, -1, 1, 0.5),
        (2.5, -1, 1, 1),
    ],
)
def test_clamp_result_is_between_lower_and_upper(x, lower, upper, expected):
    result = clamp(x, lower, upper)
    assert result == expected
    assert lower <= result <= upper


# --- module surface -------------------------------------------------------

def test_module_exposes_clamp_function():
    assert boltons.mathutils.clamp is clamp


def test_module_exposes_bits_class():
    assert boltons.mathutils.Bits is Bits


def test_bits_is_a_class():
    assert isinstance(Bits, type)
