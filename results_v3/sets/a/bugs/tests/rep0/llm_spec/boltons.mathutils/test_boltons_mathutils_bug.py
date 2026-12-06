import pytest

from boltons.mathutils import Bits, ceil, clamp, floor


# ---------------------------------------------------------------- clamp

def test_clamp_value_inside_range_is_returned_unchanged():
    assert clamp(2, 0, 5) == 2


def test_clamp_float_inside_range_keeps_float_type():
    result = clamp(1.0, 0, 5)
    assert result == 1.0
    assert type(result) is float


def test_clamp_value_below_lower_returns_lower_bound():
    assert clamp(-1.0, 0, 5) == 0
    assert type(clamp(-1.0, 0, 5)) is int


def test_clamp_value_above_upper_returns_upper_bound():
    assert clamp(101.0, 0, 5) == 5
    assert type(clamp(101.0, 0, 5)) is int


def test_clamp_value_equal_to_lower_bound_returned():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound_returned():
    assert clamp(5, 0, 5) == 5


def test_clamp_only_upper_given_leaves_lower_unbounded():
    assert clamp(123, upper=5) == 5
    assert clamp(-123, upper=5) == -123


def test_clamp_only_lower_given_leaves_upper_unbounded():
    assert clamp(-3, lower=0) == 0
    assert clamp(3, lower=0) == 3
    assert clamp(10 ** 12, lower=0) == 10 ** 12


def test_clamp_default_bounds_return_value_unchanged():
    assert clamp(0) == 0
    assert clamp(-1e300) == -1e300
    assert clamp(1e300) == 1e300


def test_clamp_default_bounds_pass_infinities_through():
    assert clamp(float('inf')) == float('inf')
    assert clamp(float('-inf')) == float('-inf')


def test_clamp_equal_bounds_force_the_value():
    assert clamp(3, 2, 2) == 2
    assert clamp(1, 2, 2) == 2
    assert clamp(2, 2, 2) == 2


def test_clamp_mixed_int_and_float_bounds():
    assert clamp(1, 0.5, 2.5) == 1
    assert clamp(3, 0, 2.5) == 2.5
    assert clamp(-0.5, 0, 2.5) == 0


def test_clamp_upper_less_than_lower_raises_value_error():
    with pytest.raises(ValueError):
        clamp(1, 5, 0)


def test_clamp_upper_less_than_lower_error_message_shows_bounds():
    with pytest.raises(ValueError) as excinfo:
        clamp(1, 5, 0)
    assert str(excinfo.value) == 'expected upper bound (0) >= lower bound (5)'


# ---------------------------------------------------------------- ceil

def test_ceil_without_options_returns_integer_ceiling():
    assert ceil(3.2) == 4
    assert ceil(-3.5) == -3
    assert ceil(4) == 4
    assert type(ceil(3.2)) is int


def test_ceil_with_options_returns_smallest_option_at_least_x():
    assert ceil(3.5, options=[1.5, 2.5, 4, 6, 10]) == 4


def test_ceil_with_options_exact_match_is_returned():
    assert ceil(4, options=[1.5, 2.5, 4, 6]) == 4


def test_ceil_with_options_value_below_all_returns_first_option():
    assert ceil(0, options=[1.5, 2.5, 4]) == 1.5


def test_ceil_with_options_unsorted_input_is_handled():
    assert ceil(3.5, options=[50, 4, 2.5, 6]) == 4


def test_ceil_with_options_accepts_any_iterable():
    assert ceil(3.5, options=iter([10, 4, 6])) == 4


def test_ceil_with_options_duplicate_values():
    assert ceil(3, options=[4, 4, 6]) == 4


def test_ceil_with_options_largest_option_at_boundary():
    assert ceil(50, options=[1.5, 50]) == 50


def test_ceil_with_options_value_above_all_options_raises():
    with pytest.raises(ValueError, match='no ceil options'):
        ceil(51, options=[1.5, 2.5, 50])


def test_ceil_with_empty_options_raises():
    with pytest.raises(ValueError, match='no ceil options'):
        ceil(1, options=[])


# ---------------------------------------------------------------- floor

def test_floor_without_options_returns_integer_floor():
    assert floor(3.5) == 3
    assert floor(-3.5) == -4
    assert floor(4) == 4
    assert type(floor(3.5)) is int


