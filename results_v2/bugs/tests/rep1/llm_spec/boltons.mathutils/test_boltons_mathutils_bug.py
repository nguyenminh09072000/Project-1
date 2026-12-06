import pytest

import boltons.mathutils
from boltons.mathutils import Bits, ceil, clamp, floor

INF = float('inf')
VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


class _Sub(Bits):
    pass


# ---------------------------------------------------------------- clamp

def test_clamp_value_within_range_is_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_upper_only_keyword_clamps_high_value():
    assert clamp(123, upper=5) == 5


def test_clamp_lower_only_keyword_clamps_low_value():
    assert clamp(-123, lower=-5) == -5


def test_clamp_defaults_leave_finite_value_unchanged():
    assert clamp(5) == 5
    assert clamp(-1e300) == -1e300


def test_clamp_defaults_leave_infinite_value_unchanged():
    assert clamp(INF) == INF
    assert clamp(-INF) == -INF


def test_clamp_value_equal_to_lower_bound_returns_lower():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound_returns_upper():
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_bounds_returns_that_bound():
    assert clamp(3, 2, 2) == 2
    assert clamp(-7, 2, 2) == 2


def test_clamp_inverted_bounds_raise_value_error():
    with pytest.raises(ValueError, match='expected upper bound'):
        clamp(1, 5, 0)


def test_clamp_mixed_int_and_float_types():
    assert clamp(2, 0.5, 2.5) == 2
    assert clamp(3, 0.5, 2.5) == 2.5
    assert clamp(0, 0.5, 2.5) == 0.5


def test_clamp_infinite_input_is_clamped_to_finite_bounds():
    assert clamp(INF, 0, 5) == 5
    assert clamp(-INF, 0, 5) == 0


# ---------------------------------------------------------------- ceil

def test_ceil_without_options_rounds_up_float():
    assert ceil(3.2) == 4


def test_ceil_without_options_rounds_up_negative_toward_zero():
    assert ceil(-1.5) == -1


def test_ceil_without_options_integer_unchanged():
    assert ceil(4) == 4
    assert ceil(0) == 0


def test_ceil_explicit_none_options_behaves_like_math_ceil():
    assert ceil(3.2, options=None) == 4


