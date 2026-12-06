import pytest

from boltons.mathutils import clamp, ceil, floor, Bits


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_is_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_value_equal_to_lower_returns_lower():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_returns_upper():
    assert clamp(5, 0, 5) == 5


def test_clamp_missing_lower_uses_negative_infinity():
    assert clamp(-1e300, upper=5) == -1e300


def test_clamp_only_upper_clamps_large_values():
    assert clamp(123, upper=5) == 5


def test_clamp_default_bounds_return_value_unchanged():
    assert clamp(42) == 42
    assert clamp(-42) == -42


def test_clamp_equal_bounds_return_bound():
    assert clamp(3, 3, 3) == 3
    assert clamp(10, 3, 3) == 3


def test_clamp_upper_less_than_lower_raises_value_error():
    with pytest.raises(ValueError, match='expected upper bound'):
        clamp(1, 5, 0)


def test_clamp_mixed_int_and_float_bounds():
    assert clamp(7, 0.5, 2.5) == 2.5
    assert clamp(0, 0.5, 2.5) == 0.5


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------

def test_ceil_without_options_rounds_up_positive():
    assert ceil(3.2) == 4


def test_ceil_without_options_rounds_up_negative():
    assert ceil(-3.2) == -3


def test_ceil_without_options_integer_input_unchanged():
    assert ceil(4) == 4


def test_ceil_without_options_returns_int():
    assert isinstance(ceil(3.5), int)


_CABLE = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


def test_ceil_with_options_returns_next_option_up():
    assert ceil(3.5, options=_CABLE) == 4


def test_ceil_with_options_exact_match_returns_same_option():
    assert ceil(4, options=_CABLE) == 4


def test_ceil_with_options_below_smallest_returns_smallest():
    assert ceil(1.0, options=_CABLE) == 1.5


def test_ceil_with_options_equal_to_smallest_returns_smallest():
    assert ceil(1.5, options=_CABLE) == 1.5


def test_ceil_with_options_between_values_picks_upper_neighbour():
    assert ceil(26, options=_CABLE) == 35


def test_ceil_with_options_equal_to_largest_returns_largest():
    assert ceil(50, options=_CABLE) == 50


def test_ceil_with_options_unsorted_input_is_sorted_first():
    assert ceil(3.5, options=[50, 4, 2.5, 1.5]) == 4


def test_ceil_with_options_above_largest_raises_value_error():
    with pytest.raises(ValueError):
        ceil(100, options=_CABLE)


def test_ceil_with_empty_options_raises_value_error():
    with pytest.raises(ValueError):
        ceil(1, options=[])


def test_ceil_accepts_any_iterable_for_options():
    assert ceil(3.5, options=(x for x in [1, 4, 9])) == 4


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_without_options_rounds_down_positive():
    assert floor(3.7) == 3


def test_floor_without_options_rounds_down_negative():
    assert floor(-3.5) == -4


def test_floor_without_options_integer_input_unchanged():
    assert floor(4) == 4


def test_floor_without_options_returns_int():
    assert isinstance(floor(3.5), int)


def test_floor_with_options_returns_previous_option_down():
    assert floor(3.5, options=_CABLE) == 2.5


def test_floor_with_options_exact_match_returns_same_option():
    assert floor(2.5, options=_CABLE) == 2.5


def test_floor_with_options_equal_to_largest_returns_largest():
    assert floor(50, options=_CABLE) == 50


def test_floor_with_options_above_largest_returns_largest():
    assert floor(1000, options=_CABLE) == 50


def test_floor_with_options_unsorted_input_is_sorted_first():
    assert floor(3.5, options=[50, 4, 2.5, 1.5]) == 2.5


def test_floor_with_options_below_smallest_raises_value_error():
    with pytest.raises(ValueError):
        floor(1.0, options=_CABLE)


def test_floor_with_empty_options_raises_value_error():
    with pytest.raises(ValueError):
        floor(1, options=[])


# ---------------------------------------------------------------------------
# Bits construction
# ---------------------------------------------------------------------------

def test_bits_default_is_single_zero_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_int_length_is_minimal_bit_width():
    b = Bits(5)
    assert b.val == 5
    assert b.len == 3


def test_bits_int_power_of_two_needs_one_more_bit():
    assert Bits(8).len == 4


def test_bits_int_explicit_length_overrides_minimal():
    b = Bits(5, len_=6)
    assert b.val == 5
    assert b.len == 6


def test_bits_int_explicit_length_positional():
    assert Bits(5, 8).len == 8


def test_bits_int_fits_exact_length():
    b = Bits(7, 3)
    assert b.val == 7
    assert b.len == 3


def test_bits_int_too_large_for_length_raises_value_error():
    with pytest.raises(ValueError):
        Bits(8, 3)


def test_bits_int_just_too_large_for_length_raises_value_error():
    with pytest.raises(ValueError):
        Bits(4, 2)


def test_bits_negative_int_raises_value_error():
    with pytest.raises(ValueError, match='negative'):
        Bits(-1)


