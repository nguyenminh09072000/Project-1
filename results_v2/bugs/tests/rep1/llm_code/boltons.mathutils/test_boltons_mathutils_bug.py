import binascii

import pytest

import boltons.mathutils
from boltons.mathutils import Bits, ceil, clamp, floor

VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_module_exports_are_same_objects():
    assert boltons.mathutils.Bits is Bits
    assert boltons.mathutils.clamp is clamp
    assert boltons.mathutils.ceil is ceil
    assert boltons.mathutils.floor is floor


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

def test_clamp_in_range_float_returned_unchanged():
    result = clamp(1.0, 0, 5)
    assert result == 1.0
    assert type(result) is float


def test_clamp_below_lower_returns_lower_bound_object():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_above_upper_returns_upper_bound_object():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert type(result) is int


def test_clamp_only_upper_bound_clamps_high_values():
    assert clamp(123, upper=5) == 5


def test_clamp_only_upper_bound_leaves_low_values_alone():
    assert clamp(-123, upper=5) == -123


def test_clamp_only_lower_bound_clamps_low_values():
    assert clamp(-7, lower=-3) == -3


def test_clamp_only_lower_bound_leaves_high_values_alone():
    assert clamp(7, lower=-3) == 7


def test_clamp_no_bounds_returns_value_unchanged():
    assert clamp(42) == 42
    assert clamp(-0.5) == -0.5


def test_clamp_value_equal_to_lower_bound_returned():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound_returned():
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_bounds_forces_that_value():
    assert clamp(3, 2, 2) == 2
    assert clamp(1, 2, 2) == 2


def test_clamp_upper_below_lower_raises_value_error_with_message():
    with pytest.raises(ValueError) as excinfo:
        clamp(0, 2, 1)
    assert str(excinfo.value) == 'expected upper bound (1) >= lower bound (2)'


def test_clamp_bound_validation_happens_regardless_of_value():
    with pytest.raises(ValueError):
        clamp(100, 2, 1)


def test_clamp_mixed_int_and_float_bounds_returns_int_bound():
    result = clamp(2.5, 1, 2)
    assert result == 2
    assert type(result) is int


def test_clamp_string_values_use_comparison_ordering():
    assert clamp('z', 'a', 'm') == 'm'
    assert clamp('b', 'a', 'm') == 'b'


# ---------------------------------------------------------------------------
# ceil without options
# ---------------------------------------------------------------------------

def test_ceil_no_options_rounds_positive_float_up():
    result = ceil(3.2)
    assert result == 4
    assert type(result) is int


def test_ceil_no_options_rounds_negative_float_toward_zero():
    assert ceil(-3.2) == -3


def test_ceil_no_options_integer_unchanged():
    assert ceil(4) == 4
    assert ceil(0) == 0


def test_ceil_explicit_none_options_uses_math_ceil():
    assert ceil(2.1, options=None) == 3


def test_ceil_no_options_infinity_raises_overflow_error():
    with pytest.raises(OverflowError):
        ceil(float('inf'))


def test_ceil_no_options_nan_raises_value_error():
    with pytest.raises(ValueError):
        ceil(float('nan'))


# ---------------------------------------------------------------------------
# ceil with options
#
# NOTE: the source's option-branch condition is inverted (`if i != len(options)`
# raises). As a result, ceil() with options always raises: ValueError when a
# qualifying option exists, and IndexError when none does. The tests below pin
# that current behaviour.
# ---------------------------------------------------------------------------

def test_ceil_with_options_raises_value_error_when_option_exists_above():
    with pytest.raises(ValueError) as excinfo:
        ceil(3.5, options=VALID_CABLE_CSA)
    assert str(excinfo.value) == 'no ceil options greater than or equal to: 3.5'


def test_ceil_with_options_raises_value_error_for_exact_option_match():
    with pytest.raises(ValueError):
        ceil(4, options=VALID_CABLE_CSA)


def test_ceil_with_options_raises_value_error_at_last_option():
    with pytest.raises(ValueError):
        ceil(50, options=VALID_CABLE_CSA)


def test_ceil_with_options_raises_value_error_below_all_options():
    with pytest.raises(ValueError):
        ceil(0, options=VALID_CABLE_CSA)


def test_ceil_with_options_raises_index_error_above_all_options():
    with pytest.raises(IndexError):
        ceil(51, options=VALID_CABLE_CSA)


def test_ceil_with_options_raises_index_error_for_far_above_value():
    with pytest.raises(IndexError):
        ceil(100, options=[1, 2, 3])


