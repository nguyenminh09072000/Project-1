import pytest

import boltons.mathutils
from boltons.mathutils import Bits, ceil, clamp, floor


class _SubBits(Bits):
    """Subclass used to check that type-strict comparisons and classmethods
    respect the concrete class."""
    pass


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_exposes_public_names():
    assert boltons.mathutils.clamp is clamp
    assert boltons.mathutils.ceil is ceil
    assert boltons.mathutils.floor is floor
    assert boltons.mathutils.Bits is Bits


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_is_unchanged():
    assert clamp(1.0, 0, 5) == 1.0
    assert type(clamp(1.0, 0, 5)) is float
    assert clamp(3, 0, 5) == 3


def test_clamp_value_below_lower_returns_lower_bound():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_value_above_upper_returns_upper_bound():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert type(result) is int


def test_clamp_boundary_values_are_inclusive():
    assert clamp(0, 0, 5) == 0
    assert clamp(5, 0, 5) == 5
    assert type(clamp(5, 0, 5)) is int


def test_clamp_upper_only_uses_default_lower_bound():
    assert clamp(123, upper=5) == 5
    assert clamp(-123, upper=5) == -123


def test_clamp_lower_only_uses_default_upper_bound():
    assert clamp(-3, lower=0) == 0
    assert clamp(7, lower=0) == 7


def test_clamp_no_bounds_returns_value_unchanged():
    assert clamp(42) == 42
    assert clamp(-1e300) == -1e300
    assert clamp(float('inf')) == float('inf')
    assert clamp(float('-inf')) == float('-inf')


def test_clamp_equal_bounds_always_return_that_bound():
    assert clamp(3, 5, 5) == 5
    assert clamp(9, 5, 5) == 5
    assert clamp(5, 5, 5) == 5


def test_clamp_upper_less_than_lower_raises_value_error():
    with pytest.raises(ValueError, match=r"expected upper bound \(0\) >= lower bound \(5\)"):
        clamp(1, 5, 0)


def test_clamp_mixed_int_float_returns_bound_type_when_clipped_high():
    result = clamp(2.5, 1, 2)
    assert result == 2
    assert type(result) is int


def test_clamp_mixed_float_value_with_int_bound_returns_int_bound():
    result = clamp(0.5, 1, 2)
    assert result == 1
    assert type(result) is int


def test_clamp_comparable_non_numeric_values():
    assert clamp('m', 'a', 'f') == 'f'
    assert clamp('c', 'a', 'f') == 'c'


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------
# NOTE: the condition in ceil() is inverted: when `options` is supplied the
# function returns math.ceil(x) and ignores options entirely; when options is
# None it falls through to sorted(None) and raises TypeError. The bisect lines
# after that point are therefore unreachable. These tests pin current behavior.

def test_ceil_with_options_returns_math_ceil_of_x():
    result = ceil(3.5, options=[1.5, 2.5, 4, 6])
    assert result == 4
    assert type(result) is int


def test_ceil_with_options_ignores_option_values():
    assert ceil(3.5, options=[100]) == 4
    assert ceil(1.2, options=5) == 2


def test_ceil_with_empty_options_still_uses_math_ceil():
    assert ceil(2.1, options=[]) == 3


def test_ceil_integer_input_with_options_returns_same_integer():
    result = ceil(4, options=[1.5, 2.5, 4])
    assert result == 4
    assert type(result) is int


def test_ceil_negative_float_with_options_rounds_toward_positive_infinity():
    assert ceil(-1.5, options=[1]) == -1


def test_ceil_zero_with_options():
    assert ceil(0.0, options=()) == 0


def test_ceil_without_options_raises_type_error():
    with pytest.raises(TypeError):
        ceil(3.5)


def test_ceil_explicit_none_options_raises_type_error():
    with pytest.raises(TypeError):
        ceil(3.5, options=None)


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_without_options_returns_math_floor():
    result = floor(3.5)
    assert result == 3
    assert type(result) is int
    assert floor(-1.5) == -2
    assert floor(3) == 3
    assert floor(0.0) == 0


