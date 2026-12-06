import pytest

from boltons.mathutils import Bits, ceil, clamp, floor

VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_within_range_is_unchanged():
    assert clamp(1.0, 0, 5) == 1.0
    assert clamp(3, 0, 5) == 3


def test_clamp_value_below_lower_returns_lower():
    assert clamp(-1.0, 0, 5) == 0
    assert clamp(-1.0, 0, 5) is not None
    assert type(clamp(-1.0, 0, 5)) is int


def test_clamp_value_above_upper_returns_upper():
    assert clamp(101.0, 0, 5) == 5
    assert type(clamp(101.0, 0, 5)) is int


def test_clamp_value_equal_to_lower_bound():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound():
    assert clamp(5, 0, 5) == 5


def test_clamp_only_upper_given_uses_default_lower():
    assert clamp(123, upper=5) == 5
    assert clamp(-123, upper=5) == -123


def test_clamp_only_lower_given_uses_default_upper():
    assert clamp(5, lower=10) == 10
    assert clamp(50, lower=10) == 50


def test_clamp_no_bounds_passes_value_through():
    assert clamp(3) == 3
    assert clamp(-1e300) == -1e300
    assert clamp(10 ** 30) == 10 ** 30


def test_clamp_infinite_inputs_are_clamped():
    assert clamp(float('-inf'), 0, 5) == 0
    assert clamp(float('inf'), 0, 5) == 5


def test_clamp_mixed_int_and_float_bounds():
    assert clamp(2, 2.5, 3.5) == 2.5
    assert clamp(4, 2.5, 3.5) == 3.5


def test_clamp_equal_bounds_returns_bound():
    assert clamp(5, 5, 5) == 5
    assert clamp(-7, 5, 5) == 5
    assert clamp(99, 5, 5) == 5


def test_clamp_upper_less_than_lower_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        clamp(1, 5, 0)
    assert str(excinfo.value.args[0]) == 'expected upper bound (0) >= lower bound (5)'


def test_clamp_upper_less_than_lower_with_floats_raises():
    with pytest.raises(ValueError) as excinfo:
        clamp(1.0, 2.5, 1.5)
    assert excinfo.value.args[0] == 'expected upper bound (1.5) >= lower bound (2.5)'


# ---------------------------------------------------------------------------
# ceil
# ---------------------------------------------------------------------------

def test_ceil_without_options_rounds_up_float():
    assert ceil(3.2) == 4
    assert type(ceil(3.2)) is int


def test_ceil_without_options_negative_float():
    assert ceil(-3.2) == -3
    assert ceil(-0.5) == 0


def test_ceil_without_options_integer_input():
    assert ceil(4) == 4


def test_ceil_with_options_between_values():
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_exact_match_returns_same_value():
    assert ceil(4, options=VALID_CABLE_CSA) == 4
    assert ceil(2.5, options=VALID_CABLE_CSA) == 2.5


