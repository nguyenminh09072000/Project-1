import boltons.mathutils
import pytest

from boltons.mathutils import Bits, ceil, clamp, floor


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_is_unchanged():
    assert clamp(1.0, 0, 5) == 1.0
    assert type(clamp(1.0, 0, 5)) is float


def test_clamp_value_below_lower_returns_lower():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_value_above_upper_returns_upper():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert type(result) is int


def test_clamp_only_upper_bound_given_uses_default_lower():
    assert clamp(123, upper=5) == 5
    assert clamp(-123, upper=5) == -123


def test_clamp_no_bounds_returns_value_unchanged():
    assert clamp(5) == 5
    assert clamp(-7.5) == -7.5


def test_clamp_value_equal_to_lower_bound():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound():
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_bounds_returns_that_bound():
    assert clamp(3, 5, 5) == 5
    assert clamp(9, 5, 5) == 5
    assert clamp(5, 5, 5) == 5


def test_clamp_upper_below_lower_raises_value_error():
    with pytest.raises(ValueError, match="expected upper bound"):
        clamp(1, 5, 0)


def test_clamp_mixed_int_and_float_types():
    assert clamp(2, 0.5, 2.5) == 2
    assert clamp(3, 0.5, 2.5) == 2.5


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------

def test_ceil_without_options_returns_mathematical_ceiling():
    assert ceil(3.2) == 4
    assert type(ceil(3.2)) is int


def test_ceil_without_options_negative_value():
    assert ceil(-3.2) == -3


def test_ceil_without_options_integer_input_unchanged():
    assert ceil(4) == 4


def test_ceil_with_options_returns_smallest_option_at_or_above():
    options = [1.5, 2.5, 4, 6, 10, 25, 35, 50]
    assert ceil(2.2, options=options) == 2.5
    assert ceil(3.5, options=options) == 4


def test_ceil_with_options_exact_match_returns_same_option():
    options = [1.5, 2.5, 4, 6, 10, 25, 35, 50]
    assert ceil(4, options=options) == 4
    assert ceil(2.5, options=options) == 2.5


def test_ceil_with_options_value_below_smallest_returns_smallest():
    options = [1.5, 2.5, 4]
    assert ceil(1, options=options) == 1.5
    assert ceil(-100, options=options) == 1.5


def test_ceil_with_options_value_equal_to_largest_returns_largest():
    options = [1.5, 2.5, 4]
    assert ceil(4, options=options) == 4


def test_ceil_with_options_value_above_largest_raises():
    options = [1.5, 2.5, 4]
    with pytest.raises(ValueError, match="no ceil options"):
        ceil(4.1, options=options)


def test_ceil_with_empty_options_raises():
    with pytest.raises(ValueError, match="no ceil options"):
        ceil(1, options=[])


def test_ceil_with_unsorted_options_sorts_them():
    assert ceil(3.5, options=[50, 4, 1.5, 2.5]) == 4


def test_ceil_with_generator_options():
    assert ceil(3, options=(x for x in [5, 1, 4])) == 4


def test_ceil_with_duplicate_options():
    assert ceil(2, options=[1, 2, 2, 3]) == 2


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_without_options_returns_mathematical_floor():
    assert floor(3.7) == 3
    assert type(floor(3.7)) is int


def test_floor_without_options_negative_value():
    assert floor(-3.2) == -4


def test_floor_without_options_integer_input_unchanged():
    assert floor(4) == 4


def test_floor_with_options_returns_largest_option_at_or_below():
    options = [1.5, 2.5, 4, 6, 10, 25, 35, 50]
    assert floor(3.5, options=options) == 2.5
    assert floor(2.5, options=options) == 2.5


def test_floor_with_options_value_equal_to_smallest_returns_smallest():
    options = [1.5, 2.5, 4]
    assert floor(1.5, options=options) == 1.5


def test_floor_with_options_value_above_largest_returns_largest():
    options = [1.5, 2.5, 4, 6, 10, 25, 35, 50]
    assert floor(100, options=options) == 50


def test_floor_with_options_value_below_smallest_raises():
    options = [1.5, 2.5, 4]
    with pytest.raises(ValueError, match="no floor options"):
        floor(1.0, options=options)


