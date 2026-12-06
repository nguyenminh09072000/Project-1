import pytest

from boltons.mathutils import Bits, ceil, clamp, floor


VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


class _BitsSubclass(Bits):
    pass


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_value_inside_range_is_returned_unchanged():
    assert clamp(3, 0, 5) == 3


def test_clamp_float_inside_range_is_returned_unchanged():
    assert clamp(1.0, 0, 5) == 1.0


def test_clamp_value_below_lower_bound_returns_lower_bound():
    assert clamp(-1.0, 0, 5) == 0


def test_clamp_value_above_upper_bound_returns_upper_bound():
    assert clamp(101.0, 0, 5) == 5


def test_clamp_value_equal_to_lower_bound_returns_lower_bound():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound_returns_upper_bound():
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_bounds_always_return_that_bound():
    assert clamp(3, 2, 2) == 2
    assert clamp(1, 2, 2) == 2
    assert clamp(9, 2, 2) == 2


def test_clamp_only_upper_bound_given_limits_top_end():
    assert clamp(123, upper=5) == 5
    assert clamp(-1000, upper=5) == -1000


def test_clamp_only_lower_bound_given_limits_bottom_end():
    assert clamp(-7, lower=0) == 0
    assert clamp(7, lower=0) == 7


def test_clamp_default_bounds_leave_finite_value_unchanged():
    assert clamp(42) == 42
    assert clamp(-42.5) == -42.5


def test_clamp_default_bounds_leave_infinities_unchanged():
    assert clamp(float('inf')) == float('inf')
    assert clamp(float('-inf')) == float('-inf')


def test_clamp_mixed_int_and_float_bounds():
    assert clamp(2.5, 1, 3) == 2.5
    assert clamp(0.5, 1, 3) == 1
    assert clamp(3.5, 1, 3) == 3


def test_clamp_works_with_comparable_strings():
    assert clamp('b', 'a', 'm') == 'b'
    assert clamp('z', 'a', 'm') == 'm'


def test_clamp_upper_less_than_lower_raises_value_error():
    with pytest.raises(ValueError, match='expected upper bound'):
        clamp(1, 5, 0)


def test_clamp_upper_less_than_lower_raises_even_when_value_in_range():
    with pytest.raises(ValueError):
        clamp(2, 5, 0)


def test_clamp_upper_less_than_lower_with_float_bounds_raises():
    with pytest.raises(ValueError):
        clamp(1, 0.5, 0.25)


# ---------------------------------------------------------------------------
# ceil without options
# ---------------------------------------------------------------------------

def test_ceil_without_options_rounds_positive_float_up():
    assert ceil(3.2) == 4


def test_ceil_without_options_rounds_negative_float_toward_zero():
    assert ceil(-3.2) == -3


def test_ceil_without_options_integer_is_unchanged():
    assert ceil(4) == 4


def test_ceil_without_options_zero_is_unchanged():
    assert ceil(0) == 0


def test_ceil_without_options_returns_int_for_float_input():
    assert isinstance(ceil(3.2), int)


# ---------------------------------------------------------------------------
# ceil with options
# ---------------------------------------------------------------------------

