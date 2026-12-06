import re

import pytest

from boltons.mathutils import Bits, ceil, clamp, floor

VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_inside_range_returns_value_unchanged():
    result = clamp(1.0, 0, 5)
    assert result == 1.0
    assert isinstance(result, float)


def test_clamp_below_lower_returns_lower_bound():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert isinstance(result, int)


def test_clamp_above_upper_returns_upper_bound():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert isinstance(result, int)


def test_clamp_value_equal_to_lower_bound_returns_lower():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound_returns_upper():
    assert clamp(5, 0, 5) == 5


def test_clamp_default_bounds_are_unbounded():
    assert clamp(-12345) == -12345
    assert clamp(12345) == 12345
    assert clamp(0.5) == 0.5


def test_clamp_only_lower_bound_given():
    assert clamp(-3, lower=-2) == -2
    assert clamp(7, lower=-2) == 7


def test_clamp_only_upper_bound_given():
    assert clamp(123, upper=5) == 5
    assert clamp(-123, upper=5) == -123


def test_clamp_equal_bounds_are_allowed():
    assert clamp(7, 3, 3) == 3
    assert clamp(3, 3, 3) == 3


def test_clamp_upper_below_lower_raises_value_error():
    with pytest.raises(ValueError, match=re.escape("expected upper bound (0) >= lower bound (5)")):
        clamp(1, 5, 0)


def test_clamp_upper_below_lower_checked_even_when_value_in_range():
    with pytest.raises(ValueError, match=re.escape("expected upper bound (4) >= lower bound (5)")):
        clamp(100, 5, 4)


def test_clamp_mixed_int_and_float_returns_bound_type():
    result = clamp(2.5, 1, 2)
    assert result == 2
    assert isinstance(result, int)


def test_clamp_upper_negative_infinity_returns_negative_infinity():
    assert clamp(1, upper=float('-inf')) == float('-inf')


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------

def test_ceil_without_options_returns_math_ceiling():
    assert ceil(3.2) == 4
    assert ceil(-3.2) == -3
    assert ceil(4) == 4
    assert ceil(0) == 0
    assert isinstance(ceil(3.2), int)


def test_ceil_without_options_non_numeric_raises_type_error():
    with pytest.raises(TypeError):
        ceil('a')