def test_ceil_with_options_below_minimum_returns_minimum():
    assert ceil(0, options=VALID_CABLE_CSA) == 1.5
    assert ceil(-100, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_at_maximum_returns_maximum():
    assert ceil(50, options=VALID_CABLE_CSA) == 50


def test_ceil_with_options_just_above_option_returns_next_option():
    assert ceil(4.0001, options=VALID_CABLE_CSA) == 6
    assert ceil(35.5, options=VALID_CABLE_CSA) == 50


def test_ceil_with_options_returns_option_object_type():
    result = ceil(3.5, options=[1.5, 2.5, 4.0])
    assert result == 4.0
    assert type(result) is float


def test_ceil_with_unsorted_options_sorts_them():
    assert ceil(3, options=[10, 1, 5]) == 5


def test_ceil_does_not_mutate_options_list():
    opts = [10, 1, 5]
    ceil(3, options=opts)
    assert opts == [10, 1, 5]


def test_ceil_with_duplicate_options():
    assert ceil(2, options=[2, 2, 5]) == 2


def test_ceil_with_tuple_options():
    assert ceil(2, options=(1, 3)) == 3


def test_ceil_with_generator_options():
    assert ceil(1, options=(x for x in [3, 2])) == 2


def test_ceil_with_negative_options():
    assert ceil(-1, options=[-5, 0, 3]) == 0


def test_ceil_above_all_options_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        ceil(51, options=VALID_CABLE_CSA)
    assert excinfo.value.args[0] == 'no ceil options greater than or equal to: 51'


def test_ceil_empty_options_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        ceil(1, options=[])
    assert excinfo.value.args[0] == 'no ceil options greater than or equal to: 1'


# ---------------------------------------------------------------------------
# floor
# ---------------------------------------------------------------------------

def test_floor_without_options_rounds_down_float():
    assert floor(3.7) == 3
    assert type(floor(3.7)) is int


def test_floor_without_options_negative_float():
    assert floor(-3.2) == -4


def test_floor_without_options_integer_input():
    assert floor(4) == 4


def test_floor_with_options_between_values():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_exact_match_returns_same_value():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5
    assert floor(4, options=VALID_CABLE_CSA) == 4


def test_floor_with_options_at_minimum_returns_minimum():
    assert floor(1.5, options=VALID_CABLE_CSA) == 1.5


def test_floor_with_options_above_maximum_returns_maximum():
    assert floor(100, options=VALID_CABLE_CSA) == 50


def test_floor_with_options_just_below_option_returns_previous_option():
    assert floor(3.9999, options=VALID_CABLE_CSA) == 2.5
    assert floor(49.99, options=VALID_CABLE_CSA) == 35


def test_floor_with_options_returns_option_object_type():
    result = floor(3.5, options=[1.5, 2.5, 4])
    assert result == 2.5
    assert type(result) is float


def test_floor_with_unsorted_options_sorts_them():
    assert floor(7, options=[10, 1, 5]) == 5


def test_floor_does_not_mutate_options_list():
    opts = [10, 1, 5]
    floor(7, options=opts)
    assert opts == [10, 1, 5]


def test_floor_with_duplicate_options():
    assert floor(2, options=[2, 2, 5]) == 2


def test_floor_with_generator_options():
    assert floor(4, options=(x for x in [5, 3])) == 3


def test_floor_below_all_options_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        floor(1.0, options=VALID_CABLE_CSA)
    assert excinfo.value.args[0] == 'no floor options less than or equal to: 1.0'


def test_floor_empty_options_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        floor(1, options=[])
    assert excinfo.value.args[0] == 'no floor options less than or equal to: 1'


# ---------------------------------------------------------------------------
# Bits.__init__
# ---------------------------------------------------------------------------

def test_bits_init_default_is_zero_with_one_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_init_int_length_derived_from_binary_repr():
    b = Bits(5)
    assert b.val == 5
    assert b.len == 3


def test_bits_init_zero_int_length_is_one():
    b = Bits(0)
    assert b.val == 0
    assert b.len == 1


def test_bits_init_explicit_length_is_kept():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_init_value_equal_to_power_of_two_boundary_accepted():
    # The check is `val > 2 ** len_`, so val == 2 ** len_ is accepted.
    b = Bits(8, 3)
    assert b.val == 8
    assert b.len == 3


def test_bits_init_value_above_boundary_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits(9, 3)
    assert excinfo.value.args[0] == 'value 9 cannot be represented with 3 bits'


def test_bits_init_int_too_large_for_explicit_length_raises():
    with pytest.raises(ValueError):
        Bits(300, 4)


def test_bits_init_negative_int_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits(-1)
    assert excinfo.value.args[0] == 'Bits cannot represent negative values'


def test_bits_init_negative_string_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits('-1')
    assert excinfo.value.args[0] == 'Bits cannot represent negative values'


def test_bits_init_float_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(1.0)
    assert excinfo.value.args[0] == 'initialized with bad type: float'


def test_bits_init_none_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(None)
    assert excinfo.value.args[0] == 'initialized with bad type: NoneType'


def test_bits_init_bool_raises_type_error():
    # bool is a subclass of int but the check uses `type(val) is int`.
    with pytest.raises(TypeError) as excinfo:
        Bits(True)
    assert excinfo.value.args[0] == 'initialized with bad type: bool'


def test_bits_init_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_init_list_uses_truthiness():
    b = Bits([1, 0, 1])
    assert b.val == 5
    assert b.len == 3


def test_bits_init_list_keeps_leading_zeros_in_length():
    b = Bits([False, False])
    assert b.val == 0
    assert b.len == 2


def test_bits_init_empty_list_gives_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_init_list_with_explicit_length():
    b = Bits([1, 0], 5)
    assert b.val == 2
    assert b.len == 5


def test_bits_init_bytes_binary_string():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_bytes_hex_prefix():
    b = Bits(b'0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_init_bytes_non_ascii_raises():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


def test_bits_init_str_binary():
    b = Bits('1010')
    assert b.val == 10
    assert b.len == 4


def test_bits_init_str_binary_leading_zeros_kept():
    b = Bits('0010')
    assert b.val == 2
    assert b.len == 4


def test_bits_init_empty_str_gives_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_init_str_hex_prefix_length_is_four_bits_per_digit():
    b = Bits('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_init_str_hex_prefix_with_leading_zero_digit():
    b = Bits('0x0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_init_str_hex_three_digits():
    b = Bits('0xfff')
    assert b.val == 4095
    assert b.len == 12


def test_bits_init_str_hex_explicit_length_overrides_derived():
    b = Bits('0xff', 12)
    assert b.val == 255
    assert b.len == 12


def test_bits_init_str_binary_explicit_length():
    b = Bits('101', 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_init_str_hex_bare_prefix_raises():
    # '0x' alone has zero digits and int('0x', 16) fails.
    with pytest.raises(ValueError):
        Bits('0x')


def test_bits_init_str_invalid_binary_raises():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_init_str_non_binary_letters_raise():
    with pytest.raises(ValueError):
        Bits('abc')


def test_bits_init_explicit_zero_length_with_nonzero_value_raises():
    with pytest.raises(ValueError):
        Bits(2, 0)


def test_bits_init_negative_explicit_length_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits(1, -1)
    assert excinfo.value.args[0] == 'value 1 cannot be represented with -1 bits'


# ---------------------------------------------------------------------------
# Bits.__getitem__
# ---------------------------------------------------------------------------

def test_bits_getitem_int_index_msb_first():
    b = Bits(5)  # 101
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True


def test_bits_getitem_int_index_with_padding():
    b = Bits(5, 8)  # 00000101
    assert b[0] is False
    assert b[5] is True
    assert b[6] is False
    assert b[7] is True


def test_bits_getitem_int_index_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        Bits(5)[3]


def test_bits_getitem_int_index_at_length_boundary():
    with pytest.raises(IndexError):
        Bits(5, 8)[8]


def test_bits_getitem_negative_int_index_does_not_wrap():
    # Negative indices are not range-checked and do not wrap around.
    assert Bits(5)[-1] is False


def test_bits_getitem_slice_returns_bits():
    result = Bits(5)[0:2]  # '101'[0:2] == '10'
    assert isinstance(result, Bits)
    assert result.val == 2
    assert result.len == 2


def test_bits_getitem_full_slice_equals_original():
    assert Bits(5)[:] == Bits(5)


def test_bits_getitem_slice_preserves_leading_zeros_in_length():
    result = Bits(5, 8)[4:]  # '00000101'[4:] == '0101'
    assert result.val == 5
    assert result.len == 4


def test_bits_getitem_empty_slice_gives_empty_bits():
    result = Bits(5)[1:1]
    assert result.val == 0
    assert result.len == 0


def test_bits_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)['a']


def test_bits_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)[1.0]


def test_bits_getitem_bool_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)[True]


# ---------------------------------------------------------------------------
# Bits.__len__, __eq__, __hash__, __repr__
# ---------------------------------------------------------------------------

def test_bits_len_returns_length():
    assert len(Bits(5)) == 3
    assert len(Bits(5, 8)) == 8
    assert len(Bits()) == 1
    assert len(Bits([])) == 0


def test_bits_eq_same_value_and_length():
    assert (Bits(5) == Bits(5)) is True


def test_bits_eq_different_length_is_not_equal():
    assert (Bits(5) == Bits(5, 8)) is False


def test_bits_eq_different_value_is_not_equal():
    assert (Bits(5) == Bits(6)) is False


def test_bits_eq_non_bits_operand_is_false():
    assert (Bits(5) == 5) is False


def test_bits_ne_non_bits_operand_is_true():
    assert (Bits(5) != 5) is True


def test_bits_ne_equal_bits_is_false():
    assert (Bits(5) != Bits(5)) is False


def test_bits_eq_subclass_instance_is_not_equal():
    class Sub(Bits):
        pass

    assert (Sub(5) == Bits(5)) is False
    assert (Bits(5) == Sub(5)) is False


def test_bits_hash_matches_int_hash():
    assert hash(Bits(5)) == hash(5)


def test_bits_hash_independent_of_length():
    assert hash(Bits(5)) == hash(Bits(5, 8))


def test_bits_hash_allows_set_deduplication():
    # Equal objects (same val and len) collapse to one set entry.
    assert len({Bits(5), Bits(5)}) == 1
    # Same hash but different length means not equal, so both are kept.
    assert len({Bits(5), Bits(5, 8)}) == 2


def test_bits_repr_shows_binary_string():
    assert repr(Bits(5)) == "Bits('101')"


def test_bits_repr_shows_padding():
    assert repr(Bits(5, 8)) == "Bits('00000101')"


def test_bits_repr_uses_subclass_name():
    class Sub(Bits):
        pass

    assert repr(Sub(5)) == "Sub('101')"


# ---------------------------------------------------------------------------
# Bits bitwise and shift operators
# ---------------------------------------------------------------------------

def test_bits_or_combines_values_and_takes_max_length():
    assert (Bits(5) | Bits(2)) == Bits(7, 3)


def test_bits_or_with_different_lengths():
    result = Bits(1, 1) | Bits(0, 8)
    assert result.val == 1
    assert result.len == 8


def test_bits_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) | 3


def test_bits_and_combines_values_and_takes_max_length():
    assert (Bits(5) & Bits(3)) == Bits(1, 3)


def test_bits_and_with_padded_operand():
    result = Bits(5, 8) & Bits(1, 1)
    assert result.val == 1
    assert result.len == 8


def test_bits_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) & 3