def test_ceil_with_options_returns_smallest_option_not_below_x():
    assert ceil(3.5, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_returns_exact_match():
    assert ceil(4, options=VALID_CABLE_CSA) == 4


def test_ceil_with_options_value_below_smallest_returns_smallest():
    assert ceil(1.0, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_value_equal_to_smallest_returns_smallest():
    assert ceil(1.5, options=VALID_CABLE_CSA) == 1.5


def test_ceil_with_options_value_equal_to_largest_returns_largest():
    assert ceil(50, options=VALID_CABLE_CSA) == 50


def test_ceil_with_options_between_middle_values_picks_upper_neighbour():
    assert ceil(2.6, options=VALID_CABLE_CSA) == 4
    assert ceil(35.1, options=VALID_CABLE_CSA) == 50


def test_ceil_with_unsorted_options_still_finds_smallest_candidate():
    assert ceil(3.5, options=[50, 4, 1.5, 25, 2.5]) == 4


def test_ceil_with_duplicate_options_returns_correct_value():
    assert ceil(3, options=[2, 2, 4, 4]) == 4


def test_ceil_with_iterable_options_accepts_generator():
    assert ceil(3.5, options=(v for v in [6, 4, 2])) == 4


def test_ceil_with_options_above_all_candidates_raises_value_error():
    with pytest.raises(ValueError):
        ceil(51, options=VALID_CABLE_CSA)


def test_ceil_with_empty_options_raises_value_error():
    with pytest.raises(ValueError):
        ceil(1, options=[])


# ---------------------------------------------------------------------------
# floor without options
# ---------------------------------------------------------------------------

def test_floor_without_options_rounds_positive_float_down():
    assert floor(3.7) == 3


def test_floor_without_options_rounds_negative_float_away_from_zero():
    assert floor(-3.2) == -4


def test_floor_without_options_integer_is_unchanged():
    assert floor(4) == 4


def test_floor_without_options_returns_int_for_float_input():
    assert isinstance(floor(3.7), int)


# ---------------------------------------------------------------------------
# floor with options
# ---------------------------------------------------------------------------

def test_floor_with_options_returns_largest_option_not_above_x():
    assert floor(3.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_returns_exact_match():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_options_value_equal_to_smallest_returns_smallest():
    assert floor(1.5, options=VALID_CABLE_CSA) == 1.5


def test_floor_with_options_value_above_largest_returns_largest():
    assert floor(100, options=VALID_CABLE_CSA) == 50


def test_floor_with_options_value_equal_to_largest_returns_largest():
    assert floor(50, options=VALID_CABLE_CSA) == 50


def test_floor_with_options_just_below_option_picks_lower_neighbour():
    assert floor(3.9, options=VALID_CABLE_CSA) == 2.5


def test_floor_with_unsorted_options_still_finds_largest_candidate():
    assert floor(3.5, options=[50, 4, 1.5, 25, 2.5]) == 2.5


def test_floor_with_options_below_smallest_raises_value_error():
    with pytest.raises(ValueError):
        floor(1.0, options=VALID_CABLE_CSA)


def test_floor_with_options_negative_value_raises_value_error():
    with pytest.raises(ValueError):
        floor(-10, options=VALID_CABLE_CSA)


def test_floor_with_empty_options_raises_value_error():
    with pytest.raises(ValueError):
        floor(3, options=[])


# ---------------------------------------------------------------------------
# Bits: construction from int
# ---------------------------------------------------------------------------

def test_bits_int_value_infers_minimal_length():
    assert len(Bits(5)) == 3


def test_bits_zero_has_length_one():
    assert len(Bits(0)) == 1
    assert Bits(0).as_bin() == '0'


def test_bits_default_constructor_is_zero_of_length_one():
    b = Bits()
    assert b.as_int() == 0
    assert len(b) == 1


def test_bits_int_with_explicit_length_pads_with_zeros():
    assert Bits(5, 8).as_bin() == '00000101'


def test_bits_int_at_maximum_for_length_is_accepted():
    assert Bits(255, 8).as_int() == 255
    assert Bits(3, 2).as_bin() == '11'


def test_bits_int_with_power_of_two_length_one_is_accepted():
    assert Bits(1, 1).as_bin() == '1'


# ---------------------------------------------------------------------------
# Bits: construction from other types
# ---------------------------------------------------------------------------

def test_bits_binary_string_sets_value_and_length():
    b = Bits('0011')
    assert b.as_int() == 3
    assert len(b) == 4


def test_bits_empty_string_is_zero_length_zero_value():
    b = Bits('')
    assert len(b) == 0
    assert b.as_int() == 0


def test_bits_hex_string_uses_four_bits_per_digit():
    b = Bits('0x1f')
    assert len(b) == 12
    assert b.as_int() == 31


def test_bits_hex_string_with_explicit_length_overrides_inferred_length():
    assert Bits('0x1f', 8).as_bin() == '00011111'


def test_bits_binary_string_with_explicit_length_pads():
    assert Bits('101', 5).as_bin() == '00101'


def test_bits_bytes_are_decoded_as_ascii_binary():
    assert Bits(b'1010') == Bits('1010')


def test_bits_list_of_bools_becomes_bits():
    assert Bits([True, False, True]) == Bits('101')


def test_bits_list_uses_truthiness_of_elements():
    assert Bits([0, '', None, 1]) == Bits('0001')


def test_bits_empty_list_is_zero_length_zero_value():
    b = Bits([])
    assert len(b) == 0
    assert b.as_int() == 0


def test_bits_list_with_explicit_length_pads():
    assert Bits([True, False], 4).as_bin() == '0010'


# ---------------------------------------------------------------------------
# Bits: construction errors
# ---------------------------------------------------------------------------

def test_bits_negative_int_raises_value_error():
    with pytest.raises(ValueError):
        Bits(-1)


def test_bits_negative_int_with_length_raises_value_error():
    with pytest.raises(ValueError):
        Bits(-5, 4)


def test_bits_value_too_large_for_length_raises_value_error():
    with pytest.raises(ValueError, match='value 5 cannot be represented with 2 bits'):
        Bits(5, 2)


def test_bits_value_equal_to_two_to_the_length_raises_value_error():
    # 4 needs 3 bits; with 2 bits the maximum representable value is 3.
    with pytest.raises(ValueError):
        Bits(4, 2)


def test_bits_value_256_with_length_8_raises_value_error():
    with pytest.raises(ValueError):
        Bits(256, 8)


def test_bits_float_raises_type_error():
    with pytest.raises(TypeError, match='float'):
        Bits(1.5)


def test_bits_none_raises_type_error():
    with pytest.raises(TypeError):
        Bits(None)


def test_bits_dict_raises_type_error():
    with pytest.raises(TypeError):
        Bits({})


# ---------------------------------------------------------------------------
# Bits: indexing
# ---------------------------------------------------------------------------

def test_bits_getitem_index_zero_is_most_significant_bit():
    assert Bits('101')[0] is True


def test_bits_getitem_middle_bit_is_false():
    assert Bits('101')[1] is False


def test_bits_getitem_last_bit_is_true():
    assert Bits('101')[2] is True


def test_bits_getitem_returns_bool_type():
    assert type(Bits('101')[0]) is bool


def test_bits_getitem_leading_zero_positions_are_false():
    b = Bits(1, 4)
    assert b[0] is False
    assert b[1] is False
    assert b[2] is False
    assert b[3] is True


def test_bits_getitem_negative_index_counts_from_end():
    assert Bits('101')[-1] is True
    assert Bits('110')[-1] is False


def test_bits_getitem_index_equal_to_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits('101')[3]


def test_bits_getitem_large_index_raises_index_error():
    with pytest.raises(IndexError):
        Bits('101')[100]


def test_bits_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('101')['0']


def test_bits_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('101')[1.0]


def test_bits_getitem_slice_returns_bits_of_subrange():
    assert Bits('10110')[1:4] == Bits('011')


def test_bits_getitem_slice_keeps_leading_zeros_in_length():
    b = Bits('1000')[1:3]
    assert len(b) == 2
    assert b.as_bin() == '00'


def test_bits_getitem_reversing_slice_reverses_bits():
    assert Bits('110')[::-1] == Bits('011')


def test_bits_getitem_empty_slice_is_zero_length():
    assert len(Bits('101')[5:]) == 0


# ---------------------------------------------------------------------------
# Bits: len, equality and hashing
# ---------------------------------------------------------------------------

def test_bits_len_returns_declared_length():
    assert len(Bits(0, 8)) == 8
    assert len(Bits('1011')) == 4


def test_bits_equal_when_value_and_length_match():
    assert Bits('101') == Bits(5, 3)


def test_bits_not_equal_when_lengths_differ_even_if_values_match():
    assert Bits('101') != Bits('0101')


def test_bits_not_equal_when_values_differ():
    assert Bits(1, 3) != Bits(2, 3)


def test_bits_not_equal_to_plain_int():
    assert (Bits(5) == 5) is False
    assert (Bits(5) != 5) is True


def test_bits_hash_equals_hash_of_integer_value():
    assert hash(Bits('101')) == hash(5)


def test_bits_equal_objects_have_equal_hashes():
    assert hash(Bits(5, 3)) == hash(Bits('101'))


def test_bits_usable_as_set_members_deduplicates_equal_values():
    assert len({Bits('1'), Bits('1')}) == 1


# ---------------------------------------------------------------------------
# Bits: bitwise operators
# ---------------------------------------------------------------------------

def test_bits_or_combines_bits():
    assert Bits('100') | Bits('001') == Bits('101')


def test_bits_or_result_length_is_max_of_operands():
    assert (Bits('1') | Bits('000')).as_bin() == '001'


def test_bits_and_keeps_common_bits():
    assert Bits('110') & Bits('011') == Bits('010')


def test_bits_and_result_length_is_max_of_operands():
    assert (Bits('111') & Bits('1')).as_bin() == '001'


def test_bits_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_bits_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) & 1


# ---------------------------------------------------------------------------
# Bits: shifts
# ---------------------------------------------------------------------------

def test_bits_lshift_appends_zeros_and_grows_length():
    shifted = Bits('101') << 2
    assert shifted.as_bin() == '10100'
    assert len(shifted) == 5
    assert shifted == Bits('10100')


def test_bits_lshift_by_zero_is_identity():
    assert Bits('101') << 0 == Bits('101')


def test_bits_rshift_drops_low_bits_and_shrinks_length():
    assert Bits('1010') >> 2 == Bits('10')


def test_bits_rshift_by_one_keeps_upper_bits():
    assert (Bits('1011') >> 1).as_bin() == '101'


def test_bits_shifts_do_not_mutate_original():
    original = Bits('101')
    _ = original << 1
    _ = original >> 1
    assert original.as_bin() == '101'


def test_bits_negative_lshift_raises_value_error():
    with pytest.raises(ValueError):
        Bits(1) << -1


# ---------------------------------------------------------------------------
# Bits: conversions
# ---------------------------------------------------------------------------

def test_bits_as_list_returns_bools_most_significant_first():
    assert Bits('101').as_list() == [True, False, True]


def test_bits_as_list_of_zero_bits_is_all_false():
    assert Bits(0, 3).as_list() == [False, False, False]


def test_bits_as_bin_pads_to_length():
    assert Bits(5, 3).as_bin() == '101'
    assert Bits(5, 6).as_bin() == '000101'
    assert Bits(1, 1).as_bin() == '1'


def test_bits_as_hex_pads_to_whole_bytes():
    assert Bits(255, 8).as_hex() == 'FF'
    assert Bits(5, 3).as_hex() == '05'
    assert Bits(0, 8).as_hex() == '00'


def test_bits_as_hex_for_twelve_bits_uses_two_bytes():
    assert Bits(0x1f, 12).as_hex() == '001F'
    assert Bits(0x123, 12).as_hex() == '0123'


def test_bits_as_hex_for_sixteen_bits():
    assert Bits(0x1234, 16).as_hex() == '1234'


def test_bits_as_hex_for_nine_bits_uses_two_bytes():
    assert Bits(0x1ff, 9).as_hex() == '01FF'


def test_bits_as_int_returns_stored_value():
    assert Bits('0x1f').as_int() == 31
    assert Bits('101').as_int() == 5


def test_bits_as_bytes_returns_big_endian_bytes():
    assert Bits(0x1234, 16).as_bytes() == b'\x12\x34'
    assert Bits(255, 8).as_bytes() == b'\xff'


def test_bits_as_bytes_pads_partial_byte_length():
    assert Bits(5, 3).as_bytes() == b'\x05'
    assert Bits(0x1f, 12).as_bytes() == b'\x00\x1f'


# ---------------------------------------------------------------------------
# Bits: classmethod constructors
# ---------------------------------------------------------------------------

def test_bits_from_list_builds_bits():
    assert Bits.from_list([True, False, True, True]) == Bits('1011')


def test_bits_from_list_accepts_ints():
    assert Bits.from_list([1, 0]) == Bits('10')


def test_bits_from_bin_builds_bits_with_string_length():
    b = Bits.from_bin('1010')
    assert b == Bits(10, 4)
    assert len(Bits.from_bin('0011')) == 4


def test_bits_from_hex_accepts_string_without_prefix():
    assert Bits.from_hex('ff') == Bits(255, 8)


def test_bits_from_hex_accepts_string_with_prefix():
    assert Bits.from_hex('0xff') == Bits(255, 8)


def test_bits_from_hex_accepts_bytes():
    assert Bits.from_hex(b'ff') == Bits(255, 8)


def test_bits_from_hex_single_digit_has_four_bits():
    assert Bits.from_hex('f').as_bin() == '1111'


def test_bits_from_hex_two_digits_with_leading_zero_has_eight_bits():
    assert Bits.from_hex('0x0f').as_bin() == '00001111'


def test_bits_from_int_builds_minimal_length_bits():
    assert Bits.from_int(5) == Bits('101')


def test_bits_from_int_with_length_pads():
    assert Bits.from_int(5, 8).as_bin() == '00000101'


def test_bits_from_int_zero_has_length_one():
    assert len(Bits.from_int(0)) == 1


def test_bits_from_bytes_builds_bits_with_eight_bits_per_byte():
    b = Bits.from_bytes(b'\xde\xad\xbe\xef')
    assert b == Bits(0xdeadbeef, 32)
    assert len(b) == 32


def test_bits_from_bytes_preserves_leading_zero_bytes_in_length():
    b = Bits.from_bytes(b'\x00\x01')
    assert len(b) == 16
    assert b.as_int() == 1


def test_bits_from_bytes_single_byte_has_eight_bits():
    b = Bits.from_bytes(b'\x05')
    assert len(b) == 8
    assert b.as_int() == 5


def test_bits_from_bytes_round_trips_through_as_bytes():
    data = b'\x00\x01\xff'
    assert Bits.from_bytes(data).as_bytes() == data


def test_bits_classmethods_return_subclass_instances():
    assert isinstance(_BitsSubclass.from_int(5), _BitsSubclass)
    assert isinstance(_BitsSubclass.from_hex('ff'), _BitsSubclass)
    assert isinstance(_BitsSubclass.from_bytes(b'\x01'), _BitsSubclass)


# ---------------------------------------------------------------------------
# Bits: repr and immutability
# ---------------------------------------------------------------------------

def test_bits_repr_shows_binary_string():
    assert repr(Bits('101')) == "Bits('101')"


def test_bits_repr_pads_to_declared_length():
    assert repr(Bits(5, 8)) == "Bits('00000101')"


def test_bits_repr_of_zero_shows_single_zero():
    assert repr(Bits(0)) == "Bits('0')"


def test_bits_repr_from_hex_has_four_bits_per_digit():
    assert repr(Bits.from_hex('0x1f')) == "Bits('000000011111')"


def test_bits_repr_uses_subclass_name():
    assert repr(_BitsSubclass.from_int(5)) == "_BitsSubclass('101')"


def test_bits_value_attribute_cannot_be_reassigned():
    b = Bits(1)
    with pytest.raises(AttributeError):
        b.val = 3


def test_bits_does_not_allow_new_attributes():
    b = Bits(1)
    with pytest.raises(AttributeError):
        b.extra = 1
