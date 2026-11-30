import re

import pytest

from boltons.mathutils import Bits, ceil, clamp, floor


VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_returned_unchanged():
    assert clamp(3, 0, 5) == 3
    assert type(clamp(3, 0, 5)) is int


def test_clamp_float_inside_range_keeps_float_type():
    result = clamp(1.0, 0, 5)
    assert result == 1.0
    assert type(result) is float


def test_clamp_below_lower_bound_returns_lower_as_int():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_above_upper_bound_returns_upper_as_int():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert type(result) is int


def test_clamp_value_equal_to_lower_bound():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound():
    assert clamp(5, 0, 5) == 5


def test_clamp_value_just_outside_lower_bound():
    assert clamp(-1, 0, 5) == 0


def test_clamp_value_just_outside_upper_bound():
    assert clamp(6, 0, 5) == 5


def test_clamp_missing_upper_bound_only_lower_applies():
    assert clamp(123) == 123
    assert clamp(-123) == -123


def test_clamp_only_upper_keyword_applies_upper_bound():
    assert clamp(123, upper=5) == 5
    assert clamp(-7, upper=5) == -7


def test_clamp_only_lower_keyword_applies_lower_bound():
    assert clamp(-7, lower=0) == 0
    assert clamp(7, lower=0) == 7


def test_clamp_equal_bounds_returns_bound():
    assert clamp(7, 3, 3) == 3
    assert clamp(1, 3, 3) == 3


def test_clamp_upper_less_than_lower_raises_value_error():
    with pytest.raises(ValueError, match=re.escape(
            'expected upper bound (0) >= lower bound (5)')):
        clamp(1, 5, 0)


def test_clamp_upper_less_than_lower_with_float_bounds_message():
    with pytest.raises(ValueError, match=re.escape(
            'expected upper bound (1.5) >= lower bound (2.5)')):
        clamp(2, 2.5, 1.5)


def test_clamp_mixed_int_and_float_comparisons():
    assert clamp(2.5, 1, 3) == 2.5
    assert clamp(0.5, 1, 3) == 1
    assert clamp(3.5, 1, 3) == 3


def test_clamp_strings_are_comparable():
    assert clamp('m', 'a', 'z') == 'm'
    assert clamp('0', 'a', 'z') == 'a'
    assert clamp('{', 'a', 'z') == 'z'


def test_clamp_accepts_keyword_arguments():
    assert clamp(x=10, lower=0, upper=5) == 5


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------

def test_ceil_without_options_positive_fraction_rounds_up():
    assert ceil(3.2) == 4
    assert type(ceil(3.2)) is int


def test_ceil_without_options_negative_fraction_rounds_toward_zero():
    assert ceil(-3.2) == -3


def test_ceil_without_options_integer_unchanged():
    assert ceil(4) == 4
    assert ceil(0) == 0


def test_ceil_without_options_explicit_none_matches_default():
    assert ceil(3.5, options=None) == 4