def test_bits_lshift_increases_length_and_value():
    result = Bits(5) << 2
    assert result.val == 20
    assert result.len == 5


def test_bits_lshift_by_zero_is_identity():
    assert (Bits(1) << 0) == Bits(1, 1)


def test_bits_lshift_zero_value_extends_length():
    result = Bits(0) << 3
    assert result.val == 0
    assert result.len == 4


def test_bits_lshift_negative_shift_raises():
    with pytest.raises(ValueError):
        Bits(5) << -1


def test_bits_rshift_drops_low_bits_and_shortens():
    assert (Bits(5) >> 1) == Bits(2, 2)
    assert (Bits(5) >> 2) == Bits(1, 1)


def test_bits_rshift_to_zero_length():
    result = Bits(5) >> 3
    assert result.val == 0
    assert result.len == 0


def test_bits_rshift_negative_shift_raises():
    with pytest.raises(ValueError):
        Bits(5) >> -1


# ---------------------------------------------------------------------------
# Bits conversions: as_list, as_bin, as_hex, as_int, as_bytes
# ---------------------------------------------------------------------------

def test_bits_as_list_returns_bools_msb_first():
    assert Bits(5).as_list() == [True, False, True]


def test_bits_as_list_with_padding():
    assert Bits(5, 8).as_list() == [False, False, False, False, False, True, False, True]