def test_floor_with_options_returns_largest_option_at_most_x():
    assert floor(3.5, options=[1.5, 2.5, 4, 6]) == 2.5


def test_floor_with_options_exact_match_is_returned():
    assert floor(2.5, options=[1.5, 2.5, 4, 6]) == 2.5


def test_floor_with_options_value_above_all_returns_largest_option():
    assert floor(100, options=[1.5, 2.5, 50]) == 50


def test_floor_with_options_unsorted_input_is_handled():
    assert floor(3, options=[50, 2.5, 1.5]) == 2.5


def test_floor_with_options_duplicate_values():
    assert floor(2, options=[1, 2, 2, 3]) == 2


def test_floor_with_options_value_below_all_options_raises():
    with pytest.raises(ValueError, match='no floor options'):
        floor(1.0, options=[1.5, 2.5])


def test_floor_with_empty_options_raises():
    with pytest.raises(ValueError, match='no floor options'):
        floor(1, options=[])


# ---------------------------------------------------------------- Bits: construction

def test_bits_init_default_is_zero_with_one_bit():
    b = Bits()
    assert b.as_int() == 0
    assert len(b) == 1


def test_bits_init_int_infers_minimal_length():
    assert len(Bits(1)) == 1
    assert len(Bits(2)) == 2
    assert len(Bits(5)) == 3
    assert len(Bits(8)) == 4


def test_bits_init_int_with_explicit_length():
    b = Bits(5, 8)
    assert len(b) == 8
    assert b.as_bin() == '00000101'


def test_bits_init_value_fitting_length_is_accepted():
    assert Bits(3, 2).as_int() == 3
    assert Bits(15, 4).as_int() == 15


def test_bits_init_value_too_large_for_length_raises():
    with pytest.raises(ValueError):
        Bits(5, 2)


def test_bits_init_value_exactly_power_of_two_for_length_raises():
    with pytest.raises(ValueError):
        Bits(4, 2)
    with pytest.raises(ValueError):
        Bits(8, 3)


def test_bits_init_negative_int_raises_value_error():
    with pytest.raises(ValueError, match='negative values'):
        Bits(-1)


def test_bits_init_negative_int_with_length_raises_value_error():
    with pytest.raises(ValueError):
        Bits(-3, 4)


def test_bits_init_from_bool_list():
    b = Bits([True, False, True])
    assert b.as_int() == 5
    assert len(b) == 3


def test_bits_init_from_list_uses_truthiness():
    b = Bits([1, 0, 0, 1])
    assert b.as_int() == 9
    assert len(b) == 4


def test_bits_init_from_binary_string_keeps_leading_zeros():
    b = Bits('0101')
    assert b.as_int() == 5
    assert len(b) == 4
    assert b.as_bin() == '0101'


def test_bits_init_from_binary_bytes():
    b = Bits(b'101')
    assert b.as_int() == 5
    assert len(b) == 3


def test_bits_init_from_hex_string_four_bits_per_digit():
    b = Bits('0xff')
    assert b.as_int() == 255
    assert len(b) == 8


def test_bits_init_from_hex_string_with_odd_digit_count():
    b = Bits('0x0ff')
    assert b.as_int() == 255
    assert len(b) == 12


def test_bits_init_from_hex_bytes():
    b = Bits(b'0xff')
    assert b.as_int() == 255
    assert len(b) == 8


def test_bits_init_binary_string_explicit_length_overrides_inferred():
    b = Bits('101', 5)
    assert len(b) == 5
    assert b.as_bin() == '00101'


def test_bits_init_hex_string_explicit_length_overrides_inferred():
    b = Bits('0xff', 12)
    assert len(b) == 12
    assert b.as_bin() == '000011111111'


def test_bits_init_empty_string_is_zero_length_zero_value():
    b = Bits('')
    assert b.as_int() == 0
    assert len(b) == 0


def test_bits_init_binary_string_with_invalid_digit_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_init_hex_string_with_invalid_digit_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0xzz')


@pytest.mark.parametrize('bad_value, type_name', [
    (1.5, 'float'),
    (None, 'NoneType'),
    ((1, 0), 'tuple'),
    ({1: 1}, 'dict'),
])
def test_bits_init_unsupported_type_raises_type_error(bad_value, type_name):
    with pytest.raises(TypeError, match=type_name):
        Bits(bad_value)