def test_floor_with_options_raises_when_an_option_is_at_or_below_x():
    with pytest.raises(ValueError, match=r"no floor options less than or equal to: 3\.5"):
        floor(3.5, options=[1.5, 2.5, 4, 6])


def test_floor_with_options_raises_when_x_equals_an_option():
    with pytest.raises(ValueError, match=r"no floor options less than or equal to: 2\.5"):
        floor(2.5, options=[1.5, 2.5, 4])


def test_floor_with_options_raises_when_x_above_all_options():
    with pytest.raises(ValueError, match=r"no floor options less than or equal to: 10"):
        floor(10, options=[1, 2, 3])


def test_floor_with_options_raises_for_exact_match_of_single_option():
    with pytest.raises(ValueError):
        floor(1, options=[1, 2])


def test_floor_below_smallest_option_returns_largest_option_current_behavior():
    # The raise condition is inverted (`if i:` rather than `if not i:`), so
    # when no option is <= x the function returns the largest option.
    assert floor(0, options=[1, 2]) == 2
    assert floor(-1, options=[1, 2]) == 2
    assert floor(0.5, options=[1]) == 1


def test_floor_with_options_sorts_before_selecting():
    # Unsorted input: sorted is [1, 3, 5], so options[-1] is 5.
    assert floor(0, options=[5, 1, 3]) == 5


def test_floor_with_tuple_and_generator_options():
    assert floor(0, options=(3, 1)) == 3
    assert floor(0, options=(x for x in [2, 4])) == 4


def test_floor_with_empty_options_and_x_below_zero_raises_index_error():
    with pytest.raises(IndexError):
        floor(0, options=[])


def test_floor_with_empty_options_and_positive_x_raises_index_error():
    with pytest.raises(IndexError):
        floor(5, options=[])


# ---------------------------------------------------------------------------
# Bits.__init__
# ---------------------------------------------------------------------------

def test_bits_default_is_zero_with_length_one():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_int_length_is_bit_length():
    assert Bits(1).len == 1
    assert Bits(2).len == 2
    assert Bits(5).len == 3
    assert Bits(255).len == 8
    assert Bits(256).len == 9


def test_bits_explicit_length_is_stored():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_zero_length_is_allowed_for_zero_value():
    b = Bits(0, 0)
    assert b.val == 0
    assert b.len == 0


def test_bits_value_equal_to_power_of_length_is_accepted():
    # The check is `val > 2 ** len_`, so val == 2 ** len_ is accepted.
    b = Bits(4, 2)
    assert b.val == 4
    assert b.len == 2


def test_bits_value_one_with_zero_length_is_accepted():
    b = Bits(1, 0)
    assert b.val == 1
    assert b.len == 0


def test_bits_value_exceeding_explicit_length_raises():
    with pytest.raises(ValueError, match="value 5 cannot be represented with 2 bits"):
        Bits(5, 2)


def test_bits_value_two_with_zero_length_raises():
    with pytest.raises(ValueError, match="value 2 cannot be represented with 0 bits"):
        Bits(2, 0)


def test_bits_negative_int_raises():
    with pytest.raises(ValueError, match="Bits cannot represent negative values"):
        Bits(-1)


def test_bits_negative_int_with_length_raises():
    with pytest.raises(ValueError, match="Bits cannot represent negative values"):
        Bits(-5, 8)


def test_bits_bool_is_rejected_as_bad_type():
    with pytest.raises(TypeError, match="initialized with bad type: bool"):
        Bits(True)


def test_bits_float_is_rejected_as_bad_type():
    with pytest.raises(TypeError, match="initialized with bad type: float"):
        Bits(1.5)


def test_bits_none_is_rejected_as_bad_type():
    with pytest.raises(TypeError, match="initialized with bad type: NoneType"):
        Bits(None)