def test_ceil_with_options_fraction_selects_next_option():
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_exact_match_returns_same_value():
    assert ceil(4, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_exact_float_match_returns_option_value():
    assert ceil(2.5, options=VALID_CABLE_CSA) == 2.5


def test_ceil_with_options_returns_option_object_type():
    result = ceil(4.0, options=VALID_CABLE_CSA)
    assert result == 4
    assert type(result) is int


def test_ceil_with_options_value_below_smallest_option():
    assert ceil(-100, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_value_equal_to_largest_option():
    assert ceil(50, options=VALID_CABLE_CSA) == 50


def test_ceil_with_options_value_just_above_largest_option_raises():
    with pytest.raises(ValueError, match=re.escape(
            'no ceil options greater than or equal to: 51')):
        ceil(51, options=VALID_CABLE_CSA)


def test_ceil_with_options_float_above_largest_option_message_uses_repr():
    with pytest.raises(ValueError, match=re.escape(
            'no ceil options greater than or equal to: 50.5')):
        ceil(50.5, options=VALID_CABLE_CSA)


def test_ceil_with_options_unsorted_input_is_sorted_first():
    assert ceil(3, options=[10, 1, 4]) == 4


def test_ceil_with_options_tuple_input():
    assert ceil(3, options=(10, 1, 4)) == 4


def test_ceil_with_options_generator_input():
    assert ceil(3, options=(v for v in [10, 1, 4])) == 4


def test_ceil_with_options_duplicates_return_first_matching_option():
    assert ceil(2, options=[1, 2, 2, 3]) == 2
    assert ceil(2.5, options=[1, 2, 2, 3]) == 3


def test_ceil_with_empty_options_raises_value_error():
    with pytest.raises(ValueError, match=re.escape(
            'no ceil options greater than or equal to: 1')):
        ceil(1, options=[])


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_without_options_positive_fraction_rounds_down():
    assert floor(3.7) == 3
    assert type(floor(3.7)) is int


def test_floor_without_options_negative_fraction_rounds_down():
    assert floor(-3.2) == -4


def test_floor_without_options_integer_unchanged():
    assert floor(4) == 4
    assert floor(0) == 0


def test_floor_without_options_explicit_none_matches_default():
    assert floor(3.5, options=None) == 3


def test_floor_with_options_fraction_selects_previous_option():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_exact_match_returns_same_value():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5
    assert floor(4, options=VALID_CABLE_CSA) == 4


def test_floor_with_options_exact_match_returns_option_value_type():
    result = floor(4.0, options=VALID_CABLE_CSA)
    assert result == 4
    assert type(result) is int


def test_floor_with_options_smallest_option_boundary():
    assert floor(1.5, options=VALID_CABLE_CSA) == 1.5


def test_floor_with_options_value_above_largest_option():
    assert floor(1000, options=VALID_CABLE_CSA) == 50


def test_floor_with_options_value_just_below_smallest_option_raises():
    with pytest.raises(ValueError, match=re.escape(
            'no floor options less than or equal to: 1.0')):
        floor(1.0, options=VALID_CABLE_CSA)


def test_floor_with_options_unsorted_input_is_sorted_first():
    assert floor(3, options=[10, 1, 4]) == 1


def test_floor_with_options_tuple_input():
    assert floor(3, options=(10, 1, 4)) == 1


def test_floor_with_options_generator_input():
    assert floor(5, options=(v for v in [10, 1, 4])) == 4


def test_floor_with_options_duplicates_return_matching_option():
    assert floor(2, options=[1, 2, 2, 3]) == 2
    assert floor(2.9, options=[1, 2, 2, 3]) == 2


def test_floor_with_empty_options_raises_value_error():
    with pytest.raises(ValueError, match=re.escape(
            'no floor options less than or equal to: 0')):
        floor(0, options=[])


# ---------------------------------------------------------------------------
# Bits: construction
# ---------------------------------------------------------------------------

def test_bits_default_construction_is_zero_with_one_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_int_length_is_minimal_binary_width():
    assert Bits(0).len == 1
    assert Bits(1).len == 1
    assert Bits(5).len == 3
    assert Bits(255).len == 8
    assert Bits(256).len == 9


def test_bits_int_with_explicit_length():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_int_value_equal_to_power_of_two_is_accepted():
    # The check is strict (val > 2**len_), so val == 2**len_ is allowed.
    b = Bits(4, 2)
    assert b.val == 4
    assert b.len == 2
    assert Bits(8, 3).val == 8


def test_bits_int_value_exceeding_power_of_two_raises():
    with pytest.raises(ValueError, match=re.escape(
            'value 5 cannot be represented with 2 bits')):
        Bits(5, 2)


def test_bits_int_value_exceeding_power_of_two_for_nine_is_rejected():
    with pytest.raises(ValueError):
        Bits(9, 3)


def test_bits_negative_int_raises():
    with pytest.raises(ValueError, match=re.escape(
            'Bits cannot represent negative values')):
        Bits(-1)


def test_bits_negative_int_with_length_raises():
    with pytest.raises(ValueError, match=re.escape(
            'Bits cannot represent negative values')):
        Bits(-5, 8)


def test_bits_float_raises_type_error():
    with pytest.raises(TypeError, match=re.escape(
            'initialized with bad type: float')):
        Bits(5.0)


def test_bits_bool_raises_type_error():
    with pytest.raises(TypeError, match=re.escape(
            'initialized with bad type: bool')):
        Bits(True)


def test_bits_none_raises_type_error():
    with pytest.raises(TypeError, match=re.escape(
            'initialized with bad type: NoneType')):
        Bits(None)


def test_bits_tuple_raises_type_error():
    with pytest.raises(TypeError, match=re.escape(
            'initialized with bad type: tuple')):
        Bits((1, 0))


def test_bits_binary_string_value_and_length():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_binary_string_leading_zeros_count_toward_length():
    b = Bits('0011')
    assert b.val == 3
    assert b.len == 4


def test_bits_binary_string_with_explicit_length_overrides_inferred():
    b = Bits('101', len_=8)
    assert b.val == 5
    assert b.len == 8


def test_bits_binary_string_length_too_small_raises():
    with pytest.raises(ValueError):
        Bits('101', len_=2)


def test_bits_empty_string_is_zero_with_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_binary_string_with_invalid_digit_raises_value_error():
    with pytest.raises(ValueError):
        Bits('012')


def test_bits_binary_string_with_0b_prefix_is_parsed_by_int():
    # int('0b101', 2) accepts the prefix, and the length counts the prefix chars.
    b = Bits('0b101')
    assert b.val == 5
    assert b.len == 5


def test_bits_hex_string_length_is_four_bits_per_digit():
    b = Bits('0x1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_hex_string_zero_digit():
    b = Bits('0x0')
    assert b.val == 0
    assert b.len == 4


def test_bits_hex_string_with_explicit_length():
    b = Bits('0x1F', 12)
    assert b.val == 31
    assert b.len == 12


def test_bits_hex_string_value_too_large_for_explicit_length_raises():
    with pytest.raises(ValueError):
        Bits('0x1F', 4)


def test_bits_hex_prefix_without_digits_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0x')


def test_bits_list_of_bools_value_and_length():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_list_truthy_and_falsy_elements():
    b = Bits([2, 0])
    assert b.val == 2
    assert b.len == 2
    assert Bits(['a', None]).val == 2


def test_bits_list_leading_zeros_count_toward_length():
    b = Bits([0, 0, 1, 0])
    assert b.val == 2
    assert b.len == 4


def test_bits_list_all_zeros_keeps_length():
    b = Bits([0, 0, 0])
    assert b.val == 0
    assert b.len == 3


def test_bits_empty_list_is_zero_with_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_list_with_explicit_length():
    b = Bits([1, 0], len_=4)
    assert b.val == 2
    assert b.len == 4


def test_bits_bytes_binary_string():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_bytes_hex_string():
    b = Bits(b'0x1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_bytes_non_ascii_raises_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


def test_bits_empty_bytes_is_zero_with_zero_length():
    b = Bits(b'')
    assert b.val == 0
    assert b.len == 0


def test_bits_slots_prevent_arbitrary_attributes():
    b = Bits(5)
    with pytest.raises(AttributeError):
        b.extra = 1


# ---------------------------------------------------------------------------
# Bits: container protocol
# ---------------------------------------------------------------------------

def test_bits_len_returns_bit_length():
    assert len(Bits('1011')) == 4
    assert len(Bits(0)) == 1
    assert len(Bits(5, 8)) == 8


def test_bits_getitem_index_zero_is_most_significant_bit():
    b = Bits('101')
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True


def test_bits_getitem_returns_bool_type():
    assert type(Bits('10')[0]) is bool
    assert type(Bits('10')[1]) is bool


def test_bits_getitem_with_explicit_length_pads_with_zeros():
    b = Bits(1, 4)
    assert [b[i] for i in range(4)] == [False, False, False, True]


def test_bits_getitem_out_of_range_index_raises_index_error():
    b = Bits('101')
    with pytest.raises(IndexError) as exc:
        b[3]
    assert exc.value.args == (3,)


def test_bits_getitem_zero_bit_value_out_of_range():
    with pytest.raises(IndexError):
        Bits(0)[1]


def test_bits_getitem_zero_value_first_bit_is_false():
    assert Bits(0)[0] is False


def test_bits_getitem_negative_index_always_false_quirk():
    # Negative indices produce a shift beyond the width, so the mask is zero.
    b = Bits('101')
    assert b[-1] is False
    assert b[-3] is False


def test_bits_getitem_slice_returns_bits():
    b = Bits('1011')
    s = b[1:3]
    assert isinstance(s, Bits)
    assert s.val == 1
    assert s.len == 2


def test_bits_getitem_full_slice_equals_original():
    b = Bits('1011')
    assert b[:] == Bits('1011')


def test_bits_getitem_reversing_slice():
    b = Bits('1101')
    rev = b[::-1]
    assert rev.val == 11
    assert rev.len == 4


def test_bits_getitem_empty_slice_is_zero_length():
    b = Bits('1011')
    s = b[2:2]
    assert s.val == 0
    assert s.len == 0


def test_bits_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError) as exc:
        Bits('101')['a']
    assert exc.value.args == (str,)


def test_bits_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError) as exc:
        Bits('101')[1.0]
    assert exc.value.args == (float,)


def test_bits_getitem_bool_key_raises_type_error():
    with pytest.raises(TypeError) as exc:
        Bits('101')[True]
    assert exc.value.args == (bool,)


def test_bits_getitem_none_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('101')[None]


# ---------------------------------------------------------------------------
# Bits: equality and hashing
# ---------------------------------------------------------------------------

def test_bits_eq_same_value_and_length():
    assert Bits(5) == Bits('101')


def test_bits_eq_different_length_is_not_equal():
    assert not (Bits(5, 4) == Bits(5))
    assert Bits(5, 4) != Bits(5)


def test_bits_eq_different_value_is_not_equal():
    assert not (Bits(5) == Bits(4))


def test_bits_eq_leading_zeros_matter_through_length():
    assert not (Bits('0011') == Bits('11'))


def test_bits_eq_against_non_bits_is_false():
    assert (Bits(5) == 5) is False
    assert (Bits(5) != 5) is True


def test_bits_hash_matches_int_hash_of_value():
    assert hash(Bits('101')) == hash(5)


def test_bits_hash_equal_objects_collapse_in_set():
    assert len({Bits('101'), Bits(5)}) == 1


# ---------------------------------------------------------------------------
# Bits: bitwise operators
# ---------------------------------------------------------------------------

def test_bits_or_combines_values_and_takes_max_length():
    result = Bits('10') | Bits('0001')
    assert isinstance(result, Bits)
    assert result.val == 3
    assert result.len == 4
    assert result == Bits('0011')


def test_bits_or_same_length():
    result = Bits('1010') | Bits('0011')
    assert result.val == 11
    assert result.len == 4


def test_bits_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_bits_and_combines_values_and_takes_max_length():
    result = Bits('1100') & Bits('1010')
    assert isinstance(result, Bits)
    assert result.val == 8
    assert result.len == 4
    assert result == Bits('1000')


def test_bits_and_with_shorter_operand_keeps_longer_length():
    result = Bits('110') & Bits('1')
    assert result.val == 0
    assert result.len == 3


def test_bits_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) & 1


# ---------------------------------------------------------------------------
# Bits: shifts
# ---------------------------------------------------------------------------

def test_bits_lshift_increases_value_and_length():
    result = Bits('101') << 2
    assert result.val == 20
    assert result.len == 5
    assert result.as_bin() == '10100'


def test_bits_lshift_zero_shift_is_identity():
    result = Bits(1) << 0
    assert result.val == 1
    assert result.len == 1


def test_bits_lshift_zero_value_grows_length():
    result = Bits(0) << 2
    assert result.val == 0
    assert result.len == 3


def test_bits_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError, match='negative shift count'):
        Bits(5) << -1