def test_bits_as_list_single_zero():
    assert Bits(0).as_list() == [False]


def test_bits_as_bin_no_padding():
    assert Bits(5).as_bin() == '101'


def test_bits_as_bin_with_padding():
    assert Bits(5, 8).as_bin() == '00000101'


def test_bits_as_bin_zero():
    assert Bits(0).as_bin() == '0'


def test_bits_as_bin_value_wider_than_length_is_not_truncated():
    assert Bits(8, 3).as_bin() == '1000'


def test_bits_as_hex_single_byte():
    assert Bits(0xff).as_hex() == 'FF'


def test_bits_as_hex_small_value_padded_to_one_byte():
    assert Bits(5).as_hex() == '05'


def test_bits_as_hex_nine_bits_uses_two_bytes():
    assert Bits(0x1ff, 9).as_hex() == '01FF'


def test_bits_as_hex_sixteen_bits():
    assert Bits(0x1234, 16).as_hex() == '1234'


def test_bits_as_hex_twelve_bits_padded_to_four_digits():
    assert Bits(1, 12).as_hex() == '0001'


def test_bits_as_hex_one_bit_is_one_byte():
    assert Bits(1, 1).as_hex() == '01'


def test_bits_as_int_returns_value():
    assert Bits(5, 8).as_int() == 5
    assert Bits(0).as_int() == 0