def test_ceil_with_empty_options_raises_index_error():
    with pytest.raises(IndexError):
        ceil(1, options=[])


def test_ceil_with_options_does_not_mutate_input_list():
    opts = [3, 1, 2]
    with pytest.raises(ValueError):
        ceil(0, options=opts)
    assert opts == [3, 1, 2]


def test_ceil_with_options_consumes_iterable_argument():
    gen = iter([3, 1, 2])
    with pytest.raises(ValueError):
        ceil(0, options=gen)
    assert list(gen) == []


# ---------------------------------------------------------------------------
# floor
#
# NOTE: the source's option-branch condition is inverted (`if options is not
# None` returns math.floor). Consequently the bisect-based option branch is
# unreachable, floor(x) with options ignores the options entirely, and
# floor(x) without options raises TypeError from sorted(None).
# ---------------------------------------------------------------------------

def test_floor_with_options_returns_math_floor_of_value():
    result = floor(3.5, options=VALID_CABLE_CSA)
    assert result == 3
    assert type(result) is int


def test_floor_with_options_does_not_snap_to_option_values():
    # Documented behaviour would give 2.5 here; current code returns math.floor.
    assert floor(2.5, options=VALID_CABLE_CSA) == 2


def test_floor_with_empty_options_still_uses_math_floor():
    assert floor(2.7, options=[]) == 2


def test_floor_with_options_negative_value():
    assert floor(-0.5, options=[1]) == -1


def test_floor_with_options_integer_value_unchanged():
    assert floor(7, options=[1, 2]) == 7


def test_floor_with_options_does_not_consume_iterable():
    gen = iter([1])
    assert floor(2.5, options=gen) == 2
    assert list(gen) == [1]


def test_floor_with_options_infinity_raises_overflow_error():
    with pytest.raises(OverflowError):
        floor(float('inf'), options=[1])


def test_floor_without_options_raises_type_error():
    with pytest.raises(TypeError, match='NoneType'):
        floor(3.5)


def test_floor_without_options_integer_also_raises_type_error():
    with pytest.raises(TypeError, match='NoneType'):
        floor(3)


def test_floor_explicit_none_options_raises_type_error():
    with pytest.raises(TypeError, match='NoneType'):
        floor(3.5, options=None)


# ---------------------------------------------------------------------------
# Bits: construction
# ---------------------------------------------------------------------------

def test_bits_default_is_zero_with_one_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1
    assert b.as_int() == 0
    assert len(b) == 1


def test_bits_int_infers_minimal_length():
    assert Bits(1).len == 1
    assert Bits(5).len == 3
    assert Bits(255).len == 8
    assert Bits(256).len == 9


def test_bits_int_explicit_length_is_kept_and_padded():
    b = Bits(5, 8)
    assert b.len == 8
    assert b.as_bin() == '00000101'


def test_bits_explicit_zero_length_allowed_for_zero_value():
    b = Bits(0, 0)
    assert b.val == 0
    assert b.len == 0


def test_bits_value_equal_to_power_of_two_accepted_with_length():
    # Source check is `val > 2 ** len_`, so 4 is accepted in 2 bits (off-by-one).
    b = Bits(4, 2)
    assert b.val == 4
    assert b.len == 2


def test_bits_value_exceeding_length_raises_with_message():
    with pytest.raises(ValueError) as excinfo:
        Bits(5, 2)
    assert str(excinfo.value) == 'value 5 cannot be represented with 2 bits'


def test_bits_value_one_past_power_of_two_boundary_raises():
    with pytest.raises(ValueError):
        Bits(9, 3)


def test_bits_negative_int_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        Bits(-1)
    assert str(excinfo.value) == 'Bits cannot represent negative values'


def test_bits_negative_int_with_length_raises_value_error():
    with pytest.raises(ValueError):
        Bits(-1, 8)


def test_bits_bool_rejected_as_bad_type():
    with pytest.raises(TypeError) as excinfo:
        Bits(True)
    assert str(excinfo.value) == 'initialized with bad type: bool'


def test_bits_float_rejected_as_bad_type():
    with pytest.raises(TypeError) as excinfo:
        Bits(1.0)
    assert str(excinfo.value) == 'initialized with bad type: float'


def test_bits_none_rejected_as_bad_type():
    with pytest.raises(TypeError) as excinfo:
        Bits(None)
    assert str(excinfo.value) == 'initialized with bad type: NoneType'