def test_ceil_with_options_returns_next_larger_option():
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_exact_match_returns_same_value():
    assert ceil(4, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_value_equal_to_minimum_option():
    assert ceil(1.5, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_value_below_minimum_returns_minimum():
    assert ceil(0, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_value_equal_to_maximum_option():
    assert ceil(50, options=VALID_CABLE_CSA) == 50


def test_ceil_with_options_unsorted_input_is_handled():
    unsorted = [50, 1.5, 25, 4, 2.5, 35, 6, 10]
    assert ceil(3.5, options=unsorted) == 4
    assert ceil(26, options=unsorted) == 35


def test_ceil_with_options_value_above_maximum_raises_value_error():
    with pytest.raises(ValueError, match='no ceil options greater than or equal to'):
        ceil(51, options=VALID_CABLE_CSA)


def test_ceil_with_empty_options_raises_value_error():
    with pytest.raises(ValueError, match='no ceil options'):
        ceil(1, options=[])


def test_ceil_with_options_accepts_tuple():
    assert ceil(3, options=(2, 4, 6)) == 4


# ---------------------------------------------------------------- floor

def test_floor_without_options_rounds_down_float():
    assert floor(3.5) == 3


def test_floor_without_options_rounds_down_negative():
    assert floor(-1.5) == -2


def test_floor_without_options_integer_unchanged():
    assert floor(3) == 3


def test_floor_with_options_returns_previous_smaller_option():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_exact_match_returns_same_value():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_value_equal_to_minimum_option():
    assert floor(1.5, options=VALID_CABLE_CSA) == 1.5


def test_floor_with_options_value_just_below_minimum_raises():
    with pytest.raises(ValueError, match='no floor options less than or equal to'):
        floor(1.4999, options=VALID_CABLE_CSA)


def test_floor_with_options_value_above_maximum_returns_maximum():
    assert floor(100, options=VALID_CABLE_CSA) == 50


def test_floor_with_options_unsorted_input_is_handled():
    unsorted = [50, 1.5, 2.5, 4, 25]
    assert floor(3.5, options=unsorted) == 2.5
    assert floor(30, options=unsorted) == 25


def test_floor_with_options_value_below_all_options_raises_value_error():
    with pytest.raises(ValueError, match='no floor options less than or equal to'):
        floor(1, options=VALID_CABLE_CSA)


def test_floor_with_empty_options_raises_value_error():
    with pytest.raises(ValueError, match='no floor options'):
        floor(1, options=[])


# ---------------------------------------------------------------- Bits.__init__

def test_bits_init_default_is_zero_with_one_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_init_int_length_is_minimal_bit_count():
    assert Bits(5).len == 3
    assert Bits(8).len == 4
    assert Bits(1).len == 1


def test_bits_init_int_with_explicit_length():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8
    assert b.as_bin() == '00000101'


def test_bits_init_zero_length_only_argument():
    b = Bits(len_=4)
    assert b.val == 0
    assert b.len == 4


def test_bits_init_value_at_capacity_is_accepted():
    b = Bits(7, 3)
    assert b.val == 7
    assert b.len == 3


def test_bits_init_value_exceeding_length_raises():
    with pytest.raises(ValueError, match='cannot be represented'):
        Bits(17, 4)


def test_bits_init_value_one_past_capacity_raises():
    with pytest.raises(ValueError):
        Bits(4, 2)


def test_bits_init_value_one_past_capacity_with_length_four_raises():
    with pytest.raises(ValueError):
        Bits(16, 4)


def test_bits_init_value_one_with_zero_length_raises():
    with pytest.raises(ValueError):
        Bits(1, 0)


def test_bits_init_negative_int_raises():
    with pytest.raises(ValueError, match='negative'):
        Bits(-1)


def test_bits_init_from_bool_list():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_init_from_int_list():
    b = Bits([1, 0, 0, 1])
    assert b.val == 9
    assert b.len == 4


def test_bits_init_from_empty_list():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_init_from_list_with_explicit_length():
    b = Bits([True], 4)
    assert b.val == 1
    assert b.len == 4


def test_bits_init_from_binary_string():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_from_binary_string_with_leading_zeros_keeps_length():
    b = Bits('0011')
    assert b.val == 3
    assert b.len == 4


def test_bits_init_from_empty_string():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_init_from_binary_string_with_explicit_length():
    b = Bits('101', 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_init_from_invalid_binary_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_init_from_hex_string_length_is_four_bits_per_digit():
    b = Bits('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_init_from_hex_string_with_leading_zero_digit():
    b = Bits('0x0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_init_from_hex_string_with_explicit_length():
    b = Bits('0xff', 12)
    assert b.val == 255
    assert b.len == 12


def test_bits_init_from_bytes_binary():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_from_bytes_hex():
    b = Bits(b'0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_init_float_raises_type_error():
    with pytest.raises(TypeError, match='float'):
        Bits(1.5)


def test_bits_init_none_raises_type_error():
    with pytest.raises(TypeError, match='NoneType'):
        Bits(None)


def test_bits_init_dict_raises_type_error():
    with pytest.raises(TypeError, match='dict'):
        Bits({'a': 1})


# ---------------------------------------------------------------- Bits.__getitem__

def test_bits_getitem_int_index_returns_bools_msb_first():
    b = Bits(0b1011)
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True
    assert b[3] is True


def test_bits_getitem_single_bit_zero():
    assert Bits(0)[0] is False


def test_bits_getitem_index_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        Bits(0b101)[3]


def test_bits_getitem_negative_index_returns_last_bit():
    assert Bits(0b101)[-1] is True


def test_bits_getitem_slice_returns_bits():
    result = Bits(0b1011)[0:2]
    assert isinstance(result, Bits)
    assert result == Bits('10')


def test_bits_getitem_slice_preserves_leading_zeros():
    result = Bits(0b0011, 4)[0:2]
    assert result.val == 0
    assert result.len == 2


def test_bits_getitem_negative_slice():
    assert Bits(0b1011)[-2:] == Bits('11')


def test_bits_getitem_empty_slice_gives_zero_length():
    result = Bits(0b1011)[2:2]
    assert result.len == 0
    assert result.val == 0


def test_bits_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)['a']


def test_bits_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)[1.0]


def test_bits_getitem_none_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)[None]


# ---------------------------------------------------------------- Bits dunder basics

def test_bits_len_matches_bit_length():
    assert len(Bits(5)) == 3
    assert len(Bits(5, 8)) == 8
    assert len(Bits(0)) == 1


def test_bits_eq_same_value_and_length():
    assert Bits(5) == Bits(5)


def test_bits_eq_same_value_different_length_is_not_equal():
    assert (Bits(5) == Bits(5, 8)) is False


def test_bits_eq_different_value_is_not_equal():
    assert (Bits(4) == Bits(5)) is False


def test_bits_eq_default_length_matches_explicit_minimal_length():
    assert Bits(5, 3) == Bits(5)


def test_bits_eq_with_non_bits_returns_not_implemented():
    assert Bits(5).__eq__(5) is NotImplemented


def test_bits_eq_with_non_bits_is_false():
    assert (Bits(5) == 5) is False


def test_bits_hash_matches_hash_of_value():
    assert hash(Bits(5)) == hash(5)


def test_bits_hash_equal_objects_have_equal_hash():
    assert hash(Bits('101')) == hash(Bits(5))


def test_bits_or_combines_bits_and_uses_max_length():
    result = Bits(0b1010, 4) | Bits(0b0101, 4)
    assert isinstance(result, Bits)
    assert result.val == 15
    assert result.len == 4


def test_bits_or_mixed_lengths_uses_longer_length():
    result = Bits(1, 1) | Bits(8, 4)
    assert result.val == 9
    assert result.len == 4


def test_bits_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_bits_and_combines_bits_and_uses_max_length():
    result = Bits(0b1110, 4) & Bits(0b0110, 4)
    assert isinstance(result, Bits)
    assert result.val == 6
    assert result.len == 4


def test_bits_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) & 1


def test_bits_lshift_increases_value_and_length():
    result = Bits(0b101) << 2
    assert result.val == 20
    assert result.len == 5


def test_bits_lshift_zero_shift_keeps_value():
    result = Bits(0b101) << 0
    assert result.val == 5
    assert result.len == 3


def test_bits_rshift_decreases_value_and_length():
    result = Bits(0b1011, 4) >> 1
    assert result.val == 5
    assert result.len == 3


def test_bits_rshift_by_full_length_gives_zero_value():
    result = Bits(0b1011, 4) >> 4
    assert result.val == 0
    assert result.len == 0


# ---------------------------------------------------------------- Bits conversions

def test_bits_as_list_from_minimal_bits():
    assert Bits(0b101).as_list() == [True, False, True]


def test_bits_as_list_respects_explicit_length():
    assert Bits(5, 4).as_list() == [False, True, False, True]


def test_bits_as_bin_minimal_length():
    assert Bits(5).as_bin() == '101'


def test_bits_as_bin_zero_length_one():
    assert Bits(0).as_bin() == '0'


def test_bits_as_bin_pads_to_length():
    assert Bits(5, 8).as_bin() == '00000101'


def test_bits_as_hex_single_byte():
    assert Bits(0xff).as_hex() == 'FF'


def test_bits_as_hex_pads_to_full_byte():
    assert Bits(5).as_hex() == '05'


def test_bits_as_hex_nine_bits_uses_two_bytes():
    assert Bits(0x1ff).as_hex() == '01FF'


def test_bits_as_hex_sixteen_bits_padded_with_zeros():
    assert Bits(0x0f, 16).as_hex() == '000F'


def test_bits_as_hex_twelve_bits_uses_two_bytes():
    assert Bits(0xabc, 12).as_hex() == '0ABC'


def test_bits_as_int_returns_value():
    assert Bits(5).as_int() == 5
    assert Bits('0xff').as_int() == 255


def test_bits_as_bytes_single_byte():
    assert Bits(0xff).as_bytes() == b'\xff'


def test_bits_as_bytes_pads_small_value():
    assert Bits(5).as_bytes() == b'\x05'


def test_bits_as_bytes_two_bytes():
    assert Bits(0x0102, 16).as_bytes() == b'\x01\x02'


def test_bits_from_list_bools():
    b = Bits.from_list([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_from_list_empty():
    b = Bits.from_list([])
    assert b.val == 0
    assert b.len == 0


def test_bits_from_bin_string():
    b = Bits.from_bin('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_hex_without_prefix():
    b = Bits.from_hex('ff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_with_prefix():
    b = Bits.from_hex('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_bytes_input():
    b = Bits.from_hex(b'0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_from_int_minimal_length():
    b = Bits.from_int(5)
    assert b.val == 5
    assert b.len == 3


def test_bits_from_int_with_length():
    b = Bits.from_int(5, 8)
    assert b.len == 8
    assert b.as_bin() == '00000101'


def test_bits_from_int_value_too_big_for_length_raises():
    with pytest.raises(ValueError):
        Bits.from_int(5, 2)


def test_bits_from_bytes_two_bytes():
    b = Bits.from_bytes(b'\x01\x02')
    assert b.val == 258
    assert b.len == 16


def test_bits_from_bytes_single_byte():
    b = Bits.from_bytes(b'\xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_bytes_round_trip_keeps_leading_zero_byte():
    b = Bits.from_bytes(b'\x00\x01')
    assert b.val == 1
    assert b.len == 16
    assert b.as_bytes() == b'\x00\x01'


def test_bits_from_classmethods_return_subclass_instances():
    assert type(_Sub.from_list([True])) is _Sub
    assert type(_Sub.from_bin('1')) is _Sub
    assert type(_Sub.from_int(1)) is _Sub


# ---------------------------------------------------------------- Bits.__repr__

def test_bits_repr_minimal_length():
    assert repr(Bits(5)) == "Bits('101')"


def test_bits_repr_zero():
    assert repr(Bits(0)) == "Bits('0')"


def test_bits_repr_with_padding():
    assert repr(Bits(5, 6)) == "Bits('000101')"


def test_bits_repr_uses_subclass_name():
    assert repr(_Sub(5)) == "_Sub('101')"