def test_bits_dict_is_rejected_as_bad_type():
    with pytest.raises(TypeError, match="initialized with bad type: dict"):
        Bits({})


def test_bits_tuple_is_rejected_as_bad_type():
    with pytest.raises(TypeError, match="initialized with bad type: tuple"):
        Bits((1, 0))


def test_bits_list_of_bools_builds_binary_value():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_list_uses_truthiness_of_elements():
    b = Bits([2, 0, 0])
    assert b.val == 4
    assert b.len == 3


def test_bits_list_all_zero_keeps_length():
    b = Bits([0, 0, 0])
    assert b.val == 0
    assert b.len == 3


def test_bits_empty_list_gives_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_list_with_explicit_length():
    b = Bits([1, 0], 5)
    assert b.val == 2
    assert b.len == 5


def test_bits_bytes_binary_digits():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_bytes_hex_prefix():
    b = Bits(b'0x1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_empty_bytes_gives_zero_length():
    b = Bits(b'')
    assert b.val == 0
    assert b.len == 0


def test_bits_bytes_non_ascii_raises_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


def test_bits_binary_string_length_is_string_length():
    b = Bits('0001')
    assert b.val == 1
    assert b.len == 4


def test_bits_binary_string_value():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_empty_string_gives_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_hex_string_length_is_four_per_digit():
    b = Bits('0x1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_hex_string_ff_length_eight():
    b = Bits('0xFF')
    assert b.val == 255
    assert b.len == 8


def test_bits_hex_string_single_zero_digit():
    b = Bits('0x0')
    assert b.val == 0
    assert b.len == 4


def test_bits_hex_string_with_leading_zeros_keeps_length():
    b = Bits('0x0001')
    assert b.val == 1
    assert b.len == 16


def test_bits_hex_prefix_without_digits_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0x')


def test_bits_uppercase_hex_prefix_is_not_recognised_as_hex():
    with pytest.raises(ValueError):
        Bits('0X1F')


def test_bits_non_binary_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_string_with_minus_sign_hits_negative_check():
    with pytest.raises(ValueError, match="Bits cannot represent negative values"):
        Bits('-1')


def test_bits_hex_string_with_explicit_length_overrides_computed_length():
    b = Bits('0x1F', len_=12)
    assert b.val == 31
    assert b.len == 12


def test_bits_hex_string_value_too_big_for_explicit_length_raises():
    with pytest.raises(ValueError, match="value 31 cannot be represented with 4 bits"):
        Bits('0x1F', len_=4)


def test_bits_binary_string_with_explicit_length():
    b = Bits('101', len_=8)
    assert b.val == 5
    assert b.len == 8


# ---------------------------------------------------------------------------
# Bits.__getitem__
# ---------------------------------------------------------------------------

def test_getitem_int_index_reads_bits_from_most_significant_end():
    b = Bits('101')
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True


def test_getitem_int_index_with_leading_zeros():
    b = Bits(5, 8)  # '00000101'
    assert b[0] is False
    assert b[5] is True
    assert b[6] is False
    assert b[7] is True


def test_getitem_single_bit_zero():
    assert Bits(0)[0] is False


def test_getitem_index_equal_to_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits('101')[3]


def test_getitem_index_past_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits(0)[1]
    with pytest.raises(IndexError):
        Bits('101')[100]


def test_getitem_negative_index_returns_false_current_behavior():
    # Negative indices are not wrapped; they compute a shift >= len, which
    # always masks to zero, so every negative index yields False.
    assert Bits('111')[-1] is False
    assert Bits('111')[-3] is False
    assert Bits('1')[-1] is False


def test_getitem_bool_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('101')[True]


def test_getitem_str_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('101')['a']


def test_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('101')[1.0]


def test_getitem_slice_returns_bits_of_selected_characters():
    result = Bits('101')[0:2]
    assert isinstance(result, Bits)
    assert result == Bits('10')


def test_getitem_open_ended_slice():
    assert Bits('101')[1:] == Bits('01')
    assert Bits('101')[:] == Bits('101')


def test_getitem_slice_from_longer_value():
    assert Bits('1100')[1:3] == Bits('10')


def test_getitem_slice_preserves_leading_zeros_in_result():
    assert Bits(5, 8)[2:6] == Bits('0001')


def test_getitem_empty_slice_gives_zero_length_bits():
    result = Bits('0101')[0:0]
    assert result.val == 0
    assert result.len == 0


def test_getitem_reversed_slice():
    assert Bits('0101')[::-1] == Bits('1010')


# ---------------------------------------------------------------------------
# Bits.__len__
# ---------------------------------------------------------------------------

def test_len_returns_bit_length():
    assert len(Bits('101')) == 3
    assert len(Bits(5, 8)) == 8


def test_len_of_default_and_empty_bits():
    assert len(Bits()) == 1
    assert len(Bits('')) == 0


# ---------------------------------------------------------------------------
# Bits.__eq__ / __ne__
# ---------------------------------------------------------------------------

def test_eq_same_value_and_length_is_true():
    assert Bits('101') == Bits(5)
    assert Bits(0) == Bits('0')


def test_eq_same_value_different_length_is_false():
    assert (Bits('0101') == Bits(5)) is False
    assert (Bits(5, 8) == Bits('101')) is False


def test_eq_empty_and_default_bits_differ_in_length():
    assert (Bits('') == Bits()) is False


def test_ne_is_inverse_of_eq():
    assert (Bits(5) != Bits(5, 8)) is True
    assert (Bits(5) != Bits(5)) is False


def test_eq_with_non_bits_returns_not_implemented_and_is_false():
    assert Bits(5).__eq__(5) is NotImplemented
    assert (Bits(5) == 5) is False
    assert (Bits(5) != 5) is True


def test_eq_subclass_is_not_equal_to_base_class():
    assert (_SubBits(5) == Bits(5)) is False
    assert (Bits(5) == _SubBits(5)) is False


# ---------------------------------------------------------------------------
# Bits.__hash__
# ---------------------------------------------------------------------------

def test_hash_is_hash_of_value():
    assert hash(Bits(5)) == hash(5)


def test_hash_equal_for_same_value_regardless_of_length():
    assert hash(Bits('0101')) == hash(Bits('101'))


def test_set_keeps_values_with_different_lengths_distinct():
    s = {Bits('101'), Bits('0101')}
    assert len(s) == 2


def test_set_membership_uses_value_and_length():
    assert Bits(5) in {Bits('101')}
    assert Bits(5, 8) not in {Bits('101')}


# ---------------------------------------------------------------------------
# Bits.__or__ / __and__
# ---------------------------------------------------------------------------

def test_or_combines_bits_and_uses_max_length():
    result = Bits('101') | Bits('010')
    assert result == Bits('111')


def test_or_different_lengths_uses_longer_length():
    result = Bits('1') | Bits('10000')
    assert result.as_int() == 17
    assert result.len == 5


def test_or_zero_values_keep_max_length():
    result = Bits(0, 2) | Bits(0, 4)
    assert result.val == 0
    assert result.len == 4


def test_or_with_non_bits_raises_type_error():
    assert Bits(5).__or__(5) is NotImplemented
    with pytest.raises(TypeError):
        Bits(5) | 5


def test_and_masks_bits_and_uses_max_length():
    result = Bits('110') & Bits('101')
    assert result == Bits('100')


def test_and_different_lengths_keeps_longer_length():
    result = Bits('1111') & Bits('11')
    assert result.as_int() == 3
    assert result.len == 4
    assert result.as_bin() == '0011'


def test_and_with_zero_keeps_max_length():
    result = Bits('11') & Bits('0')
    assert result.val == 0
    assert result.len == 2


def test_and_with_non_bits_raises_type_error():
    assert Bits(5).__and__(5) is NotImplemented
    with pytest.raises(TypeError):
        Bits(5) & 5


# ---------------------------------------------------------------------------
# Bits.__lshift__ / __rshift__
# ---------------------------------------------------------------------------

def test_lshift_increases_value_and_length():
    result = Bits('101') << 2
    assert result.val == 20
    assert result.len == 5
    assert result.as_bin() == '10100'


def test_lshift_by_zero_is_identity():
    result = Bits(1) << 0
    assert result.val == 1
    assert result.len == 1


def test_lshift_single_bit_pads_with_zeros():
    result = Bits('1') << 3
    assert result.val == 8
    assert result.len == 4
    assert result.as_bin() == '1000'


def test_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits(5) << -1


def test_lshift_non_int_count_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) << 1.5


def test_rshift_drops_low_bits_and_shortens_length():
    result = Bits('1010') >> 1
    assert result.val == 5
    assert result.len == 3
    assert result == Bits('101')


def test_rshift_by_zero_is_identity():
    result = Bits('1010') >> 0
    assert result.val == 10
    assert result.len == 4


def test_rshift_by_full_length_gives_zero_length():
    result = Bits('1010') >> 4
    assert result.val == 0
    assert result.len == 0


def test_rshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits('1010') >> -1


# ---------------------------------------------------------------------------
# Bits.as_list / as_bin / as_hex / as_int / as_bytes
# ---------------------------------------------------------------------------

def test_as_list_returns_bools_msb_first():
    result = Bits('101').as_list()
    assert result == [True, False, True]
    assert all(type(x) is bool for x in result)


def test_as_list_includes_leading_zeros():
    assert Bits(5, 8).as_list() == [False, False, False, False, False, True, False, True]


def test_as_list_of_zero_default_bits():
    assert Bits(0).as_list() == [False]


def test_as_bin_returns_binary_string_of_length():
    assert Bits('101').as_bin() == '101'
    assert Bits('0001').as_bin() == '0001'
    assert Bits(5, 8).as_bin() == '00000101'
    assert Bits(255).as_bin() == '11111111'


def test_as_bin_zero_default_is_single_digit():
    assert Bits(0).as_bin() == '0'


def test_as_bin_zero_with_length_two():
    assert Bits(0, 2).as_bin() == '00'


def test_as_hex_pads_to_whole_bytes_and_is_uppercase():
    assert Bits(255).as_hex() == 'FF'
    assert Bits(5).as_hex() == '05'
    assert Bits(0).as_hex() == '00'
    assert Bits('0xab').as_hex() == 'AB'


def test_as_hex_length_twelve_pads_to_four_digits():
    assert Bits(0x0A, 12).as_hex() == '000A'


def test_as_hex_length_nine_pads_to_four_digits():
    assert Bits(256, 9).as_hex() == '0100'


def test_as_hex_length_twenty_pads_to_six_digits():
    assert Bits(0xABCDE, 20).as_hex() == '0ABCDE'


def test_as_hex_length_sixteen_from_hex_string():
    assert Bits('0x1234').as_hex() == '1234'


def test_as_int_returns_stored_value():
    assert Bits('101').as_int() == 5
    assert Bits(0).as_int() == 0
    assert Bits(5, 8).as_int() == 5


def test_as_bytes_single_byte():
    assert Bits(255).as_bytes() == b'\xff'
    assert Bits(5).as_bytes() == b'\x05'
    assert Bits(0).as_bytes() == b'\x00'


def test_as_bytes_multi_byte():
    assert Bits('0x0102').as_bytes() == b'\x01\x02'


def test_as_bytes_twelve_bit_value_pads_to_two_bytes():
    assert Bits(0x0A, 12).as_bytes() == b'\x00\x0a'


# ---------------------------------------------------------------------------
# Bits classmethods
# ---------------------------------------------------------------------------

def test_from_list_builds_bits():
    b = Bits.from_list([True, False, True])
    assert b == Bits(5)
    assert b.len == 3


def test_from_list_empty_gives_zero_length():
    b = Bits.from_list([])
    assert b.val == 0
    assert b.len == 0


def test_from_list_preserves_subclass():
    assert isinstance(_SubBits.from_list([1]), _SubBits)


def test_from_bin_from_string():
    b = Bits.from_bin('101')
    assert b == Bits(5)


def test_from_bin_keeps_leading_zeros_in_length():
    b = Bits.from_bin('0101')
    assert b.val == 5
    assert b.len == 4


def test_from_bin_from_bytes():
    b = Bits.from_bin(b'0101')
    assert b.val == 5
    assert b.len == 4


def test_from_bin_empty_string_gives_zero_length():
    b = Bits.from_bin('')
    assert b.val == 0
    assert b.len == 0


def test_from_bin_invalid_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits.from_bin('12')


def test_from_hex_without_prefix_is_prefixed_automatically():
    b = Bits.from_hex('1F')
    assert b == Bits('0x1F')
    assert b.val == 31
    assert b.len == 8


def test_from_hex_with_prefix_is_unchanged():
    b = Bits.from_hex('0x1F')
    assert b.val == 31
    assert b.len == 8


def test_from_hex_from_bytes():
    b = Bits.from_hex(b'ff')
    assert b.as_int() == 255
    assert b.len == 8


def test_from_hex_keeps_leading_zero_digits():
    b = Bits.from_hex('0001')
    assert b.val == 1
    assert b.len == 16


def test_from_hex_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_from_hex_uppercase_prefix_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('0X1F')


def test_from_int_without_length():
    assert Bits.from_int(5) == Bits(5)
    assert Bits.from_int(0).len == 1


def test_from_int_with_length():
    b = Bits.from_int(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_from_int_negative_raises_value_error():
    with pytest.raises(ValueError, match="Bits cannot represent negative values"):
        Bits.from_int(-1)


def test_from_int_value_too_large_for_length_raises_value_error():
    with pytest.raises(ValueError, match="value 5 cannot be represented with 2 bits"):
        Bits.from_int(5, 2)


def test_from_bytes_multi_byte():
    b = Bits.from_bytes(b'\x01\x02')
    assert b.val == 258
    assert b.len == 16


def test_from_bytes_single_byte():
    b = Bits.from_bytes(b'\xff')
    assert b == Bits(255)
    assert b.len == 8


def test_from_bytes_zero_byte_keeps_length_eight():
    b = Bits.from_bytes(b'\x00')
    assert b.val == 0
    assert b.len == 8


def test_from_bytes_round_trip_preserves_leading_zero_byte():
    assert Bits.from_bytes(b'\x00\x0a').as_bytes() == b'\x00\x0a'


def test_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')


def test_from_classmethods_on_subclass_return_subclass_instances():
    assert isinstance(_SubBits.from_bin('101'), _SubBits)
    assert isinstance(_SubBits.from_hex('1F'), _SubBits)
    assert isinstance(_SubBits.from_int(5), _SubBits)
    assert isinstance(_SubBits.from_bytes(b'\x01'), _SubBits)


# ---------------------------------------------------------------------------
# Bits.__repr__ and slots
# ---------------------------------------------------------------------------

def test_repr_shows_class_name_and_binary_string():
    assert repr(Bits('101')) == "Bits('101')"


def test_repr_includes_padding_from_length():
    assert repr(Bits(5, 8)) == "Bits('00000101')"


def test_repr_of_default_bits():
    assert repr(Bits()) == "Bits('0')"


def test_repr_uses_subclass_name():
    assert repr(_SubBits(5)) == "_SubBits('101')"


def test_bits_uses_slots_and_rejects_new_attributes():
    b = Bits(1)
    assert not hasattr(b, '__dict__')
    with pytest.raises(AttributeError):
        b.extra = 1