def test_bits_dict_rejected_as_bad_type():
    with pytest.raises(TypeError) as excinfo:
        Bits({})
    assert str(excinfo.value) == 'initialized with bad type: dict'


def test_bits_tuple_rejected_as_bad_type():
    with pytest.raises(TypeError) as excinfo:
        Bits((1, 0))
    assert str(excinfo.value) == 'initialized with bad type: tuple'


def test_bits_from_binary_string():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_empty_string_is_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_empty_string_with_explicit_length():
    b = Bits('', 4)
    assert b.val == 0
    assert b.len == 4


def test_bits_binary_string_with_explicit_length_pads():
    b = Bits('101', 6)
    assert b.len == 6
    assert b.as_bin() == '000101'


def test_bits_binary_string_invalid_digit_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_from_hex_prefixed_string():
    b = Bits('0x1f')
    assert b.val == 31
    assert b.len == 8


def test_bits_hex_string_length_is_four_bits_per_digit():
    assert Bits('0xabc').len == 12


def test_bits_hex_string_with_explicit_length_not_recomputed():
    b = Bits('0x1f', 16)
    assert b.val == 31
    assert b.len == 16


def test_bits_hex_string_value_too_large_for_explicit_length_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits('0x1f', 4)
    assert str(excinfo.value) == 'value 31 cannot be represented with 4 bits'


def test_bits_hex_prefix_only_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0x')


def test_bits_from_bytes_decodes_ascii_bit_string():
    b = Bits(b'1101')
    assert b.val == 13
    assert b.len == 4


def test_bits_from_non_ascii_bytes_raises_unicode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


def test_bits_from_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_from_list_uses_truthiness_of_elements():
    b = Bits([2, 0, 1, 0])
    assert b.val == 10
    assert b.len == 4


def test_bits_from_empty_list_is_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_from_list_with_explicit_length():
    b = Bits([True], 4)
    assert b.val == 1
    assert b.len == 4


def test_bits_uses_slots_no_instance_dict():
    b = Bits(5)
    assert not hasattr(b, '__dict__')
    with pytest.raises(AttributeError):
        b.extra = 1


# ---------------------------------------------------------------------------
# Bits: indexing
# ---------------------------------------------------------------------------

def test_bits_getitem_returns_bools_most_significant_first():
    b = Bits(0b101)
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True


def test_bits_getitem_respects_padded_length():
    b = Bits(1, 4)
    assert b[0] is False
    assert b[1] is False
    assert b[2] is False
    assert b[3] is True


def test_bits_getitem_zero_value_single_bit():
    b = Bits(0)
    assert b[0] is False


def test_bits_getitem_index_at_length_raises_index_error():
    with pytest.raises(IndexError) as excinfo:
        Bits(0)[1]
    assert excinfo.value.args == (1,)


def test_bits_getitem_index_past_length_raises_index_error():
    with pytest.raises(IndexError) as excinfo:
        Bits(5)[3]
    assert excinfo.value.args == (3,)


def test_bits_getitem_negative_index_does_not_wrap():
    # Source has no negative-index check; out-of-range bit reads as False.
    assert Bits(5)[-1] is False
    assert Bits(7)[-1] is False


def test_bits_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(5)['a']
    assert excinfo.value.args == (str,)


def test_bits_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(5)[1.0]
    assert excinfo.value.args == (float,)


def test_bits_getitem_bool_key_rejected_as_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(5)[True]
    assert excinfo.value.args == (bool,)


def test_bits_getitem_slice_returns_bits_instance():
    s = Bits(0b1010, 4)[0:2]
    assert isinstance(s, Bits)
    assert s == Bits(2, 2)
    assert s.as_bin() == '10'


def test_bits_getitem_slice_from_tail():
    assert Bits(5)[1:] == Bits(1, 2)


def test_bits_getitem_empty_slice_is_zero_length():
    s = Bits(5)[1:1]
    assert s.len == 0
    assert s.val == 0


def test_bits_getitem_slice_with_step():
    assert Bits(0b110)[::2] == Bits(2, 2)


def test_bits_len_returns_length():
    assert len(Bits(5)) == 3
    assert len(Bits(5, 8)) == 8


# ---------------------------------------------------------------------------
# Bits: equality and hashing
# ---------------------------------------------------------------------------

def test_bits_eq_same_value_and_length():
    assert Bits(5) == Bits(5)
    assert Bits(5) == Bits('101')


def test_bits_eq_same_value_different_length_not_equal():
    assert not (Bits(5, 3) == Bits(5, 4))
    assert Bits(5, 3) != Bits(5, 4)


