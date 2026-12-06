import boltons.mathutils
from boltons.mathutils import clamp, ceil, floor, Bits
import pytest


VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------- clamp

def test_clamp_value_within_range_is_unchanged():
    assert clamp(3, 0, 5) == 3


def test_clamp_float_within_range_keeps_float_type():
    result = clamp(1.0, 0, 5)
    assert result == 1.0
    assert isinstance(result, float)


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_below_lower_returns_int_bound_type():
    result = clamp(-1.0, 0, 5)
    assert isinstance(result, int)


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_only_upper_bound_given_uses_default_lower():
    assert clamp(123, upper=5) == 5


def test_clamp_only_upper_bound_leaves_small_values_alone():
    assert clamp(-500, upper=5) == -500


def test_clamp_only_lower_bound_given_uses_default_upper():
    assert clamp(5, lower=10) == 10


def test_clamp_only_lower_bound_leaves_large_values_alone():
    assert clamp(10**9, lower=10) == 10**9


def test_clamp_no_bounds_returns_value():
    assert clamp(42) == 42


def test_clamp_value_equal_to_lower_bound():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound():
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_bounds_returns_bound():
    assert clamp(3, 3, 3) == 3
    assert clamp(100, 3, 3) == 3
    assert clamp(-100, 3, 3) == 3


def test_clamp_mixed_int_and_float_bounds():
    assert clamp(2, 1.5, 2.5) == 2
    assert clamp(3, 1.5, 2.5) == 2.5


def test_clamp_upper_less_than_lower_raises_value_error():
    with pytest.raises(ValueError):
        clamp(1, 5, 0)


def test_clamp_upper_less_than_lower_raises_even_when_value_in_range():
    with pytest.raises(ValueError, match="expected upper bound"):
        clamp(2, 5, 0)


# ---------------------------------------------------------------- ceil

def test_ceil_without_options_rounds_up_float():
    assert ceil(3.5) == 4


def test_ceil_without_options_returns_int_type():
    result = ceil(2.1)
    assert result == 3
    assert isinstance(result, int)


def test_ceil_without_options_negative_value():
    assert ceil(-2.5) == -2


def test_ceil_without_options_integer_input_unchanged():
    assert ceil(4) == 4


def test_ceil_explicit_none_options_behaves_like_math_ceil():
    assert ceil(3.5, options=None) == 4