def test_bits_from_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_from_list_of_truthy_ints():
    b = Bits([0, 1, 1])
    assert b.val == 3
    assert b.len == 3


def test_bits_from_empty_list_is_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_from_bin_string():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_bin_string_keeps_leading_zeros_in_length():
    b = Bits('0011')
    assert b.val == 3
    assert b.len == 4


def test_bits_from_bin_string_explicit_length():
    b = Bits('101', 5)
    assert b.val == 5
    assert b.len == 5


def test_bits_from_empty_string_is_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_from_bytes_decodes_as_bin_string():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_hex_string_length_is_four_bits_per_digit():
    b = Bits('0x1f')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_hex_string_explicit_length_overrides():
    b = Bits('0x1f', 10)
    assert b.val == 31
    assert b.len == 10


def test_bits_from_hex_string_too_large_for_length_raises():
    with pytest.raises(ValueError):
        Bits('0x1f', 4)


def test_bits_from_invalid_bin_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_float_raises_type_error():
    with pytest.raises(TypeError, match='float'):
        Bits(1.5)


def test_bits_none_raises_type_error():
    with pytest.raises(TypeError):
        Bits(None)


# ---------------------------------------------------------------------------
# Bits indexing and len
# ---------------------------------------------------------------------------

def test_bits_len_matches_len_attribute():
    assert len(Bits(5)) == 3
    assert len(Bits(5, 8)) == 8


def test_bits_getitem_int_index_returns_msb_first():
    b = Bits(5)  # '101'
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True


def test_bits_getitem_returns_bool_type():
    assert type(Bits(5)[0]) is bool
    assert type(Bits(5)[1]) is bool


def test_bits_getitem_padded_leading_zero():
    b = Bits(1, 4)  # '0001'
    assert b[0] is False
    assert b[3] is True


def test_bits_getitem_index_equal_to_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits(5)[3]


def test_bits_getitem_negative_index_counts_from_end():
    b = Bits(5)  # '101'
    assert b[-1] is True
    assert b[-2] is False
    assert b[-3] is True


def test_bits_getitem_negative_index_past_start_raises_index_error():
    with pytest.raises(IndexError):
        Bits(5)[-4]


def test_bits_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)['a']


def test_bits_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)[1.0]


def test_bits_getitem_slice_returns_bits():
    result = Bits(5)[0:2]
    assert isinstance(result, Bits)
    assert result.val == 2
    assert result.len == 2


def test_bits_getitem_slice_preserves_leading_zero_in_length():
    result = Bits(5)[1:]  # '01'
    assert result.val == 1
    assert result.len == 2


def test_bits_getitem_slice_with_negative_step_reverses():
    result = Bits(6)[::-1]  # '110' -> '011'
    assert result == Bits('011')
    assert result.val == 3
    assert result.len == 3


def test_bits_getitem_full_slice_equals_original_bits():
    assert Bits(5, 6)[:] == Bits(5, 6)


# ---------------------------------------------------------------------------
# Bits equality and hashing
# ---------------------------------------------------------------------------

def test_bits_eq_same_value_and_length():
    assert (Bits(5) == Bits(5)) is True


def test_bits_eq_different_value_is_false():
    assert (Bits(5) == Bits(6)) is False


def test_bits_eq_same_value_different_length_is_false():
    assert (Bits(1, 1) == Bits(1, 2)) is False


def test_bits_eq_against_non_bits_is_false():
    assert (Bits(5) == 5) is False
    assert (Bits(5) == '101') is False


def test_bits_ne_against_non_bits_is_true():
    assert (Bits(5) != 5) is True


def test_bits_ne_same_value_is_false():
    assert (Bits(5) != Bits(5)) is False


def test_bits_hash_equals_hash_of_int_value():
    assert hash(Bits(5)) == hash(5)


def test_bits_equal_objects_have_equal_hashes():
    assert hash(Bits(5, 6)) == hash(Bits(5, 6))


def test_bits_usable_in_set_deduplicates_equal_values():
    assert len({Bits(5), Bits(5)}) == 1


# ---------------------------------------------------------------------------
# Bits bitwise operators
# ---------------------------------------------------------------------------

def test_bits_or_combines_values_and_takes_max_length():
    r = Bits(5) | Bits(2)  # 101 | 010
    assert r.val == 7
    assert r.len == 3


def test_bits_or_uses_longer_operand_length():
    r = Bits(5) | Bits(2, 4)
    assert r.val == 7
    assert r.len == 4
    assert r.as_bin() == '0111'


def test_bits_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_bits_and_masks_values_and_takes_max_length():
    r = Bits(6) & Bits(3)  # 110 & 011
    assert r.val == 2
    assert r.len == 3
    assert r.as_bin() == '010'


def test_bits_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) & 3


# ---------------------------------------------------------------------------
# Bits shifts
# ---------------------------------------------------------------------------