def test_bits_eq_different_value_not_equal():
    assert Bits(5) != Bits(4)


def test_bits_eq_non_bits_returns_not_implemented():
    assert Bits.__eq__(Bits(5), 5) is NotImplemented


def test_bits_eq_against_int_is_false():
    assert (Bits(5) == 5) is False
    assert (Bits(5) != 5) is True


def test_bits_eq_subclass_instance_is_not_equal():
    class Flags(Bits):
        pass

    assert (Bits(5) == Flags(5)) is False


def test_bits_hash_matches_int_value_hash():
    assert hash(Bits(5)) == hash(5)


def test_bits_hash_ignores_length():
    assert hash(Bits(5, 3)) == hash(Bits(5, 8))


def test_bits_set_keeps_unequal_values_with_same_hash():
    assert len({Bits(5, 3), Bits(5, 8)}) == 2


def test_bits_usable_as_dict_key_for_equal_values():
    d = {Bits(5): 'x'}
    assert d[Bits('101')] == 'x'


# ---------------------------------------------------------------------------
# Bits: bitwise operators
# ---------------------------------------------------------------------------

def test_bits_or_combines_values():
    assert (Bits(0b1010, 4) | Bits(0b0101, 4)) == Bits(15, 4)


def test_bits_or_uses_max_length_of_operands():
    result = Bits(1, 1) | Bits(2, 2)
    assert result == Bits(3, 2)
    assert result.len == 2
    assert result.as_bin() == '11'


def test_bits_or_length_is_max_even_when_left_is_longer():
    assert (Bits(1, 1) | Bits(0, 5)).len == 5


def test_bits_or_result_exceeding_length_raises():
    # Bits(4, 2) holds 4 (accepted by the off-by-one check); OR with 1 -> 5.
    with pytest.raises(ValueError) as excinfo:
        Bits(4, 2) | Bits(1, 2)
    assert str(excinfo.value) == 'value 5 cannot be represented with 2 bits'


def test_bits_or_non_bits_returns_not_implemented():
    assert Bits.__or__(Bits(1), 1) is NotImplemented


def test_bits_or_with_int_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_bits_and_keeps_common_bits():
    assert (Bits(0b1100, 4) & Bits(0b1010, 4)) == Bits(0b1000, 4)


def test_bits_and_uses_max_length():
    result = Bits(6, 3) & Bits(3, 2)
    assert result == Bits(2, 3)
    assert result.len == 3


def test_bits_and_non_bits_returns_not_implemented():
    assert Bits.__and__(Bits(1), 1) is NotImplemented


def test_bits_and_with_int_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) & 1


# ---------------------------------------------------------------------------
# Bits: shifts
# ---------------------------------------------------------------------------

def test_bits_lshift_increases_value_and_length():
    result = Bits(1, 1) << 3
    assert result == Bits(8, 4)
    assert result.len == 4


def test_bits_lshift_zero_is_unchanged():
    assert (Bits(5) << 0) == Bits(5)


def test_bits_lshift_zero_value_still_grows_length():
    result = Bits(0) << 2
    assert result.val == 0
    assert result.len == 3


def test_bits_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        Bits(5) << -1
    assert 'negative shift count' in str(excinfo.value)


def test_bits_rshift_drops_low_bits_and_shortens():
    result = Bits(0b1010, 4) >> 2
    assert result == Bits(2, 2)
    assert result.len == 2


def test_bits_rshift_to_zero_length():
    result = Bits(0b1010, 4) >> 4
    assert result.val == 0
    assert result.len == 0


def test_bits_rshift_past_length_gives_negative_length():
    # Source performs no validation of the resulting length.
    result = Bits(0b1010, 4) >> 5
    assert result.val == 0
    assert result.len == -1


def test_bits_rshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits(5) >> -1


# ---------------------------------------------------------------------------
# Bits: conversions
# ---------------------------------------------------------------------------

def test_bits_as_list_most_significant_first():
    assert Bits(5).as_list() == [True, False, True]


def test_bits_as_list_respects_explicit_length():
    assert Bits(5, 4).as_list() == [False, True, False, True]


def test_bits_as_list_zero_is_single_false():
    assert Bits(0).as_list() == [False]


def test_bits_as_bin_minimal_length():
    assert Bits(5).as_bin() == '101'
    assert Bits(0).as_bin() == '0'


def test_bits_as_bin_padded_length():
    assert Bits(5, 6).as_bin() == '000101'


def test_bits_as_hex_pads_to_whole_bytes():
    assert Bits(5).as_hex() == '05'
    assert Bits(0, 1).as_hex() == '00'