def test_bits_rshift_drops_low_bits_and_shrinks_length():
    result = Bits('1011') >> 1
    assert result.val == 5
    assert result.len == 3
    assert result.as_bin() == '101'


def test_bits_rshift_to_zero_length():
    result = Bits('1011') >> 4
    assert result.val == 0
    assert result.len == 0


def test_bits_rshift_zero_shift_is_identity():
    result = Bits('1011') >> 0
    assert result.val == 11
    assert result.len == 4


def test_bits_rshift_past_length_yields_negative_length_quirk():
    # No validation of the resulting length; the object carries len == -1.
    result = Bits('1011') >> 5
    assert result.val == 0
    assert result.len == -1


def test_bits_rshift_negative_count_raises_value_error():
    with pytest.raises(ValueError, match='negative shift count'):
        Bits(5) >> -1


# ---------------------------------------------------------------------------
# Bits: conversions
# ---------------------------------------------------------------------------

def test_bits_as_list_returns_bools_msb_first():
    assert Bits('101').as_list() == [True, False, True]


def test_bits_as_list_zero_with_explicit_length():
    assert Bits(0, 3).as_list() == [False, False, False]


def test_bits_as_list_zero_value_default_length():
    assert Bits(0).as_list() == [False]


def test_bits_as_bin_pads_to_length():
    assert Bits(5, 8).as_bin() == '00000101'
    assert Bits(1, 4).as_bin() == '0001'