def test_bits_uses_slots_and_has_no_instance_dict():
    assert not hasattr(Bits(1), '__dict__')


# ---------------------------------------------------------------- Bits: indexing

def test_bits_getitem_index_zero_is_most_significant_bit():
    b = Bits(0b100, 3)
    assert b[0] is True
    assert b[1] is False
    assert b[2] is False


def test_bits_getitem_last_index_is_least_significant_bit():
    b = Bits(0b001, 3)
    assert b[2] is True
    assert b[0] is False


def test_bits_getitem_returns_bool_type():
    b = Bits(0b10, 2)
    assert type(b[0]) is bool
    assert type(b[1]) is bool


def test_bits_getitem_matches_bit_sequence():
    b = Bits(0b10110, 5)
    assert [b[i] for i in range(5)] == [True, False, True, True, False]


def test_bits_getitem_index_equal_to_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits(1, 1)[1]


def test_bits_getitem_index_beyond_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits(0b101, 3)[10]


def test_bits_getitem_non_int_non_slice_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5)['a']
    with pytest.raises(TypeError):
        Bits(5)[1.0]


def test_bits_getitem_slice_returns_selected_bits():
    s = Bits(0b1010, 4)[1:3]
    assert isinstance(s, Bits)
    assert s.as_bin() == '01'
    assert s.as_int() == 1
    assert len(s) == 2


def test_bits_getitem_slice_with_step():
    s = Bits(0b1010, 4)[::2]
    assert s.as_bin() == '11'
    assert s.as_int() == 3
    assert len(s) == 2


def test_bits_getitem_full_slice_equals_original():
    assert Bits(0b101, 3)[:] == Bits(0b101, 3)


def test_bits_getitem_slice_keeps_leading_zeros():
    s = Bits(0b0001, 4)[0:2]
    assert s.as_bin() == '00'
    assert len(s) == 2


def test_bits_len_returns_declared_length():
    assert len(Bits(0b101, 7)) == 7
    assert len(Bits(0)) == 1


# ---------------------------------------------------------------- Bits: equality and hashing

def test_bits_eq_same_value_and_length_is_true():
    assert Bits(5, 4) == Bits(5, 4)


def test_bits_eq_same_value_different_length_is_false():
    assert (Bits(5, 4) == Bits(5, 8)) is False


def test_bits_eq_different_value_same_length_is_false():
    assert (Bits(5, 4) == Bits(6, 4)) is False


def test_bits_eq_equal_from_different_constructors():
    assert Bits('101') == Bits(5)


def test_bits_eq_non_bits_operand_is_false():
    assert (Bits(1) == 1) is False
    assert (Bits(1) == '1') is False


def test_bits_hash_equals_hash_of_integer_value():
    assert hash(Bits(5, 8)) == hash(5)


def test_bits_equal_objects_have_equal_hashes():
    assert hash(Bits('101')) == hash(Bits(5))


def test_bits_equal_objects_collapse_in_set():
    assert len({Bits(5), Bits('101')}) == 1


# ---------------------------------------------------------------- Bits: operators

def test_bits_or_combines_bits():
    assert (Bits(0b1010, 4) | Bits(0b0101, 4)) == Bits(0b1111, 4)


def test_bits_or_result_length_is_max_of_operands():
    r = Bits(0b1, 1) | Bits(0b100, 3)
    assert len(r) == 3
    assert r.as_int() == 0b101


def test_bits_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_bits_and_masks_bits():
    assert (Bits(0b1100, 4) & Bits(0b1010, 4)) == Bits(0b1000, 4)


def test_bits_and_result_length_is_max_of_operands():
    r = Bits(0b11, 2) & Bits(0b1, 5)
    assert len(r) == 5
    assert r.as_int() == 1


def test_bits_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) & 1


def test_bits_lshift_appends_zero_bits_and_grows_length():
    r = Bits(0b1, 1) << 2
    assert r.as_int() == 0b100
    assert len(r) == 3
    assert r.as_bin() == '100'


def test_bits_lshift_zero_shift_is_unchanged():
    assert (Bits(0b101, 3) << 0) == Bits(0b101, 3)


def test_bits_rshift_drops_low_bits_and_shrinks_length():
    r = Bits(0b1100, 4) >> 2
    assert r.as_int() == 0b11
    assert len(r) == 2
    assert r.as_bin() == '11'