def test_floor_with_empty_options_raises():
    with pytest.raises(ValueError, match="no floor options"):
        floor(1, options=[])


def test_floor_with_unsorted_options_sorts_them():
    assert floor(3.5, options=[50, 1.5, 4, 2.5, 6]) == 2.5


def test_floor_with_generator_options():
    assert floor(3, options=(x for x in [5, 1, 2])) == 2


# ---------------------------------------------------------------------------
# Bits: construction
# ---------------------------------------------------------------------------

def test_bits_default_is_zero_with_one_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_from_int_length_is_minimal_bit_length():
    b = Bits(5)
    assert b.val == 5
    assert b.len == 3


def test_bits_from_int_with_explicit_length():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_from_int_zero_with_explicit_length():
    b = Bits(0, 4)
    assert b.val == 0
    assert b.len == 4


def test_bits_from_binary_string():
    b = Bits('1010')
    assert b.val == 10
    assert b.len == 4


def test_bits_from_binary_string_with_leading_zeros_keeps_length():
    b = Bits('0011')
    assert b.val == 3
    assert b.len == 4


def test_bits_from_binary_string_explicit_length_overrides_string_length():
    b = Bits('101', 5)
    assert b.val == 5
    assert b.len == 5


def test_bits_from_empty_string_is_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_from_bytes_binary_text():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_from_list_uses_truthiness():
    b = Bits([1, 0, 1, 1])
    assert b.val == 11
    assert b.len == 4


def test_bits_from_all_false_list_keeps_length():
    b = Bits([False, False])
    assert b.val == 0
    assert b.len == 2