def test_bits_as_bin_zero_default_length():
    assert Bits(0).as_bin() == '0'


def test_bits_as_bin_value_equal_to_power_of_two_exceeds_length_quirk():
    # Value 8 with len 3 is accepted, and as_bin shows the extra bit.
    b = Bits(8, 3)
    assert b.len == 3
    assert b.as_bin() == '1000'


def test_bits_as_hex_single_byte_padding():
    assert Bits(5, 8).as_hex() == '05'
    assert Bits(31, 8).as_hex() == '1F'
    assert Bits(255, 8).as_hex() == 'FF'


def test_bits_as_hex_four_bits_rounds_up_to_one_byte():
    assert Bits(5, 4).as_hex() == '05'


def test_bits_as_hex_twelve_bits_pads_to_two_bytes():
    assert Bits(0x1FF, 12).as_hex() == '01FF'
    assert Bits(1, 12).as_hex() == '0001'


def test_bits_as_hex_twenty_bits_pads_to_three_bytes():
    assert Bits(0x12345, 20).as_hex() == '012345'


def test_bits_as_hex_zero_value():
    assert Bits(0, 8).as_hex() == '00'


def test_bits_as_int_returns_value():
    assert Bits('101').as_int() == 5
    assert Bits(0, 8).as_int() == 0