def test_ceil_with_options_returns_smallest_option_at_or_above_value():
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4
    assert ceil(0.5, options=VALID_CABLE_CSA) == 1.5
    assert ceil(4.0001, options=VALID_CABLE_CSA) == 6
    assert ceil(-100, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_value_equal_to_option_returns_that_option():
    assert ceil(4, options=VALID_CABLE_CSA) == 4
    assert ceil(1.5, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_value_equal_to_maximum_returns_maximum():
    assert ceil(50, options=VALID_CABLE_CSA) == 50


def test_ceil_with_options_above_maximum_raises_value_error():
    with pytest.raises(ValueError, match=re.escape("no ceil options greater than or equal to: 50.1")):
        ceil(50.1, options=VALID_CABLE_CSA)


def test_ceil_with_unsorted_options_sorts_before_searching():
    assert ceil(3.5, options=[10, 1, 4]) == 4


def test_ceil_does_not_mutate_options_argument():
    opts = [3, 1, 2]
    assert ceil(0, options=opts) == 1
    assert opts == [3, 1, 2]


def test_ceil_with_empty_options_raises_value_error():
    with pytest.raises(ValueError, match=re.escape("no ceil options greater than or equal to: 1")):
        ceil(1, options=[])


def test_ceil_options_accepts_generator():
    assert ceil(2, options=(v for v in [5, 3])) == 3


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_without_options_returns_math_floor():
    assert floor(3.7) == 3
    assert floor(-3.2) == -4
    assert floor(4) == 4
    assert isinstance(floor(3.7), int)


def test_floor_without_options_non_numeric_raises_type_error():
    with pytest.raises(TypeError):
        floor('a')


def test_floor_with_options_returns_largest_option_at_or_below_value():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5
    assert floor(49.99, options=VALID_CABLE_CSA) == 35


def test_floor_with_options_value_equal_to_option_returns_that_option():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5
    assert floor(1.5, options=VALID_CABLE_CSA) == 1.5


def test_floor_with_options_above_maximum_returns_maximum():
    assert floor(1000, options=VALID_CABLE_CSA) == 50


def test_floor_with_options_below_minimum_raises_value_error():
    with pytest.raises(ValueError, match=re.escape("no floor options less than or equal to: 1.4")):
        floor(1.4, options=VALID_CABLE_CSA)


def test_floor_negative_value_below_all_options_raises_value_error():
    with pytest.raises(ValueError, match=re.escape("no floor options less than or equal to: -1")):
        floor(-1, options=[0, 1])


def test_floor_with_unsorted_options_sorts_before_searching():
    assert floor(3.5, options=[10, 1, 4]) == 1
    assert floor(4.0, options=[10, 1, 4]) == 4


def test_floor_does_not_mutate_options_argument():
    opts = [3, 1, 2]
    assert floor(10, options=opts) == 3
    assert opts == [3, 1, 2]


def test_floor_with_empty_options_raises_value_error():
    with pytest.raises(ValueError, match=re.escape("no floor options less than or equal to: 1")):
        floor(1, options=[])


# ---------------------------------------------------------------------------
# Bits: construction
# ---------------------------------------------------------------------------

def test_bits_default_is_single_zero_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_int_length_is_minimal_binary_width():
    assert Bits(1).len == 1
    assert Bits(5).len == 3
    assert Bits(255).len == 8
    assert Bits(1024).len == 11
    assert Bits(0).len == 1


def test_bits_int_explicit_length_is_used():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_int_keyword_arguments():
    b = Bits(val=5, len_=4)
    assert b.val == 5
    assert b.len == 4


def test_bits_int_too_wide_for_length_raises_value_error():
    with pytest.raises(ValueError, match="value 5 cannot be represented with 2 bits"):
        Bits(5, 2)


def test_bits_value_one_more_than_capacity_raises_value_error():
    with pytest.raises(ValueError, match="value 2 cannot be represented with 0 bits"):
        Bits(2, 0)


def test_bits_value_equal_to_power_of_two_is_accepted_current_boundary():
    # Current check is `val > 2 ** len_`, so val == 2 ** len_ is accepted.
    # Asserted as the code currently behaves.
    b = Bits(4, 2)
    assert b.val == 4
    assert b.len == 2


def test_bits_zero_with_zero_length_is_accepted():
    b = Bits(0, 0)
    assert b.val == 0
    assert b.len == 0


def test_bits_negative_int_raises_value_error():
    with pytest.raises(ValueError, match="Bits cannot represent negative values"):
        Bits(-1)


def test_bits_negative_int_with_length_raises_value_error():
    with pytest.raises(ValueError, match="Bits cannot represent negative values"):
        Bits(-1, 8)


def test_bits_bool_is_rejected_with_type_error():
    with pytest.raises(TypeError, match="initialized with bad type: bool"):
        Bits(True)


def test_bits_float_is_rejected_with_type_error():
    with pytest.raises(TypeError, match="initialized with bad type: float"):
        Bits(1.0)


def test_bits_none_is_rejected_with_type_error():
    with pytest.raises(TypeError, match="initialized with bad type: NoneType"):
        Bits(None)


def test_bits_dict_is_rejected_with_type_error():
    with pytest.raises(TypeError, match="initialized with bad type: dict"):
        Bits({})


def test_bits_from_binary_string():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_binary_string_keeps_leading_zeros():
    b = Bits('0011')
    assert b.val == 3
    assert b.len == 4


def test_bits_from_binary_string_explicit_length_overrides_string_length():
    b = Bits('101', 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_from_empty_string_is_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_from_string_with_invalid_digit_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_from_negative_string_raises_value_error():
    with pytest.raises(ValueError, match="Bits cannot represent negative values"):
        Bits('-1')


def test_bits_from_hex_string_length_is_four_bits_per_digit():
    b = Bits('0xff')
    assert b.val == 255
    assert b.len == 8

    b = Bits('0x1')
    assert b.val == 1
    assert b.len == 4

    b = Bits('0x0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_from_hex_string_explicit_length_is_used():
    b = Bits('0xff', 16)
    assert b.val == 255
    assert b.len == 16


def test_bits_from_hex_string_too_wide_for_explicit_length_raises():
    with pytest.raises(ValueError, match="value 255 cannot be represented with 4 bits"):
        Bits('0xff', 4)


def test_bits_from_bare_hex_prefix_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0x')


def test_bits_from_bytes_decodes_as_binary_string():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_bytes_decodes_as_hex_string():
    b = Bits(b'0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_non_ascii_bytes_raises_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


def test_bits_from_list_of_truthy_values():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_from_list_of_ints():
    b = Bits([1, 0, 1])
    assert b.val == 5
    assert b.len == 3


def test_bits_from_list_uses_truthiness_of_mixed_values():
    b = Bits([False, True, None, 'x'])
    assert b.val == 5
    assert b.len == 4


def test_bits_from_empty_list_is_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_from_all_zero_list_keeps_length():
    b = Bits([0, 0, 0])
    assert b.val == 0
    assert b.len == 3


def test_bits_from_list_with_explicit_length():
    b = Bits([1, 0], 4)
    assert b.val == 2
    assert b.len == 4


def test_bits_uses_slots_without_instance_dict():
    b = Bits(1)
    assert not hasattr(b, '__dict__')
    with pytest.raises(AttributeError):
        b.unexpected_attribute = 1


# ---------------------------------------------------------------------------
# Bits: indexing, slicing, len
# ---------------------------------------------------------------------------

def test_getitem_index_zero_is_most_significant_bit():
    b = Bits(5)
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True


def test_getitem_returns_bool_type():
    assert isinstance(Bits(5)[0], bool)
    assert isinstance(Bits(5)[1], bool)


def test_getitem_respects_explicit_length():
    b = Bits(1, 4)
    assert b[0] is False
    assert b[3] is True


def test_getitem_index_at_length_raises_index_error():
    with pytest.raises(IndexError) as exc:
        Bits(5)[3]
    assert exc.value.args == (3,)


def test_getitem_index_past_end_of_zero_bit_raises_index_error():
    with pytest.raises(IndexError):
        Bits(0)[1]


def test_getitem_negative_index_returns_false_current_behaviour():
    # Negative indices are not range-checked; the computed shift lands
    # outside the stored bits so the result is always False.
    # Asserted as the code currently behaves.
    assert Bits(7)[-1] is False
    assert Bits(7)[-3] is False


def test_getitem_slice_returns_bits_of_substring():
    sliced = Bits(0b1010, 4)[1:3]
    assert isinstance(sliced, Bits)
    assert sliced.val == 1
    assert sliced.len == 2
    assert sliced == Bits('01')


def test_getitem_slice_with_step():
    sliced = Bits(0b1010, 4)[::2]
    assert sliced.val == 3
    assert sliced.len == 2


def test_getitem_empty_slice_returns_zero_length_bits():
    sliced = Bits(5)[3:]
    assert sliced.val == 0
    assert sliced.len == 0


def test_getitem_full_slice_equals_original():
    assert Bits(5)[:] == Bits(5)


def test_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError) as exc:
        Bits(5)['a']
    assert exc.value.args == (str,)


def test_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError) as exc:
        Bits(5)[1.0]
    assert exc.value.args == (float,)


def test_getitem_bool_key_raises_type_error():
    with pytest.raises(TypeError) as exc:
        Bits(5)[True]
    assert exc.value.args == (bool,)


def test_len_returns_bit_length():
    assert len(Bits(5)) == 3
    assert len(Bits(0, 8)) == 8
    assert len(Bits('')) == 0


# ---------------------------------------------------------------------------
# Bits: equality and hashing
# ---------------------------------------------------------------------------

def test_eq_same_value_and_length_is_equal():
    assert Bits(5) == Bits('101')


def test_eq_same_value_different_length_is_not_equal():
    assert (Bits(5, 3) == Bits(5, 4)) is False
    assert Bits(5, 3) != Bits(5, 4)


def test_eq_different_value_is_not_equal():
    assert Bits(5) != Bits(4)


def test_eq_non_bits_returns_not_implemented():
    assert Bits(5).__eq__(5) is NotImplemented
    assert (Bits(5) == 5) is False
    assert (Bits(5) != 5) is True


def test_hash_matches_hash_of_value():
    assert hash(Bits(5)) == hash(5)


def test_hash_equal_objects_have_equal_hash():
    assert hash(Bits('101')) == hash(Bits(5))


def test_hash_usable_as_dict_key():
    assert {Bits(5): 'x'}[Bits(5)] == 'x'


# ---------------------------------------------------------------------------
# Bits: bitwise operators and shifts
# ---------------------------------------------------------------------------

def test_or_combines_bits_and_takes_max_length():
    result = Bits(0b1010, 4) | Bits(0b0101, 4)
    assert result.val == 15
    assert result.len == 4


def test_or_uses_longer_operand_length():
    result = Bits(1, 1) | Bits(0, 3)
    assert result.val == 1
    assert result.len == 3


def test_or_non_bits_returns_not_implemented():
    assert Bits(1).__or__(1) is NotImplemented
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_and_masks_bits_and_takes_max_length():
    result = Bits(0b1100, 4) & Bits(0b1010, 4)
    assert result.val == 8
    assert result.len == 4


def test_and_uses_longer_operand_length():
    result = Bits(0b1111, 4) & Bits(0b1, 1)
    assert result.val == 1
    assert result.len == 4


def test_and_non_bits_returns_not_implemented():
    assert Bits(1).__and__(1) is NotImplemented
    with pytest.raises(TypeError):
        Bits(1) & 1


def test_lshift_shifts_value_and_extends_length():
    result = Bits(0b101, 3) << 2
    assert result.val == 20
    assert result.len == 5


def test_lshift_by_zero_is_unchanged():
    result = Bits(5, 3) << 0
    assert result.val == 5
    assert result.len == 3


def test_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError, match="negative shift count"):
        Bits(5, 3) << -1


def test_rshift_shifts_value_and_reduces_length():
    result = Bits(0b1101, 4) >> 2
    assert result.val == 3
    assert result.len == 2


def test_rshift_by_zero_is_unchanged():
    result = Bits(0b101, 3) >> 0
    assert result.val == 5
    assert result.len == 3


def test_rshift_to_zero_length():
    result = Bits(1, 1) >> 1
    assert result.val == 0
    assert result.len == 0


def test_rshift_negative_count_raises_value_error():
    with pytest.raises(ValueError, match="negative shift count"):
        Bits(5, 3) >> -1


# ---------------------------------------------------------------------------
# Bits: conversions to representations
# ---------------------------------------------------------------------------

def test_as_list_returns_bools_msb_first():
    assert Bits(5).as_list() == [True, False, True]
    assert Bits(5, 5).as_list() == [False, False, True, False, True]
    assert Bits(0, 1).as_list() == [False]


def test_as_bin_returns_zero_padded_binary_string():
    assert Bits(5).as_bin() == '101'
    assert Bits(5, 8).as_bin() == '00000101'
    assert Bits(0, 1).as_bin() == '0'
    assert Bits(0b1010, 4).as_bin() == '1010'


def test_as_hex_pads_to_whole_bytes_and_is_uppercase():
    assert Bits(255).as_hex() == 'FF'
    assert Bits(5).as_hex() == '05'
    assert Bits(0, 8).as_hex() == '00'
    assert Bits(0, 1).as_hex() == '00'


def test_as_hex_partial_byte_lengths():
    assert Bits(0x1ff, 9).as_hex() == '01FF'
    assert Bits(0x0f, 12).as_hex() == '000F'
    assert Bits(0xabc, 12).as_hex() == '0ABC'
    assert Bits(0x1234, 16).as_hex() == '1234'
    assert Bits(0x1234, 17).as_hex() == '001234'


def test_as_int_returns_value():
    assert Bits(5).as_int() == 5
    assert Bits(5, 8).as_int() == 5


def test_as_bytes_single_byte():
    assert Bits(255).as_bytes() == b'\xff'
    assert Bits(5).as_bytes() == b'\x05'


def test_as_bytes_multi_byte():
    assert Bits(0x1234, 16).as_bytes() == b'\x12\x34'
    assert Bits(0x1ff, 9).as_bytes() == b'\x01\xff'
    assert Bits(0x1234, 17).as_bytes() == b'\x00\x12\x34'


def test_repr_shows_class_name_and_binary_string():
    assert repr(Bits(5)) == "Bits('101')"
    assert repr(Bits(0)) == "Bits('0')"
    assert repr(Bits(5, 8)) == "Bits('00000101')"


def test_repr_uses_subclass_name():
    class Sub(Bits):
        pass

    assert repr(Sub(5)) == "Sub('101')"


# ---------------------------------------------------------------------------
# Bits: alternate constructors
# ---------------------------------------------------------------------------

def test_from_list_builds_bits():
    b = Bits.from_list([1, 0, 1])
    assert b == Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_from_list_empty_is_zero_length():
    assert Bits.from_list([]).len == 0


def test_from_bin_string_and_bytes():
    b = Bits.from_bin('0101')
    assert b.val == 5
    assert b.len == 4

    b = Bits.from_bin(b'0101')
    assert b.val == 5
    assert b.len == 4


def test_from_bin_empty_is_zero_length():
    assert Bits.from_bin('').len == 0


def test_from_hex_without_prefix_is_treated_as_hex_digits():
    b = Bits.from_hex('ff')
    assert b.val == 255
    assert b.len == 8


def test_from_hex_with_prefix():
    b = Bits.from_hex('0xff')
    assert b.val == 255
    assert b.len == 8


def test_from_hex_bytes_input():
    b = Bits.from_hex(b'ff')
    assert b.val == 255
    assert b.len == 8


def test_from_hex_single_digit_has_four_bits():
    b = Bits.from_hex('1')
    assert b.val == 1
    assert b.len == 4


def test_from_hex_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_from_hex_prefix_only_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('0x')


def test_from_hex_invalid_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('xyz')


def test_from_int_default_length():
    b = Bits.from_int(5)
    assert b.val == 5
    assert b.len == 3
    assert Bits.from_int(0).len == 1
    assert Bits.from_int(256).len == 9


def test_from_int_explicit_length():
    b = Bits.from_int(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_from_int_negative_raises_value_error():
    with pytest.raises(ValueError, match="Bits cannot represent negative values"):
        Bits.from_int(-1)


def test_from_int_too_wide_raises_value_error():
    with pytest.raises(ValueError, match="value 5 cannot be represented with 2 bits"):
        Bits.from_int(5, 2)


def test_from_bytes_single_byte():
    b = Bits.from_bytes(b'\xff')
    assert b.val == 255
    assert b.len == 8


def test_from_bytes_multi_byte_length_is_eight_per_byte():
    b = Bits.from_bytes(b'\x01\x02')
    assert b.val == 0x0102
    assert b.len == 16


def test_from_bytes_zero_byte():
    b = Bits.from_bytes(b'\x00')
    assert b.val == 0
    assert b.len == 8
    assert b.as_bytes() == b'\x00'


def test_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')


def test_from_bytes_round_trip_preserves_leading_zero_bytes():
    data = b'\x00\x10'
    assert Bits.from_bytes(data).as_bytes() == data


def test_from_bytes_round_trip_longer_sequence():
    data = bytes(range(1, 6))
    b = Bits.from_bytes(data)
    assert b.val == 0x0102030405
    assert b.len == 40
    assert b.as_bytes() == data


def test_alternate_constructors_use_subclass():
    class Sub(Bits):
        pass

    assert type(Sub.from_int(5)) is Sub
    assert type(Sub.from_hex('ff')) is Sub
    assert type(Sub.from_bytes(b'\x01')) is Sub
    assert type(Sub.from_list([1, 0])) is Sub
    assert type(Sub.from_bin('101')) is Sub
