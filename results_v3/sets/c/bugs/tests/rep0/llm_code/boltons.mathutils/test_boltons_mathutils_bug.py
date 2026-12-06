import re

import pytest

from boltons.mathutils import Bits, ceil, clamp, floor


class _Sub(Bits):
    """Subclass used to check class-name and type-identity behaviour."""
    pass


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_is_unchanged():
    result = clamp(1.0, 0, 5)
    assert result == 1.0
    assert type(result) is float


def test_clamp_value_below_lower_returns_lower_bound():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_value_above_upper_returns_upper_bound():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert type(result) is int


def test_clamp_only_upper_bound_given():
    assert clamp(123, upper=5) == 5
    assert clamp(-123, upper=5) == -123


def test_clamp_only_lower_bound_given():
    assert clamp(-3, lower=-1) == -1
    assert clamp(3, lower=-1) == 3


def test_clamp_default_bounds_are_effectively_unbounded():
    big = 10 ** 30
    assert clamp(big) == big
    assert clamp(-big) == -big


def test_clamp_value_equal_to_bounds_returned_as_is():
    assert clamp(0, 0, 5) == 0
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_lower_and_upper_bounds():
    assert clamp(3, 5, 5) == 5
    assert clamp(7, 5, 5) == 5
    assert clamp(5, 5, 5) == 5


def test_clamp_upper_below_lower_raises_value_error():
    with pytest.raises(ValueError, match=re.escape(
            'expected upper bound (0) >= lower bound (5)')):
        clamp(1, lower=5, upper=0)


def test_clamp_upper_below_lower_raises_even_when_x_in_range():
    with pytest.raises(ValueError):
        clamp(2.5, 3.0, 2.0)


def test_clamp_works_with_strings():
    assert clamp('b', 'a', 'f') == 'b'
    assert clamp('z', 'a', 'f') == 'f'
    assert clamp('0', 'a', 'f') == 'a'


def test_clamp_mixed_int_and_float_bounds():
    assert clamp(2, 2.5, 3.5) == 2.5
    assert clamp(4, 2.5, 3.5) == 3.5


# ---------------------------------------------------------------------------
# ceil
# NOTE: the current implementation has its options branch inverted:
#   - with options given, it returns math.ceil(x) and ignores options;
#   - with options None, it calls sorted(None) and raises TypeError.
# These tests pin the actual behaviour.
# ---------------------------------------------------------------------------

def test_ceil_without_options_raises_type_error():
    with pytest.raises(TypeError):
        ceil(3.5)


def test_ceil_explicit_none_options_raises_type_error():
    with pytest.raises(TypeError):
        ceil(3.5, options=None)


def test_ceil_with_options_returns_math_ceil_not_smallest_option():
    result = ceil(3.2, options=[1, 10, 100])
    assert result == 4
    assert type(result) is int


def test_ceil_with_options_negative_value_uses_math_ceil():
    assert ceil(-2.5, options=[1, 10]) == -2


def test_ceil_with_options_integer_value_returned():
    result = ceil(4, options=[1, 2])
    assert result == 4
    assert type(result) is int


def test_ceil_with_empty_options_list_still_uses_math_ceil():
    assert ceil(3.5, options=[]) == 4


def test_ceil_with_generator_options_uses_math_ceil():
    assert ceil(3.5, options=(v for v in [1, 2])) == 4


def test_ceil_infinity_with_options_raises_overflow_error():
    with pytest.raises(OverflowError):
        ceil(float('inf'), options=[1])


def test_ceil_nan_with_options_raises_value_error():
    with pytest.raises(ValueError):
        ceil(float('nan'), options=[1])


# ---------------------------------------------------------------------------
# floor
# NOTE: with options given, the error check is inverted: a ValueError is
# raised when some option IS <= x, and when no option is <= x the largest
# option is returned via options[-1].
# ---------------------------------------------------------------------------

VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


def test_floor_without_options_returns_int():
    result = floor(3.5)
    assert result == 3
    assert type(result) is int


def test_floor_negative_without_options():
    assert floor(-2.5) == -3


def test_floor_integer_without_options():
    assert floor(7) == 7


def test_floor_explicit_none_options_uses_math_floor():
    assert floor(3.5, options=None) == 3


def test_floor_infinity_without_options_raises_overflow_error():
    with pytest.raises(OverflowError):
        floor(float('inf'))