def test_bits_as_bytes_single_byte():
    assert Bits(5, 8).as_bytes() == b'\x05'


def test_bits_as_bytes_two_bytes():
    assert Bits(0x1234, 16).as_bytes() == b'\x12\x34'


def test_bits_as_bytes_twelve_bits_padded_to_two_bytes():
    assert Bits(1, 12).as_bytes() == b'\x00\x01'


def test_bits_as_bytes_three_bytes_from_twenty_bits():
    assert Bits(0x12345, 20).as_bytes() == b'\x01\x23\x45'


def test_bits_as_bytes_roundtrip_from_bytes():
    assert Bits.from_bytes(b'\xde\xad').as_bytes() == b'\xde\xad'


def test_bits_repr_binary_string():
    assert repr(Bits(5)) == "Bits('101')"


def test_bits_repr_with_explicit_length():
    assert repr(Bits(5, 8)) == "Bits('00000101')"


def test_bits_repr_uses_subclass_name():
    class Sub(Bits):
        pass

    assert repr(Sub('101')) == "Sub('101')"


# ---------------------------------------------------------------------------
# Bits: classmethod constructors
# ---------------------------------------------------------------------------

def test_bits_from_list_builds_from_bools():
    b = Bits.from_list([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_from_list_keeps_leading_zeros():
    b = Bits.from_list([0, 0, 1, 0])
    assert b.val == 2
    assert b.len == 4


def test_bits_from_bin_string():
    b = Bits.from_bin('0101')
    assert b.val == 5
    assert b.len == 4


def test_bits_from_bin_bytes():
    b = Bits.from_bin(b'0101')
    assert b.val == 5
    assert b.len == 4


def test_bits_from_bin_empty_string_is_zero_length():
    b = Bits.from_bin('')
    assert b.val == 0
    assert b.len == 0


def test_bits_from_hex_without_prefix_is_prepended():
    b = Bits.from_hex('1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_hex_with_prefix_is_kept():
    b = Bits.from_hex('0x1F')
    assert b.val == 31
    assert b.len == 8
    assert b.as_hex() == '1F'


def test_bits_from_hex_bytes_input():
    b = Bits.from_hex(b'1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_hex_bytes_with_prefix():
    b = Bits.from_hex(b'0x1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_hex_odd_digit_count_uses_four_bits_per_digit():
    b = Bits.from_hex('abc')
    assert b.val == 0xABC
    assert b.len == 12
    assert b.as_hex() == '0ABC'


def test_bits_from_hex_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_bits_from_hex_invalid_digit_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('xyz')


def test_bits_from_int_default_length():
    b = Bits.from_int(5)
    assert b.val == 5
    assert b.len == 3


def test_bits_from_int_explicit_length():
    b = Bits.from_int(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_from_int_zero():
    b = Bits.from_int(0)
    assert b.val == 0
    assert b.len == 1


def test_bits_from_int_negative_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_int(-1)


def test_bits_from_bytes_single_byte_has_eight_bits():
    b = Bits.from_bytes(b'\x00')
    assert b.val == 0
    assert b.len == 8


def test_bits_from_bytes_two_bytes_value_and_length():
    b = Bits.from_bytes(b'\x01\x02')
    assert b.val == 0x0102
    assert b.len == 16


def test_bits_from_bytes_round_trip_as_int():
    assert Bits.from_bytes(b'\xde\xad').as_int() == 0xDEAD


def test_bits_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')