def test_bits_rshift_zero_shift_is_unchanged():
    assert (Bits(0b101, 3) >> 0) == Bits(0b101, 3)


# ---------------------------------------------------------------- Bits: conversions

def test_bits_as_list_returns_bools_most_significant_first():
    assert Bits(0b0110, 4).as_list() == [False, True, True, False]


def test_bits_as_list_elements_are_bools():
    assert all(type(x) is bool for x in Bits(0b101, 3).as_list())


def test_bits_as_bin_pads_to_declared_length():
    assert Bits(5, 6).as_bin() == '000101'


def test_bits_as_bin_uses_inferred_length():
    assert Bits(5).as_bin() == '101'


def test_bits_as_bin_zero_with_length():
    assert Bits(0, 4).as_bin() == '0000'


def test_bits_as_hex_eight_bits_two_uppercase_digits():
    assert Bits(0xab, 8).as_hex() == 'AB'


def test_bits_as_hex_pads_partial_byte_to_whole_bytes():
    assert Bits(0x1, 4).as_hex() == '01'
    assert Bits(0, 1).as_hex() == '00'


def test_bits_as_hex_twelve_bits_uses_four_digits():
    assert Bits(0xabc, 12).as_hex() == '0ABC'


def test_bits_as_hex_sixteen_bits():
    assert Bits(0x1234, 16).as_hex() == '1234'
    assert Bits(0xff, 16).as_hex() == '00FF'


def test_bits_as_int_returns_value():
    assert Bits(42).as_int() == 42


def test_bits_as_bytes_single_byte():
    assert Bits(0xff, 8).as_bytes() == b'\xff'
    assert Bits(0, 8).as_bytes() == b'\x00'


def test_bits_as_bytes_two_bytes():
    assert Bits(0x1234, 16).as_bytes() == b'\x12\x34'


def test_bits_as_bytes_partial_byte_is_padded_to_whole_bytes():
    assert Bits(0xabc, 12).as_bytes() == b'\x0a\xbc'


# ---------------------------------------------------------------- Bits: class constructors

def test_bits_from_list_builds_bits():
    b = Bits.from_list([True, False, True, True])
    assert b == Bits('1011')
    assert len(b) == 4


def test_bits_from_bin_from_string():
    b = Bits.from_bin('0011')
    assert b.as_int() == 3
    assert len(b) == 4


def test_bits_from_bin_from_bytes():
    assert Bits.from_bin(b'0011') == Bits('0011')


def test_bits_from_hex_without_prefix():
    assert Bits.from_hex('ff') == Bits(0xff, 8)


def test_bits_from_hex_with_prefix():
    assert Bits.from_hex('0xff') == Bits(0xff, 8)


def test_bits_from_hex_from_bytes():
    assert Bits.from_hex(b'ff') == Bits(0xff, 8)


def test_bits_from_hex_odd_digit_count_gives_four_bits_per_digit():
    b = Bits.from_hex('0ff')
    assert len(b) == 12
    assert b.as_int() == 0xff


def test_bits_from_int_infers_length():
    b = Bits.from_int(5)
    assert len(b) == 3
    assert b.as_int() == 5


def test_bits_from_int_with_explicit_length():
    assert Bits.from_int(5, 8).as_bin() == '00000101'


def test_bits_from_int_too_large_for_length_raises():
    with pytest.raises(ValueError):
        Bits.from_int(5, 2)


def test_bits_from_bytes_round_trip():
    b = Bits.from_bytes(b'\x12\x34')
    assert b == Bits(0x1234, 16)
    assert b.as_bytes() == b'\x12\x34'


def test_bits_from_bytes_single_zero_byte():
    b = Bits.from_bytes(b'\x00')
    assert b == Bits(0, 8)
    assert len(b) == 8


# ---------------------------------------------------------------- Bits: repr

def test_bits_repr_shows_class_name_and_binary_string():
    assert repr(Bits(5)) == "Bits('101')"
    assert repr(Bits(1, 4)) == "Bits('0001')"


def test_bits_repr_default_zero():
    assert repr(Bits()) == "Bits('0')"


def test_bits_repr_uses_subclass_name():
    class SubBits(Bits):
        pass

    assert repr(SubBits(5)) == "SubBits('101')"