def test_floor_value_with_option_below_raises_value_error():
    with pytest.raises(ValueError):
        floor(3.5, options=VALID_CABLE_CSA)


def test_floor_exact_option_match_raises_value_error():
    with pytest.raises(ValueError):
        floor(2.5, options=VALID_CABLE_CSA)


def test_floor_error_message_contains_value():
    with pytest.raises(ValueError, match=re.escape(
            'no floor options less than or equal to: 5')):
        floor(5, options=[1, 2, 3])


def test_floor_value_below_all_options_returns_largest_option():
    # bisect_right gives 0, so options[-1] is returned.
    result = floor(0, options=[1, 2, 3])
    assert result == 3


def test_floor_value_below_all_options_unsorted_input_returns_max():
    assert floor(0, options=[3, 1, 2]) == 3


def test_floor_value_below_single_option_returns_that_option():
    assert floor(-1, options=[0]) == 0


def test_floor_value_equal_to_smallest_option_raises():
    with pytest.raises(ValueError):
        floor(1, options=[1, 2])


def test_floor_empty_options_raises_index_error():
    with pytest.raises(IndexError):
        floor(1, options=[])


def test_floor_options_tuple_is_accepted():
    assert floor(0, options=(5, 2)) == 5


# ---------------------------------------------------------------------------
# Bits: construction
# ---------------------------------------------------------------------------

def test_bits_slots_are_val_and_len():
    assert Bits.__slots__ == ('val', 'len')
    b = Bits(5)
    with pytest.raises(AttributeError):
        b.extra = 1


def test_bits_init_default_is_single_zero_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_init_int_length_is_bit_length():
    assert Bits(5).len == 3
    assert Bits(1).len == 1
    assert Bits(8).len == 4
    assert Bits(5).val == 5


def test_bits_init_zero_with_explicit_length():
    b = Bits(0, 4)
    assert b.val == 0
    assert b.len == 4


def test_bits_init_explicit_length_wider_than_value():
    b = Bits(1, 8)
    assert b.val == 1
    assert b.len == 8


def test_bits_init_keyword_arguments():
    b = Bits(val=5, len_=4)
    assert b.val == 5
    assert b.len == 4


def test_bits_init_negative_int_raises_value_error():
    with pytest.raises(ValueError, match='negative'):
        Bits(-1)


def test_bits_init_value_too_large_for_length_raises():
    with pytest.raises(ValueError, match=re.escape(
            'value 5 cannot be represented with 2 bits')):
        Bits(5, 2)


def test_bits_init_value_at_length_boundary_accepted():
    b = Bits(3, 2)
    assert b.val == 3
    assert b.len == 2


def test_bits_init_power_of_two_boundary_is_accepted():
    # Current check is `val > 2 ** len_`, so val == 2 ** len_ is accepted
    # even though it needs len_ + 1 bits. Pinning the actual behaviour.
    b = Bits(4, 2)
    assert b.val == 4
    assert b.len == 2


def test_bits_init_bool_raises_type_error():
    with pytest.raises(TypeError, match='bad type: bool'):
        Bits(True)


def test_bits_init_float_raises_type_error():
    with pytest.raises(TypeError, match='bad type: float'):
        Bits(3.0)


def test_bits_init_none_raises_type_error():
    with pytest.raises(TypeError, match='bad type: NoneType'):
        Bits(None)


def test_bits_init_bytearray_raises_type_error():
    with pytest.raises(TypeError, match='bad type: bytearray'):
        Bits(bytearray(b'101'))


def test_bits_init_bits_instance_raises_type_error():
    with pytest.raises(TypeError, match='bad type: Bits'):
        Bits(Bits(5))


def test_bits_init_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_init_list_of_truthy_objects():
    b = Bits(['a', '', 1])
    assert b.val == 5
    assert b.len == 3


def test_bits_init_empty_list_gives_zero_width():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_init_list_with_explicit_length_keeps_length():
    b = Bits([True, False, True], 5)
    assert b.val == 5
    assert b.len == 5


def test_bits_init_bytes_binary_string():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_binary_string():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_binary_string_keeps_leading_zeros_in_length():
    b = Bits('0001')
    assert b.val == 1
    assert b.len == 4


def test_bits_init_empty_string_gives_zero_width():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_init_binary_string_with_explicit_length():
    b = Bits('101', 6)
    assert b.val == 5
    assert b.len == 6


def test_bits_init_invalid_binary_digit_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_init_negative_binary_string_raises_value_error():
    with pytest.raises(ValueError, match='negative'):
        Bits('-1')