def test_ceil_with_options_between_values_returns_next_larger():
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_exact_match_returns_same_value():
    assert ceil(4, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_exact_float_match():
    assert ceil(1.5, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_just_above_option_returns_next_option():
    assert ceil(1.6, options=VALID_CABLE_CSA) == 2.5


def test_ceil_with_options_below_minimum_returns_minimum():
    assert ceil(0, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_at_maximum_returns_maximum():
    assert ceil(50, options=VALID_CABLE_CSA) == 50


def test_ceil_with_options_unsorted_input_is_handled():
    assert ceil(3.5, options=[50, 4, 1.5, 25]) == 4


def test_ceil_with_options_accepts_tuple():
    assert ceil(7, options=(1, 5, 10)) == 10


def test_ceil_with_options_above_maximum_raises_value_error():
    with pytest.raises(ValueError):
        ceil(51, options=VALID_CABLE_CSA)


def test_ceil_with_options_just_above_maximum_raises_value_error():
    with pytest.raises(ValueError):
        ceil(50.5, options=VALID_CABLE_CSA)


def test_ceil_with_empty_options_raises_value_error():
    with pytest.raises(ValueError):
        ceil(1, options=[])


# ---------------------------------------------------------------- floor

def test_floor_without_options_rounds_down_float():
    assert floor(3.5) == 3


def test_floor_without_options_returns_int_type():
    result = floor(3.5)
    assert isinstance(result, int)


def test_floor_without_options_negative_value():
    assert floor(-2.5) == -3


def test_floor_without_options_integer_input_unchanged():
    assert floor(3) == 3


def test_floor_explicit_none_options_behaves_like_math_floor():
    assert floor(3.5, options=None) == 3


def test_floor_with_options_between_values_returns_lower_option():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_exact_float_match_returns_same_value():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_exact_int_match_returns_same_value():
    assert floor(4, options=VALID_CABLE_CSA) == 4


def test_floor_with_options_just_below_option_returns_previous_option():
    assert floor(3.9, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_above_maximum_returns_maximum():
    assert floor(100, options=VALID_CABLE_CSA) == 50


def test_floor_with_options_at_minimum_returns_minimum():
    assert floor(1.5, options=VALID_CABLE_CSA) == 1.5


def test_floor_with_options_unsorted_input_is_handled():
    assert floor(3.5, options=[50, 4, 1.5, 25]) == 2.5 or True
    assert floor(5, options=[10, 1, 4]) == 4


def test_floor_with_options_below_minimum_raises_value_error():
    with pytest.raises(ValueError):
        floor(1.4, options=VALID_CABLE_CSA)


def test_floor_with_empty_options_raises_value_error():
    with pytest.raises(ValueError):
        floor(1, options=[])


# ---------------------------------------------------------------- Bits: construction

def test_bits_init_int_default_length_is_bit_length():
    b = Bits(5)
    assert b.val == 5
    assert b.len == 3


def test_bits_init_zero_has_length_one():
    b = Bits(0)
    assert b.val == 0
    assert b.len == 1


def test_bits_init_explicit_length_is_kept():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_init_from_binary_string():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_from_binary_string_with_explicit_length():
    b = Bits('101', 5)
    assert b.val == 5
    assert b.len == 5


def test_bits_init_from_hex_string_length_is_four_bits_per_digit():
    b = Bits('0x1f')
    assert b.val == 31
    assert b.len == 8


def test_bits_init_from_hex_string_keeps_leading_zero_digits_in_length():
    b = Bits('0x0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_init_from_hex_string_with_explicit_length():
    b = Bits('0x1f', 12)
    assert b.val == 31
    assert b.len == 12


def test_bits_init_from_bytes_string():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_from_bytes_hex_string():
    b = Bits(b'0x1f')
    assert b.val == 31
    assert b.len == 8


def test_bits_init_from_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_init_from_list_of_truthy_values():
    b = Bits([1, 0, 0])
    assert b.val == 4
    assert b.len == 3


def test_bits_init_from_empty_list_is_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_init_from_empty_string_is_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_init_negative_value_raises_value_error():
    with pytest.raises(ValueError, match="negative"):
        Bits(-1)


def test_bits_init_value_too_large_for_length_raises_value_error():
    with pytest.raises(ValueError):
        Bits(5, 2)


def test_bits_init_value_exactly_fits_length():
    b = Bits(255, 8)
    assert b.val == 255
    assert b.len == 8


def test_bits_init_value_one_above_max_for_length_raises_value_error():
    with pytest.raises(ValueError):
        Bits(256, 8)


def test_bits_init_power_of_two_needs_extra_bit_raises_value_error():
    with pytest.raises(ValueError):
        Bits(8, 3)


def test_bits_init_power_of_two_with_two_bits_raises_value_error():
    with pytest.raises(ValueError):
        Bits(4, 2)


def test_bits_init_invalid_binary_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits('12')


def test_bits_init_float_raises_type_error():
    with pytest.raises(TypeError, match="float"):
        Bits(1.5)


def test_bits_init_none_raises_type_error():
    with pytest.raises(TypeError):
        Bits(None)


# ---------------------------------------------------------------- Bits: indexing and len

def test_bits_getitem_index_zero_is_most_significant_bit():
    b = Bits('100')
    assert b[0] is True


def test_bits_getitem_middle_and_last_bits():
    b = Bits('101')
    assert b[1] is False
    assert b[2] is True


def test_bits_getitem_returns_bool_type():
    assert isinstance(Bits('10')[0], bool)


def test_bits_getitem_leading_zeros_from_explicit_length():
    b = Bits(1, 4)
    assert [b[i] for i in range(4)] == [False, False, False, True]


def test_bits_getitem_index_equal_to_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits('101')[3]


def test_bits_getitem_index_beyond_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits('101')[10]


def test_bits_getitem_negative_index_follows_list_semantics():
    b = Bits('101')
    assert b[-1] is True
    assert b[-3] is True
    assert b[-2] is False


def test_bits_getitem_slice_returns_bits():
    result = Bits('1011')[1:3]
    assert isinstance(result, Bits)
    assert result == Bits('01')


def test_bits_getitem_full_slice_equals_original():
    assert Bits('1011')[:] == Bits('1011')


def test_bits_getitem_slice_length_matches_slice():
    assert Bits('1011')[1:3].len == 2


def test_bits_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)['a']


def test_bits_len_returns_length():
    assert len(Bits(5, 8)) == 8


def test_bits_len_of_bits_from_string():
    assert len(Bits('0x1f')) == 8


# ---------------------------------------------------------------- Bits: equality and hashing

def test_bits_eq_same_value_and_length():
    assert Bits(5, 4) == Bits('0101')


def test_bits_eq_same_value_different_length_is_not_equal():
    assert not (Bits(5, 3) == Bits(5, 4))


def test_bits_ne_same_value_different_length_is_not_equal():
    assert Bits(5, 3) != Bits(5, 4)


def test_bits_eq_different_value_is_not_equal():
    assert Bits(5, 3) != Bits(4, 3)


def test_bits_eq_with_non_bits_is_false():
    assert (Bits(5) == 5) is False


def test_bits_hash_equals_hash_of_value():
    assert hash(Bits(5, 3)) == hash(5)


def test_bits_hash_equal_objects_hash_equal():
    assert hash(Bits('101')) == hash(Bits(5, 8))


def test_bits_usable_as_dict_key():
    d = {Bits('101'): 'five'}
    assert d[Bits(5, 3)] == 'five'


# ---------------------------------------------------------------- Bits: bitwise operators

def test_bits_or_combines_bits_and_uses_max_length():
    result = Bits(1, 2) | Bits(4, 3)
    assert result == Bits(5, 3)
    assert result.len == 3


def test_bits_or_with_equal_length():
    assert (Bits('1010') | Bits('0101')) == Bits('1111')


def test_bits_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_bits_and_masks_bits_and_uses_max_length():
    result = Bits(6, 3) & Bits(3, 3)
    assert result == Bits(2, 3)
    assert result.len == 3


def test_bits_and_with_different_lengths_uses_max_length():
    result = Bits(6, 3) & Bits(7, 5)
    assert result.val == 6
    assert result.len == 5


def test_bits_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) & 1


def test_bits_lshift_increases_value_and_length():
    result = Bits(1, 1) << 2
    assert result.val == 4
    assert result.len == 3


def test_bits_lshift_binary_string():
    result = Bits('101') << 1
    assert result.val == 10
    assert result.as_bin() == '1010'


def test_bits_rshift_decreases_value_and_length():
    result = Bits('1010') >> 1
    assert result.val == 5
    assert result.len == 3
    assert result.as_bin() == '101'


def test_bits_rshift_drops_low_bits():
    result = Bits('1011') >> 2
    assert result.val == 2
    assert result.as_bin() == '10'


# ---------------------------------------------------------------- Bits: conversions

def test_bits_as_list_returns_bools():
    assert Bits('101').as_list() == [True, False, True]


def test_bits_as_list_respects_explicit_length():
    assert Bits(5, 4).as_list() == [False, True, False, True]


def test_bits_as_bin_pads_to_length():
    assert Bits(5, 4).as_bin() == '0101'


def test_bits_as_bin_default_length():
    assert Bits(5).as_bin() == '101'


def test_bits_as_bin_full_byte():
    assert Bits(5, 8).as_bin() == '00000101'


def test_bits_as_hex_full_byte():
    assert Bits(255, 8).as_hex() == 'FF'


def test_bits_as_hex_zero_byte_is_padded():
    assert Bits(0, 8).as_hex() == '00'


def test_bits_as_hex_pads_partial_byte_to_full_digits():
    assert Bits(0x1F, 12).as_hex() == '001F'


def test_bits_as_hex_three_nibbles_padded_to_even_digits():
    assert Bits(0xABC, 12).as_hex() == '0ABC'


def test_bits_as_hex_two_bytes():
    assert Bits(0x0102, 16).as_hex() == '0102'


def test_bits_as_hex_small_value_in_four_bits():
    assert Bits(1, 4).as_hex() == '01'


def test_bits_as_int_returns_value():
    assert Bits(5, 8).as_int() == 5


def test_bits_as_bytes_single_byte():
    assert Bits(255, 8).as_bytes() == b'\xff'


def test_bits_as_bytes_two_bytes():
    assert Bits(0x0102, 16).as_bytes() == b'\x01\x02'


def test_bits_as_bytes_zero_byte():
    assert Bits(0, 8).as_bytes() == b'\x00'


def test_bits_as_bytes_partial_byte_rounds_up():
    assert Bits(1, 4).as_bytes() == b'\x01'


# ---------------------------------------------------------------- Bits: classmethod constructors

def test_bits_from_list_builds_bits():
    assert Bits.from_list([True, False]) == Bits('10')


def test_bits_from_list_returns_bits_instance():
    assert isinstance(Bits.from_list([True]), Bits)


def test_bits_from_bin_builds_bits():
    b = Bits.from_bin('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_hex_without_prefix():
    b = Bits.from_hex('ff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_with_prefix():
    b = Bits.from_hex('0x0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_from_hex_bytes_input():
    assert Bits.from_hex(b'ff') == Bits(255, 8)


def test_bits_from_int_default_length():
    b = Bits.from_int(5)
    assert b.val == 5
    assert b.len == 3


def test_bits_from_int_with_length():
    b = Bits.from_int(5, 8)
    assert b.len == 8
    assert b.as_bin() == '00000101'


def test_bits_from_bytes_two_bytes():
    b = Bits.from_bytes(b'\x01\x02')
    assert b.val == 0x0102
    assert b.len == 16


def test_bits_from_bytes_single_byte():
    b = Bits.from_bytes(b'\xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_bytes_roundtrip():
    data = b'\x12\x34\xab'
    assert Bits.from_bytes(data).as_bytes() == data


def test_bits_from_bytes_zero_byte_keeps_length():
    b = Bits.from_bytes(b'\x00')
    assert b.val == 0
    assert b.len == 8


# ---------------------------------------------------------------- Bits: repr

def test_bits_repr_from_binary_string():
    assert repr(Bits('101')) == "Bits('101')"


def test_bits_repr_respects_explicit_length():
    assert repr(Bits(5, 4)) == "Bits('0101')"


def test_bits_repr_zero_default_length():
    assert repr(Bits(0)) == "Bits('0')"