def test_bits_from_empty_list_is_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_from_hex_string_length_is_four_per_digit():
    b = Bits('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_string_with_explicit_length():
    b = Bits('0xff', 16)
    assert b.val == 255
    assert b.len == 16


def test_bits_from_hex_bytes():
    b = Bits(b'0x1f')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_hex_string_with_leading_zero_digit():
    b = Bits('0x0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_negative_int_raises_value_error():
    with pytest.raises(ValueError, match="negative"):
        Bits(-1)


def test_bits_negative_binary_string_raises_value_error():
    with pytest.raises(ValueError, match="negative"):
        Bits('-1')


def test_bits_float_raises_type_error():
    with pytest.raises(TypeError, match="bad type: float"):
        Bits(1.5)


def test_bits_none_raises_type_error():
    with pytest.raises(TypeError, match="bad type: NoneType"):
        Bits(None)


def test_bits_tuple_raises_type_error():
    with pytest.raises(TypeError, match="bad type: tuple"):
        Bits((1, 0))


def test_bits_invalid_binary_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits('12')


def test_bits_non_binary_text_raises_value_error():
    with pytest.raises(ValueError):
        Bits('abc')


def test_bits_value_too_large_for_explicit_length_raises():
    with pytest.raises(ValueError, match="cannot be represented with 3 bits"):
        Bits(8, 3)


def test_bits_value_largest_for_length_is_accepted():
    b = Bits(7, 3)
    assert b.val == 7
    assert b.len == 3


def test_bits_value_one_too_big_for_length_four_raises():
    with pytest.raises(ValueError, match="cannot be represented with 4 bits"):
        Bits(16, 4)


def test_bits_value_too_large_for_zero_length_raises():
    with pytest.raises(ValueError):
        Bits(1, 0)


def test_bits_slots_restrict_attributes():
    assert Bits.__slots__ == ('val', 'len')
    b = Bits(1)
    with pytest.raises(AttributeError):
        b.extra = 1


def test_bits_is_documented_as_immutable():
    b = Bits(1)
    with pytest.raises(AttributeError):
        b.val = 3


# ---------------------------------------------------------------------------
# Bits: indexing and length
# ---------------------------------------------------------------------------

def test_bits_len_returns_length():
    assert len(Bits('1011')) == 4
    assert len(Bits(0, 5)) == 5


def test_bits_getitem_int_is_msb_first():
    b = Bits('1011')
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True
    assert b[3] is True


def test_bits_getitem_returns_bool_type():
    b = Bits('10')
    assert type(b[0]) is bool
    assert type(b[1]) is bool


def test_bits_getitem_index_equal_to_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits('1011')[4]


def test_bits_getitem_index_on_empty_raises_index_error():
    with pytest.raises(IndexError):
        Bits('')[0]


def test_bits_getitem_negative_index_counts_from_end():
    b = Bits('1011')
    assert b[-1] is True
    assert b[-2] is True
    assert b[-3] is False


def test_bits_getitem_negative_index_beyond_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits('1011')[-5]


def test_bits_getitem_slice_returns_bits_of_selected_range():
    b = Bits('1011')[0:2]
    assert isinstance(b, Bits)
    assert b.val == 2
    assert b.len == 2


def test_bits_getitem_slice_to_end():
    b = Bits('1011')[1:]
    assert b.val == 3
    assert b.len == 3


def test_bits_getitem_slice_with_step():
    b = Bits('1011')[::2]
    assert b.val == 3
    assert b.len == 2


def test_bits_getitem_empty_slice_is_zero_length():
    b = Bits('1011')[2:2]
    assert b.val == 0
    assert b.len == 0


def test_bits_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('1011')['a']


def test_bits_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('1011')[1.0]


# ---------------------------------------------------------------------------
# Bits: equality and hashing
# ---------------------------------------------------------------------------

def test_bits_equal_values_and_lengths_compare_equal():
    assert Bits(5) == Bits(5)
    assert Bits('101') == Bits(5)


def test_bits_same_value_different_length_not_equal():
    assert (Bits('0101') == Bits('101')) is False


def test_bits_different_values_not_equal():
    assert Bits(5) != Bits(6)


def test_bits_compare_with_non_bits_is_false():
    assert (Bits(5) == 5) is False
    assert (Bits(5) == '101') is False


def test_bits_hash_of_equal_objects_matches():
    assert hash(Bits(5)) == hash(Bits(5))


def test_bits_hash_is_hash_of_value():
    assert hash(Bits('101')) == hash(5)


def test_bits_usable_in_set_deduplicates_equal_values():
    assert len({Bits(5), Bits('101'), Bits(6)}) == 2


# ---------------------------------------------------------------------------
# Bits: bitwise operators and shifts
# ---------------------------------------------------------------------------

def test_bits_or_combines_bits_and_uses_max_length():
    result = Bits('1010') | Bits('0101')
    assert isinstance(result, Bits)
    assert result.val == 15
    assert result.len == 4


def test_bits_or_with_shorter_operand_pads_to_longer_length():
    result = Bits('10') | Bits('0001')
    assert result.val == 3
    assert result.len == 4
    assert result.as_bin() == '0011'


def test_bits_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_bits_and_masks_bits_and_uses_max_length():
    result = Bits('1100') & Bits('1010')
    assert result.val == 8
    assert result.len == 4


def test_bits_and_with_shorter_operand_keeps_max_length():
    result = Bits('11') & Bits('1')
    assert result.val == 1
    assert result.len == 2
    assert result.as_bin() == '01'


def test_bits_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) & 1


def test_bits_lshift_shifts_value_and_grows_length():
    result = Bits('101') << 2
    assert result.val == 20
    assert result.len == 5
    assert result.as_bin() == '10100'


def test_bits_lshift_by_zero_is_unchanged():
    result = Bits('101') << 0
    assert result.val == 5
    assert result.len == 3


def test_bits_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits('101') << -1


def test_bits_rshift_shifts_value_and_shrinks_length():
    result = Bits('1010') >> 2
    assert result.val == 2
    assert result.len == 2
    assert result.as_bin() == '10'


def test_bits_rshift_by_one_from_odd_value():
    result = Bits('101') >> 1
    assert result.val == 2
    assert result.len == 2


def test_bits_rshift_by_full_length_gives_zero_length():
    result = Bits('1111') >> 4
    assert result.val == 0
    assert result.len == 0


# ---------------------------------------------------------------------------
# Bits: conversions
# ---------------------------------------------------------------------------

def test_bits_as_list_returns_bools_msb_first():
    assert Bits('101').as_list() == [True, False, True]


def test_bits_as_list_pads_to_length():
    assert Bits(0, 3).as_list() == [False, False, False]


def test_bits_as_list_empty():
    assert Bits('').as_list() == []


def test_bits_as_bin_pads_to_length():
    assert Bits(5, 8).as_bin() == '00000101'


def test_bits_as_bin_minimal_length():
    assert Bits('101').as_bin() == '101'


def test_bits_as_bin_zero_default_length():
    assert Bits(0).as_bin() == '0'


def test_bits_as_hex_single_byte_padded():
    assert Bits(5, 8).as_hex() == '05'


def test_bits_as_hex_partial_byte_rounds_up_to_full_byte():
    assert Bits('101').as_hex() == '05'


def test_bits_as_hex_two_bytes_uppercase():
    assert Bits(0x1234).as_hex() == '1234'
    assert Bits(0xff, 8).as_hex() == 'FF'


def test_bits_as_hex_twelve_bits_uses_two_bytes():
    assert Bits(0x1ff, 12).as_hex() == '01FF'


def test_bits_as_hex_from_hex_string():
    assert Bits('0x1234').as_hex() == '1234'


def test_bits_as_int_returns_value():
    assert Bits(7).as_int() == 7
    assert type(Bits(7).as_int()) is int


def test_bits_as_bytes_two_bytes():
    assert Bits(0x1234).as_bytes() == b'\x12\x34'


def test_bits_as_bytes_single_byte():
    assert Bits(5, 8).as_bytes() == b'\x05'


def test_bits_as_bytes_from_hex_string():
    assert Bits('0xff').as_bytes() == b'\xff'


def test_bits_repr_shows_class_and_binary():
    assert repr(Bits('1010')) == "Bits('1010')"


def test_bits_repr_zero():
    assert repr(Bits(0)) == "Bits('0')"


def test_bits_repr_pads_to_length():
    assert repr(Bits(5, 8)) == "Bits('00000101')"


# ---------------------------------------------------------------------------
# Bits: classmethod constructors
# ---------------------------------------------------------------------------

def test_bits_from_list_classmethod():
    b = Bits.from_list([True, False, True])
    assert b == Bits(5)
    assert b.len == 3


def test_bits_from_bin_classmethod_string():
    b = Bits.from_bin('1010')
    assert b.val == 10
    assert b.len == 4


def test_bits_from_bin_classmethod_bytes():
    b = Bits.from_bin(b'1010')
    assert b.val == 10
    assert b.len == 4


def test_bits_from_hex_without_prefix():
    b = Bits.from_hex('ff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_with_prefix():
    b = Bits.from_hex('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_bytes_input():
    b = Bits.from_hex(b'ff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_single_digit_has_four_bits():
    b = Bits.from_hex('f')
    assert b.val == 15
    assert b.len == 4


def test_bits_from_hex_uppercase_digits():
    b = Bits.from_hex('1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_int_classmethod_minimal_length():
    b = Bits.from_int(5)
    assert b.val == 5
    assert b.len == 3


def test_bits_from_int_classmethod_explicit_length():
    b = Bits.from_int(5, 8)
    assert b.val == 5
    assert b.len == 8
    assert b.as_hex() == '05'


def test_bits_from_int_classmethod_value_too_large_raises():
    with pytest.raises(ValueError):
        Bits.from_int(5, 2)


def test_bits_from_bytes_classmethod_two_bytes():
    b = Bits.from_bytes(b'\x12\x34')
    assert b.val == 0x1234
    assert b.len == 16


def test_bits_from_bytes_classmethod_single_byte():
    b = Bits.from_bytes(b'\x05')
    assert b.val == 5
    assert b.len == 8


def test_bits_bytes_round_trip_preserves_leading_zero_byte():
    data = b'\x00\x01'
    assert Bits.from_bytes(data).as_bytes() == data


def test_bits_bytes_round_trip_preserves_data():
    data = b'\xde\xad\xbe\xef'
    assert Bits.from_bytes(data).as_bytes() == data


def test_bits_list_round_trip():
    flags = [True, False, False, True]
    assert Bits.from_list(flags).as_list() == flags