def test_bits_init_hex_string_width_is_four_bits_per_digit():
    b = Bits('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_init_hex_string_with_leading_zero_digit():
    b = Bits('0x0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_init_hex_string_three_digits():
    b = Bits('0x100')
    assert b.val == 256
    assert b.len == 12


def test_bits_init_hex_string_mixed_case_digits():
    b = Bits('0xabc')
    assert b.val == 0xabc
    assert b.len == 12


def test_bits_init_hex_string_explicit_length_overrides_digit_width():
    b = Bits('0x1', 8)
    assert b.val == 1
    assert b.len == 8


def test_bits_init_hex_string_too_large_for_explicit_length_raises():
    with pytest.raises(ValueError, match=re.escape(
            'value 255 cannot be represented with 4 bits')):
        Bits('0xff', 4)


def test_bits_init_hex_prefix_only_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0x')


def test_bits_init_uppercase_hex_prefix_not_recognised():
    with pytest.raises(ValueError):
        Bits('0XFF')


def test_bits_init_hex_bytes_with_prefix():
    assert Bits(b'0xff') == Bits('0xff')


def test_bits_init_non_ascii_bytes_raises_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


# ---------------------------------------------------------------------------
# Bits: indexing, length
# ---------------------------------------------------------------------------

def test_bits_getitem_returns_bools_msb_first():
    b = Bits(5)
    values = [b[0], b[1], b[2]]
    assert values == [True, False, True]
    assert all(type(v) is bool for v in values)


def test_bits_getitem_index_zero_is_most_significant():
    assert Bits('1000')[0] is True
    assert Bits('1000')[1] is False
    assert Bits('0001')[3] is True


def test_bits_getitem_index_equal_to_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits(5)[3]


def test_bits_getitem_index_beyond_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits(5)[10]


def test_bits_getitem_empty_bits_raises_index_error():
    with pytest.raises(IndexError):
        Bits('')[0]


def test_bits_getitem_negative_index_does_not_wrap():
    # The shift amount (len - k - 1) exceeds len for negative k, so the
    # selected bit is always zero for a value that fits in len bits.
    assert Bits(5)[-1] is False
    assert Bits(5)[-3] is False


def test_bits_getitem_non_int_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)['a']
    with pytest.raises(TypeError):
        Bits(5)[1.0]


def test_bits_getitem_bool_key_raises_type_error():
    # type(True) is bool, not int, so the bool key is rejected.
    with pytest.raises(TypeError):
        Bits(5)[True]


def test_bits_getitem_slice_returns_bits_instance():
    result = Bits(5)[0:2]
    assert isinstance(result, Bits)
    assert result == Bits('10')


def test_bits_getitem_slice_preserves_leading_zeros():
    result = Bits(1, 4)[0:2]
    assert result.len == 2
    assert result.val == 0


def test_bits_getitem_slice_with_step():
    # as_bin(6) with len 3 is '110'; reversed is '011'.
    result = Bits(6)[::-1]
    assert result == Bits(3, 3)
    assert result.len == 3


def test_bits_getitem_empty_slice_gives_zero_width():
    result = Bits(5)[3:]
    assert result.len == 0
    assert result.val == 0


def test_bits_getitem_slice_past_end_gives_zero_width():
    result = Bits(5)[10:]
    assert result.len == 0
    assert result.val == 0


def test_bits_len_matches_length_attribute():
    assert len(Bits(5)) == 3
    assert len(Bits(0)) == 1
    assert len(Bits('0001')) == 4
    assert len(Bits(0, 8)) == 8


# ---------------------------------------------------------------------------
# Bits: equality and hashing
# ---------------------------------------------------------------------------

def test_bits_eq_same_value_and_length():
    assert Bits(5) == Bits(5)


def test_bits_eq_binary_string_equals_int_form():
    assert Bits('101') == Bits(5)


def test_bits_eq_different_length_same_value_not_equal():
    assert not (Bits('0101') == Bits(5))
    assert Bits('0101') != Bits(5)


def test_bits_eq_different_value_not_equal():
    assert Bits(5) != Bits(4)


def test_bits_eq_zero_widths_differ():
    assert Bits(0) != Bits(0, 4)


def test_bits_eq_with_plain_int_returns_not_implemented():
    assert Bits(5).__eq__(5) is NotImplemented
    assert (Bits(5) == 5) is False
    assert (Bits(5) != 5) is True


def test_bits_eq_with_subclass_instance_is_false():
    assert (_Sub(5) == Bits(5)) is False


def test_bits_ne_for_equal_values_is_false():
    assert (Bits(5) != Bits(5)) is False


def test_bits_hash_matches_int_value_hash():
    assert hash(Bits(5)) == hash(5)


def test_bits_hash_equal_bits_have_equal_hash():
    assert hash(Bits('101')) == hash(Bits(5))


def test_bits_usable_as_dict_key():
    d = {Bits(5): 'x'}
    assert d[Bits('101')] == 'x'


# ---------------------------------------------------------------------------
# Bits: bitwise operators
# ---------------------------------------------------------------------------

def test_bits_or_combines_values_and_takes_max_length():
    result = Bits(5) | Bits(2)
    assert isinstance(result, Bits)
    assert result == Bits(7, 3)
    assert result.len == 3


def test_bits_or_widens_to_longer_operand():
    result = Bits('1000') | Bits(1)
    assert result.val == 9
    assert result.len == 4
    assert result.as_bin() == '1001'


def test_bits_or_with_int_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) | 5