def test_bits_lshift_increases_value_and_length():
    r = Bits(5) << 2
    assert r.val == 20
    assert r.len == 5
    assert r.as_bin() == '10100'


def test_bits_lshift_zero_is_identity():
    assert Bits(5) << 0 == Bits(5)


def test_bits_rshift_decreases_value_and_length():
    r = Bits(5) >> 1
    assert r.val == 2
    assert r.len == 2
    assert r.as_bin() == '10'


def test_bits_rshift_to_zero_length():
    r = Bits(5) >> 3
    assert r.val == 0
    assert r.len == 0


# ---------------------------------------------------------------------------
# Bits conversions
# ---------------------------------------------------------------------------

def test_bits_as_list_returns_bools_msb_first():
    assert Bits(5).as_list() == [True, False, True]


def test_bits_as_list_includes_padding():
    assert Bits(5, 5).as_list() == [False, False, True, False, True]


def test_bits_as_list_elements_are_bool():
    assert all(type(x) is bool for x in Bits(5).as_list())


def test_bits_as_bin_unpadded():
    assert Bits(5).as_bin() == '101'


def test_bits_as_bin_padded_to_length():
    assert Bits(5, 6).as_bin() == '000101'


def test_bits_as_bin_zero_single_bit():
    assert Bits(0).as_bin() == '0'


def test_bits_as_hex_single_byte_padded_to_two_digits():
    assert Bits(5).as_hex() == '05'


def test_bits_as_hex_uppercase_digits():
    assert Bits(31, 8).as_hex() == '1F'


def test_bits_as_hex_nine_bits_uses_four_digits():
    assert Bits(511, 9).as_hex() == '01FF'


def test_bits_as_hex_zero():
    assert Bits(0).as_hex() == '00'


def test_bits_as_int_returns_value():
    assert Bits('0x1f').as_int() == 31
    assert Bits(5).as_int() == 5


def test_bits_as_bytes_single_byte():
    assert Bits(31, 8).as_bytes() == b'\x1f'


def test_bits_as_bytes_two_bytes_with_nine_bits():
    assert Bits(511, 9).as_bytes() == b'\x01\xff'


def test_bits_as_bytes_zero():
    assert Bits(0, 8).as_bytes() == b'\x00'


# ---------------------------------------------------------------------------
# Bits classmethod constructors
# ---------------------------------------------------------------------------

def test_bits_from_list_matches_constructor():
    assert Bits.from_list([True, False, True]) == Bits([True, False, True])


def test_bits_from_bin_string_matches_constructor():
    assert Bits.from_bin('101') == Bits('101')
    assert Bits.from_bin('101').len == 3


def test_bits_from_bin_bytes():
    b = Bits.from_bin(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_hex_without_prefix_adds_prefix():
    b = Bits.from_hex('1f')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_hex_with_prefix_is_unchanged():
    b = Bits.from_hex('0x1f')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_hex_bytes_input():
    b = Bits.from_hex(b'1f')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_hex_single_digit_has_four_bits():
    b = Bits.from_hex('1')
    assert b.val == 1
    assert b.len == 4


def test_bits_from_int_default_length():
    assert Bits.from_int(5) == Bits(5)
    assert Bits.from_int(5).len == 3


def test_bits_from_int_explicit_length_pads():
    b = Bits.from_int(5, 8)
    assert b.len == 8
    assert b.as_bin() == '00000101'


def test_bits_from_int_too_large_raises():
    with pytest.raises(ValueError):
        Bits.from_int(4, 2)


def test_bits_from_bytes_single_byte():
    b = Bits.from_bytes(b'\x1f')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_bytes_two_bytes_length_is_sixteen():
    b = Bits.from_bytes(b'\x01\xff')
    assert b.val == 511
    assert b.len == 16


def test_bits_from_bytes_zero_byte():
    b = Bits.from_bytes(b'\x00')
    assert b.val == 0
    assert b.len == 8


def test_bits_from_bytes_round_trip():
    data = b'\x01\xff'
    assert Bits.from_bytes(data).as_bytes() == data


def test_bits_from_classmethods_preserve_subclass():
    class Sub(Bits):
        pass

    assert type(Sub.from_int(5)) is Sub
    assert type(Sub.from_list([True])) is Sub
    assert type(Sub.from_bin('1')) is Sub
    assert type(Sub.from_hex('1f')) is Sub
    assert type(Sub.from_bytes(b'\x01')) is Sub


# ---------------------------------------------------------------------------
# Bits repr
# ---------------------------------------------------------------------------

def test_bits_repr_shows_class_name_and_binary():
    assert repr(Bits(5)) == "Bits('101')"


def test_bits_repr_includes_padding():
    assert repr(Bits(5, 6)) == "Bits('000101')"


def test_bits_repr_zero():
    assert repr(Bits(0)) == "Bits('0')"


def test_bits_repr_uses_subclass_name():
    class Sub(Bits):
        pass

    assert repr(Sub(5)) == "Sub('101')"