def test_bits_as_hex_is_uppercase():
    assert Bits(0xff, 8).as_hex() == 'FF'
    assert Bits(0xab, 8).as_hex() == 'AB'


def test_bits_as_hex_nine_bits_uses_two_bytes():
    assert Bits(0x1ff, 9).as_hex() == '01FF'


def test_bits_as_hex_sixteen_bits():
    assert Bits(0x1234, 16).as_hex() == '1234'


def test_bits_as_hex_twelve_bits_uses_two_bytes():
    assert Bits(0xabc, 12).as_hex() == '0ABC'


def test_bits_as_int_returns_value():
    assert Bits(0xbeef, 16).as_int() == 0xbeef


def test_bits_as_bytes_big_endian():
    assert Bits(0x1234, 16).as_bytes() == b'\x12\x34'


def test_bits_as_bytes_pads_short_value():
    assert Bits(5).as_bytes() == b'\x05'


def test_bits_as_bytes_nine_bits():
    assert Bits(0x1ff, 9).as_bytes() == b'\x01\xff'


def test_bits_as_bytes_zero_byte():
    assert Bits(0, 8).as_bytes() == b'\x00'


# ---------------------------------------------------------------------------
# Bits: alternate constructors
# ---------------------------------------------------------------------------

def test_bits_from_list_classmethod():
    b = Bits.from_list([True, False, True])
    assert isinstance(b, Bits)
    assert b == Bits(5)


def test_bits_from_list_empty_is_zero_length():
    assert Bits.from_list([]).len == 0


def test_bits_from_bin_string():
    assert Bits.from_bin('0101') == Bits(5, 4)


def test_bits_from_bin_bytes():
    assert Bits.from_bin(b'101') == Bits(5, 3)


def test_bits_from_bin_hex_prefixed_string_parsed_as_hex():
    b = Bits.from_bin('0x1f')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_hex_string_without_prefix():
    assert Bits.from_hex('ff') == Bits(255, 8)


def test_bits_from_hex_bytes_without_prefix():
    assert Bits.from_hex(b'0a') == Bits(10, 8)


def test_bits_from_hex_string_with_prefix_unchanged():
    assert Bits.from_hex('0x1f') == Bits(31, 8)


def test_bits_from_hex_odd_digit_count_length():
    assert Bits.from_hex('abc').len == 12


def test_bits_from_hex_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_bits_from_hex_non_string_raises_attribute_error():
    with pytest.raises(AttributeError):
        Bits.from_hex(123)


def test_bits_from_int_infers_length():
    assert Bits.from_int(5) == Bits(5)


def test_bits_from_int_explicit_length():
    b = Bits.from_int(5, 8)
    assert b.len == 8
    assert b.val == 5


def test_bits_from_int_zero_has_one_bit():
    assert Bits.from_int(0).len == 1


def test_bits_from_int_negative_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_int(-1)


def test_bits_from_int_value_too_large_for_length_raises():
    with pytest.raises(ValueError):
        Bits.from_int(5, 2)


def test_bits_from_bytes_single_byte():
    b = Bits.from_bytes(b'\xff')
    assert b == Bits(255, 8)


def test_bits_from_bytes_two_bytes_length_sixteen():
    b = Bits.from_bytes(b'\x01\x02')
    assert b == Bits(0x0102, 16)
    assert b.len == 16


def test_bits_from_bytes_zero_byte_has_eight_bits():
    b = Bits.from_bytes(b'\x00')
    assert b.val == 0
    assert b.len == 8


def test_bits_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')


def test_bits_from_bytes_round_trip_via_as_bytes():
    data = b'\xde\xad'
    assert Bits.from_bytes(data).as_bytes() == data


def test_bits_from_bytes_matches_hexlify_source():
    data = b'\x00\x01'
    assert Bits.from_bytes(data).as_bin() == '0000000000000001'
    assert binascii.hexlify(data) == b'0001'


# ---------------------------------------------------------------------------
# Bits: repr
# ---------------------------------------------------------------------------

def test_bits_repr_minimal_length():
    assert repr(Bits(5)) == "Bits('101')"


def test_bits_repr_padded_length():
    assert repr(Bits(5, 6)) == "Bits('000101')"


def test_bits_repr_zero():
    assert repr(Bits(0)) == "Bits('0')"


def test_bits_repr_uses_subclass_name():
    class Flags(Bits):
        pass

    assert repr(Flags(5)) == "Flags('101')"