def test_bits_or_with_non_bits_returns_not_implemented():
    assert Bits(5).__or__(5) is NotImplemented


def test_bits_and_masks_values_and_keeps_length():
    result = Bits(5) & Bits(3)
    assert isinstance(result, Bits)
    assert result.val == 1
    assert result.len == 3
    assert result == Bits(1, 3)


def test_bits_and_takes_max_length():
    result = Bits(1, 2) & Bits(3, 4)
    assert result.val == 1
    assert result.len == 4
    assert result.as_bin() == '0001'


def test_bits_and_with_int_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) & 5


def test_bits_and_with_non_bits_returns_not_implemented():
    assert Bits(5).__and__(5) is NotImplemented


# ---------------------------------------------------------------------------
# Bits: shifts
# ---------------------------------------------------------------------------

def test_bits_lshift_increases_value_and_width():
    result = Bits(5) << 2
    assert result.val == 20
    assert result.len == 5
    assert result == Bits(20, 5)


def test_bits_lshift_zero_is_unchanged():
    assert Bits(5) << 0 == Bits(5)


def test_bits_lshift_zero_value_widens():
    result = Bits(0) << 3
    assert result.val == 0
    assert result.len == 4


def test_bits_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits(5) << -1


def test_bits_lshift_non_int_count_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) << 'a'


def test_bits_rshift_drops_low_bits_and_shrinks_width():
    result = Bits(5) >> 1
    assert result.val == 2
    assert result.len == 2
    assert result == Bits(2, 2)


def test_bits_rshift_to_zero_width():
    result = Bits(5) >> 3
    assert result.val == 0
    assert result.len == 0


def test_bits_rshift_past_width_gives_negative_length():
    # Current check `val > 2 ** len_` with len_ == -1 compares against 0.5,
    # so no error is raised and the length becomes -1. Pinning actual behaviour.
    result = Bits(5) >> 4
    assert result.val == 0
    assert result.len == -1


def test_bits_rshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits(5) >> -1


# ---------------------------------------------------------------------------
# Bits: conversions
# ---------------------------------------------------------------------------

def test_bits_as_list_returns_bools_msb_first():
    result = Bits(5).as_list()
    assert result == [True, False, True]
    assert all(type(v) is bool for v in result)


def test_bits_as_list_includes_leading_zeros():
    assert Bits('0001').as_list() == [False, False, False, True]


def test_bits_as_list_zero_width_is_empty():
    assert Bits('').as_list() == []


def test_bits_as_list_round_trips_through_from_list():
    assert Bits.from_list(Bits(9).as_list()) == Bits(9)


def test_bits_as_bin_pads_to_length():
    assert Bits(5).as_bin() == '101'
    assert Bits(1, 4).as_bin() == '0001'
    assert Bits(0).as_bin() == '0'


def test_bits_as_bin_preserves_parsed_leading_zeros():
    assert Bits('0101').as_bin() == '0101'


def test_bits_as_hex_byte_aligned():
    assert Bits(255).as_hex() == 'FF'


def test_bits_as_hex_pads_small_value_to_whole_byte():
    assert Bits(5).as_hex() == '05'
    assert Bits(0).as_hex() == '00'


def test_bits_as_hex_nibble_width_rounds_up_to_byte():
    assert Bits(15).as_hex() == '0F'