def test_bits_as_bytes_single_byte():
    assert Bits(0xff).as_bytes() == b'\xff'


def test_bits_as_bytes_small_value():
    assert Bits(5).as_bytes() == b'\x05'


def test_bits_as_bytes_two_bytes():
    assert Bits(0x1234, 16).as_bytes() == b'\x12\x34'


def test_bits_as_bytes_nine_bits():
    assert Bits(0x1ff, 9).as_bytes() == b'\x01\xff'


def test_bits_as_bytes_twelve_bits():
    assert Bits(1, 12).as_bytes() == b'\x00\x01'


# ---------------------------------------------------------------------------
# Bits classmethod constructors
# ---------------------------------------------------------------------------

def test_bits_from_list_bools():
    assert Bits.from_list([True, False, True]) == Bits(5)


def test_bits_from_list_empty():
    b = Bits.from_list([])
    assert b.val == 0
    assert b.len == 0


def test_bits_from_bin_str():
    b = Bits.from_bin('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_bin_bytes():
    b = Bits.from_bin(b'101')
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
    b = Bits.from_hex(b'ff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_single_digit_has_four_bits():
    b = Bits.from_hex('f')
    assert b.val == 15
    assert b.len == 4


def test_bits_from_hex_leading_zero_digit_keeps_length():
    b = Bits.from_hex('0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_from_hex_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_bits_from_int_derives_length():
    assert Bits.from_int(5) == Bits(5)


def test_bits_from_int_with_length():
    b = Bits.from_int(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_from_int_too_large_raises():
    with pytest.raises(ValueError):
        Bits.from_int(300, 4)


def test_bits_from_bytes_single_byte_keeps_full_length():
    b = Bits.from_bytes(b'\x00')
    assert b.val == 0
    assert b.len == 8


def test_bits_from_bytes_two_bytes():
    b = Bits.from_bytes(b'\x01\x02')
    assert b.val == 258
    assert b.len == 16


def test_bits_from_bytes_round_trip():
    data = b'\x12\x34\xab'
    assert Bits.from_bytes(data).as_bytes() == data


def test_bits_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')


def test_bits_classmethods_return_subclass_instances():
    class Sub(Bits):
        pass

    assert type(Sub.from_list([True])) is Sub
    assert type(Sub.from_bin('1')) is Sub
    assert type(Sub.from_hex('f')) is Sub
    assert type(Sub.from_int(1)) is Sub
    assert type(Sub.from_bytes(b'\x01')) is Sub
