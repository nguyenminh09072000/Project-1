import pytest

from boltons.mathutils import clamp, Bits


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_within_range_is_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_within_range_keeps_float_repr():
    assert repr(clamp(1.0, 0, 5)) == "1.0"


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_below_lower_returns_lower_as_int_repr():
    assert repr(clamp(-1.0, 0, 5)) == "0"


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_value_above_upper_returns_upper_as_int_repr():
    assert repr(clamp(101.0, 0, 5)) == "5"


def test_clamp_upper_keyword_only_clamps_large_value():
    assert clamp(123, upper=5) == 5


def test_clamp_upper_keyword_only_clamps_large_value_repr():
    assert repr(clamp(123, upper=5)) == "5"


def test_clamp_upper_keyword_only_leaves_small_value_unchanged():
    assert clamp(-7, upper=5) == -7


def test_clamp_lower_keyword_only_clamps_small_value():
    assert clamp(-10, lower=-5) == -5


def test_clamp_lower_keyword_only_leaves_large_value_unchanged():
    assert clamp(100, lower=-5) == 100


def test_clamp_value_equal_to_lower_returns_lower():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_returns_upper():
    assert clamp(5, 0, 5) == 5


def test_clamp_value_equal_to_lower_float_returns_value():
    assert clamp(0.0, 0, 5) == 0.0


def test_clamp_mixed_int_float_within_range():
    assert clamp(2.5, 1, 3) == 2.5


def test_clamp_mixed_int_float_bounds_float_value_clamped_to_int_upper():
    assert clamp(3.7, 1, 3) == 3


def test_clamp_mixed_float_bounds_int_value_clamped_to_float_lower():
    assert clamp(-4, 0.5, 2.5) == 0.5


def test_clamp_default_bounds_returns_finite_value_unchanged():
    assert clamp(-1e300) == -1e300
    assert clamp(1e300) == 1e300


def test_clamp_default_bounds_returns_zero_unchanged():
    assert clamp(0) == 0


def test_clamp_default_lower_is_negative_infinity_for_negative_infinity():
    assert clamp(float("-inf")) == float("-inf")


def test_clamp_default_upper_is_positive_infinity_for_positive_infinity():
    assert clamp(float("inf")) == float("inf")


def test_clamp_positive_infinity_clamped_to_upper():
    assert clamp(float("inf"), upper=10) == 10


def test_clamp_negative_infinity_clamped_to_lower():
    assert clamp(float("-inf"), lower=-10) == -10


def test_clamp_result_between_lower_and_upper_for_sampled_values():
    lower, upper = -3, 4
    for x in range(-20, 21):
        result = clamp(x, lower, upper)
        assert lower <= result <= upper


def test_clamp_result_equals_input_when_inside_range_for_sampled_values():
    lower, upper = -3, 4
    for x in range(-3, 5):
        assert clamp(x, lower, upper) == x


# ---------------------------------------------------------------------------
# Bits
# ---------------------------------------------------------------------------
# The documentation for Bits only provides a class docstring and does not
# state any constructor or method signatures, so no behavioural tests are
# derived for it beyond its existence as a class.

def test_bits_is_a_class():
    assert isinstance(Bits, type)