def test_bits_as_hex_nine_bit_value_uses_two_bytes():
    assert Bits(256).as_hex() == '0100'


def test_bits_as_hex_uppercase_digits():
    assert Bits('0xabc').as_hex() == '0ABC'


def test_bits_as_hex_sixteen_bit_width():
    assert Bits(1, 16).as_hex() == '0001'


def test_bits_as_int_returns_value():
    result = Bits('0x0f').as_int()
    assert result == 15
    assert type(result) is int
    assert Bits(0).as_int() == 0


def test_bits_as_bytes_single_byte():
    assert Bits(255).as_bytes() == b'\xff'


def test_bits_as_bytes_pads_short_value():
    assert Bits(5).as_bytes() == b'\x05'


def test_bits_as_bytes_multi_byte():
    assert Bits(256).as_bytes() == b'\x01\x00'


def test_bits_as_bytes_leading_zero_bytes():
    assert Bits(1, 16).as_bytes() == b'\x00\x01'


# ---------------------------------------------------------------------------
# Bits: classmethod constructors
# ---------------------------------------------------------------------------

def test_bits_from_list_builds_bits():
    result = Bits.from_list([True, False, True])
    assert result == Bits(5)
    assert result.len == 3


def test_bits_from_list_empty_gives_zero_width():
    result = Bits.from_list([])
    assert result.val == 0
    assert result.len == 0


def test_bits_from_list_returns_subclass_instance():
    assert isinstance(_Sub.from_list([True]), _Sub)


def test_bits_from_bin_string():
    assert Bits.from_bin('1010') == Bits(10)


def test_bits_from_bin_bytes():
    assert Bits.from_bin(b'1010') == Bits(10)


def test_bits_from_bin_invalid_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bin('12')


def test_bits_from_hex_without_prefix_adds_prefix():
    result = Bits.from_hex('ff')
    assert result == Bits(255)
    assert result.len == 8


def test_bits_from_hex_with_prefix_unchanged():
    assert Bits.from_hex('0xff') == Bits('0xff')


def test_bits_from_hex_bytes_input():
    result = Bits.from_hex(b'0f')
    assert result.val == 15
    assert result.len == 8


def test_bits_from_hex_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_bits_from_hex_uppercase_prefix_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('0XFF')


def test_bits_from_hex_non_ascii_bytes_raises_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits.from_hex(b'\xff')


def test_bits_from_hex_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        Bits.from_hex(None)


def test_bits_from_hex_returns_subclass_instance():
    assert isinstance(_Sub.from_hex('ff'), _Sub)


def test_bits_from_int_default_length():
    result = Bits.from_int(5)
    assert result == Bits(5)
    assert result.len == 3


def test_bits_from_int_explicit_length_pads_bin():
    assert Bits.from_int(5, 8).as_bin() == '00000101'


def test_bits_from_int_too_large_for_length_raises():
    with pytest.raises(ValueError):
        Bits.from_int(5, 2)


def test_bits_from_int_negative_raises_value_error():
    with pytest.raises(ValueError, match='negative'):
        Bits.from_int(-1)


def test_bits_from_bytes_single_byte():
    result = Bits.from_bytes(b'\xff')
    assert result == Bits(255)
    assert result.len == 8


def test_bits_from_bytes_low_byte():
    result = Bits.from_bytes(b'\x0f')
    assert result.val == 15
    assert result.len == 8


def test_bits_from_bytes_leading_zero_byte_sets_width():
    result = Bits.from_bytes(b'\x00\x01')
    assert result.val == 1
    assert result.len == 16


def test_bits_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')


def test_bits_from_bytes_str_raises_type_error():
    with pytest.raises(TypeError):
        Bits.from_bytes('ff')


def test_bits_from_bytes_round_trips_with_as_bytes():
    data = b'\x12\x34'
    assert Bits.from_bytes(data).as_bytes() == data


# ---------------------------------------------------------------------------
# Bits: repr
# ---------------------------------------------------------------------------

def test_bits_repr_shows_class_and_binary():
    assert repr(Bits(5)) == "Bits('101')"


def test_bits_repr_includes_leading_zeros():
    assert repr(Bits(1, 4)) == "Bits('0001')"


def test_bits_repr_zero_default():
    assert repr(Bits()) == "Bits('0')"


def test_bits_repr_uses_subclass_name():
    assert repr(_Sub(5)) == "_Sub('101')"
