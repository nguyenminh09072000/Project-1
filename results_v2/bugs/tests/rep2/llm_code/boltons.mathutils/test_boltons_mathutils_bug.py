import pytest

import boltons.mathutils
from boltons.mathutils import Bits, ceil, clamp, floor

VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


class SubBits(Bits):
    pass


def test_module_exports_public_names():
    assert boltons.mathutils.Bits is Bits
    assert boltons.mathutils.clamp is clamp
    assert boltons.mathutils.ceil is ceil
    assert boltons.mathutils.floor is floor


# ---------------------------------------------------------------- clamp

def test_clamp_value_within_range_is_unchanged():
    result = clamp(1.0, 0, 5)
    assert result == 1.0
    assert type(result) is float


def test_clamp_below_lower_returns_lower_bound():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_above_upper_returns_upper_bound():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert type(result) is int


def test_clamp_only_upper_given_lower_defaults_to_negative_infinity():
    assert clamp(123, upper=5) == 5
    assert clamp(-123, upper=5) == -123


def test_clamp_only_lower_given_upper_defaults_to_positive_infinity():
    assert clamp(-123, lower=-10) == -10
    assert clamp(123, lower=-10) == 123


def test_clamp_without_bounds_returns_value():
    assert clamp(42) == 42
    assert clamp(-1.5) == -1.5


def test_clamp_value_equal_to_bounds_is_returned():
    assert clamp(0, 0, 5) == 0
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_lower_and_upper_returns_that_bound():
    assert clamp(3, 2, 2) == 2
    assert clamp(1, 2, 2) == 2
    assert clamp(9, 2, 2) == 2


def test_clamp_upper_below_lower_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        clamp(1, 5, 0)
    assert str(excinfo.value) == 'expected upper bound (0) >= lower bound (5)'


def test_clamp_upper_below_lower_raises_even_when_value_in_range():
    with pytest.raises(ValueError):
        clamp(2.5, lower=3, upper=2)


def test_clamp_upper_below_lower_message_uses_repr_of_floats():
    with pytest.raises(ValueError) as excinfo:
        clamp(0, 1.5, -2.5)
    assert str(excinfo.value) == 'expected upper bound (-2.5) >= lower bound (1.5)'


def test_clamp_upper_negative_infinity_returns_negative_infinity():
    # -inf is not less than the default lower bound (-inf), so no error.
    assert clamp(5, upper=float('-inf')) == float('-inf')


# ---------------------------------------------------------------- ceil
# NOTE: the options branch of ceil() has an inverted condition
# (`if i != len(options)` raises), so it never returns a value.
# These tests pin the actual behavior.

def test_ceil_without_options_rounds_up_to_int():
    result = ceil(3.5)
    assert result == 4
    assert type(result) is int


def test_ceil_without_options_integer_input_unchanged():
    assert ceil(4) == 4


def test_ceil_without_options_negative_fraction():
    assert ceil(-3.5) == -3


def test_ceil_without_options_zero():
    assert ceil(0) == 0
    assert ceil(0.0) == 0


def test_ceil_explicit_none_options_behaves_like_omitted():
    assert ceil(2.1, None) == 3


def test_ceil_with_options_inside_range_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        ceil(3.5, options=VALID_CABLE_CSA)
    assert str(excinfo.value) == 'no ceil options greater than or equal to: 3.5'


def test_ceil_with_options_exact_match_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        ceil(4, options=VALID_CABLE_CSA)
    assert str(excinfo.value) == 'no ceil options greater than or equal to: 4'


def test_ceil_with_options_equal_to_largest_option_raises_value_error():
    with pytest.raises(ValueError):
        ceil(50, options=VALID_CABLE_CSA)


def test_ceil_with_options_above_all_options_raises_index_error():
    with pytest.raises(IndexError):
        ceil(100, options=VALID_CABLE_CSA)


def test_ceil_with_empty_options_raises_index_error():
    with pytest.raises(IndexError):
        ceil(1, options=[])


def test_ceil_with_set_options_above_all_raises_index_error():
    with pytest.raises(IndexError):
        ceil(3.5, options={1, 2, 3})


def test_ceil_with_set_options_inside_range_raises_value_error():
    with pytest.raises(ValueError):
        ceil(2.5, options={1, 2, 3})


# ---------------------------------------------------------------- floor
# NOTE: the options branch of floor() has an inverted condition
# (`if options is not None` delegates to math.floor and ignores options),
# so floor() without options fails inside sorted(None).

def test_floor_with_options_returns_math_floor_of_x():
    result = floor(3.5, options=VALID_CABLE_CSA)
    assert result == 3
    assert type(result) is int


def test_floor_with_options_integral_float():
    assert floor(2.5, options=VALID_CABLE_CSA) == 2


def test_floor_with_options_negative_value():
    assert floor(-3.5, options=[1]) == -4


def test_floor_with_empty_options_still_uses_math_floor():
    assert floor(3.5, options=[]) == 3


def test_floor_with_options_ignores_option_values():
    assert floor(7, options=[100]) == 7


def test_floor_without_options_raises_type_error():
    with pytest.raises(TypeError, match='NoneType'):
        floor(3.5)


def test_floor_explicit_none_options_raises_type_error():
    with pytest.raises(TypeError, match='NoneType'):
        floor(3.5, None)


# ---------------------------------------------------------------- Bits: construction

def test_bits_init_default_is_single_zero_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_init_int_length_is_bit_length():
    assert Bits(1).len == 1
    assert Bits(5).len == 3
    assert Bits(255).len == 8
    assert Bits(256).len == 9


def test_bits_init_int_with_explicit_length():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_init_zero_with_explicit_length():
    b = Bits(0, 4)
    assert b.val == 0
    assert b.len == 4


def test_bits_init_value_exceeding_length_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        Bits(5, 2)
    assert str(excinfo.value) == 'value 5 cannot be represented with 2 bits'


def test_bits_init_value_one_below_limit_accepted():
    b = Bits(3, 2)
    assert b.val == 3
    assert b.len == 2


def test_bits_init_value_equal_to_power_of_two_is_accepted():
    # Boundary quirk: the check is `val > 2 ** len_`, so val == 2 ** len_ passes.
    b = Bits(4, 2)
    assert b.val == 4
    assert b.len == 2


def test_bits_init_negative_int_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        Bits(-1)
    assert str(excinfo.value) == 'Bits cannot represent negative values'


def test_bits_init_negative_int_with_length_raises_value_error():
    with pytest.raises(ValueError, match='negative values'):
        Bits(-1, 8)


def test_bits_init_list_of_bools():
    b = Bits([True, False, True])
    assert b.val == 5
    assert b.len == 3


def test_bits_init_list_uses_truthiness():
    b = Bits([1, 0, 0])
    assert b.val == 4
    assert b.len == 3


def test_bits_init_empty_list_is_zero_length():
    b = Bits([])
    assert b.val == 0
    assert b.len == 0


def test_bits_init_list_with_explicit_length():
    b = Bits([True, False, True], 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_init_list_too_large_for_explicit_length_raises():
    with pytest.raises(ValueError, match='value 15 cannot be represented with 2 bits'):
        Bits([1, 1, 1, 1], 2)


def test_bits_init_binary_string():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_binary_string_keeps_leading_zeros_in_length():
    b = Bits('0001')
    assert b.val == 1
    assert b.len == 4


def test_bits_init_empty_string_is_zero_length():
    b = Bits('')
    assert b.val == 0
    assert b.len == 0


def test_bits_init_hex_string_length_is_four_bits_per_digit():
    b = Bits('0x1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_init_hex_string_with_leading_zero_digits():
    b = Bits('0x001F')
    assert b.val == 31
    assert b.len == 16


def test_bits_init_hex_string_with_explicit_length_overrides_digit_count():
    b = Bits('0x1F', 16)
    assert b.val == 31
    assert b.len == 16


def test_bits_init_hex_string_value_exceeding_explicit_length_raises():
    with pytest.raises(ValueError, match='value 31 cannot be represented with 4 bits'):
        Bits('0x1F', 4)


def test_bits_init_invalid_binary_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_init_hex_prefix_only_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0x')


def test_bits_init_negative_binary_string_raises_value_error():
    with pytest.raises(ValueError, match='negative values'):
        Bits('-1')


def test_bits_init_bytes_binary():
    b = Bits(b'101')
    assert b.val == 5
    assert b.len == 3


def test_bits_init_bytes_hex_prefix():
    b = Bits(b'0x0F')
    assert b.val == 15
    assert b.len == 8


def test_bits_init_non_ascii_bytes_raises_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


def test_bits_init_float_raises_type_error():
    with pytest.raises(TypeError, match='initialized with bad type: float'):
        Bits(1.0)


def test_bits_init_none_raises_type_error():
    with pytest.raises(TypeError, match='initialized with bad type: NoneType'):
        Bits(None)


def test_bits_init_bool_raises_type_error():
    # type(True) is bool, not int, so the exact-type check rejects it.
    with pytest.raises(TypeError, match='initialized with bad type: bool'):
        Bits(True)


def test_bits_init_tuple_raises_type_error():
    with pytest.raises(TypeError, match='initialized with bad type: tuple'):
        Bits((1, 0))


def test_bits_slots_prevent_arbitrary_attributes():
    b = Bits(5)
    assert not hasattr(b, '__dict__')
    with pytest.raises(AttributeError):
        b.extra = 1


# ---------------------------------------------------------------- Bits: __getitem__

def test_bits_getitem_int_index_is_msb_first():
    b = Bits(5)  # '101'
    assert b[0] is True
    assert b[1] is False
    assert b[2] is True


def test_bits_getitem_returns_bool():
    assert isinstance(Bits(5)[0], bool)
    assert isinstance(Bits(5)[1], bool)


def test_bits_getitem_padded_zeros_are_false():
    b = Bits(0, 4)
    assert [b[k] for k in range(4)] == [False, False, False, False]


def test_bits_getitem_index_at_length_raises_index_error():
    with pytest.raises(IndexError) as excinfo:
        Bits(5)[3]
    assert excinfo.value.args == (3,)


def test_bits_getitem_index_past_length_raises_index_error():
    with pytest.raises(IndexError):
        Bits(5)[10]


def test_bits_getitem_negative_index_does_not_wrap():
    # Quirk: negative indices shift by a count >= len, so they read False
    # instead of indexing from the end.
    assert Bits(5)[-1] is False
    assert Bits(7)[-1] is False


def test_bits_getitem_str_key_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(5)['a']
    assert excinfo.value.args == (str,)


def test_bits_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(5)[1.0]
    assert excinfo.value.args == (float,)


def test_bits_getitem_bool_key_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(5)[True]
    assert excinfo.value.args == (bool,)


def test_bits_getitem_slice_returns_bits_of_substring():
    result = Bits(5)[0:2]
    assert isinstance(result, Bits)
    assert result.val == 2
    assert result.len == 2
    assert result == Bits(2)


def test_bits_getitem_slice_preserves_zero_padding_in_length():
    result = Bits(0, 8)[0:3]
    assert result.val == 0
    assert result.len == 3


def test_bits_getitem_slice_of_padded_value():
    result = Bits(5, 8)[4:]  # '0101'
    assert result.val == 5
    assert result.len == 4


def test_bits_getitem_empty_slice_returns_zero_length_bits():
    result = Bits(5)[1:1]
    assert result.val == 0
    assert result.len == 0


def test_bits_getitem_slice_with_negative_step_reverses():
    result = Bits('110')[::-1]  # '011'
    assert result.val == 3
    assert result.len == 3


# ---------------------------------------------------------------- Bits: __len__

def test_bits_len_returns_bit_length():
    assert len(Bits(5)) == 3
    assert len(Bits(5, 8)) == 8
    assert len(Bits()) == 1


def test_bits_len_of_empty_bits_is_zero():
    assert len(Bits('')) == 0


# ---------------------------------------------------------------- Bits: __eq__

def test_bits_eq_same_value_and_length_is_equal():
    assert Bits(5) == Bits('101')
    assert not (Bits(5) != Bits('101'))


def test_bits_eq_same_value_different_length_is_not_equal():
    assert (Bits(5) == Bits(5, 8)) is False
    assert Bits(5) != Bits(5, 8)


def test_bits_eq_different_value_is_not_equal():
    assert Bits(5) != Bits(4)


def test_bits_eq_with_non_bits_returns_not_implemented():
    assert Bits(5).__eq__(5) is NotImplemented
    assert (Bits(5) == 5) is False
    assert Bits(5) != 5


def test_bits_eq_with_subclass_instance_is_not_equal():
    # Strict type check: subclass instances are not equal to base instances.
    assert (SubBits(5) == Bits(5)) is False


# ---------------------------------------------------------------- Bits: bitwise ops

def test_bits_or_combines_values_and_takes_max_length():
    result = Bits(5) | Bits(2)
    assert result.val == 7
    assert result.len == 3


def test_bits_or_keeps_longer_length():
    result = Bits(1, 4) | Bits(2, 2)
    assert result.val == 3
    assert result.len == 4
    assert result.as_bin() == '0011'


def test_bits_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) | 5


def test_bits_and_masks_values_and_takes_max_length():
    result = Bits(6) & Bits(3)
    assert result.val == 2
    assert result.len == 3


def test_bits_and_keeps_longer_length():
    result = Bits(5, 8) & Bits(4)
    assert result.val == 4
    assert result.len == 8


def test_bits_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(5) & 5


# ---------------------------------------------------------------- Bits: shifts

def test_bits_lshift_shifts_value_and_extends_length():
    result = Bits(5) << 2
    assert result.val == 20
    assert result.len == 5


def test_bits_lshift_by_zero_is_equal_to_original():
    assert (Bits(5) << 0) == Bits(5)


def test_bits_lshift_zero_value_extends_length():
    result = Bits(0) << 3
    assert result.val == 0
    assert result.len == 4


def test_bits_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError, match='negative shift count'):
        Bits(5) << -1


def test_bits_rshift_shifts_value_and_shrinks_length():
    result = Bits(5) >> 1
    assert result.val == 2
    assert result.len == 2


def test_bits_rshift_to_zero_length():
    result = Bits(5) >> 3
    assert result.val == 0
    assert result.len == 0


def test_bits_rshift_past_length_produces_negative_length():
    # Quirk: the constructor's bound check (0 > 2 ** -1) passes, so a negative
    # length is stored. Do not call len() on this object.
    result = Bits(5) >> 4
    assert result.val == 0
    assert result.len == -1


def test_bits_rshift_negative_count_raises_value_error():
    with pytest.raises(ValueError, match='negative shift count'):
        Bits(5) >> -1


# ---------------------------------------------------------------- Bits: hash

def test_bits_hash_matches_hash_of_int_value():
    assert hash(Bits(5)) == hash(5)


def test_bits_hash_equal_objects_hash_equal():
    assert hash(Bits('101')) == hash(Bits(5))


def test_bits_usable_as_dict_key():
    d = {Bits(5): 'five'}
    assert d[Bits('101')] == 'five'


# ---------------------------------------------------------------- Bits: as_list

def test_bits_as_list_returns_bools_msb_first():
    result = Bits(5).as_list()
    assert result == [True, False, True]
    assert all(isinstance(x, bool) for x in result)


def test_bits_as_list_includes_padding():
    assert Bits(1, 4).as_list() == [False, False, False, True]


def test_bits_as_list_default_zero():
    assert Bits().as_list() == [False]


# ---------------------------------------------------------------- Bits: as_bin

def test_bits_as_bin_minimal_width():
    assert Bits(5).as_bin() == '101'
    assert Bits(0).as_bin() == '0'


def test_bits_as_bin_pads_to_explicit_length():
    assert Bits(5, 8).as_bin() == '00000101'


def test_bits_as_bin_zero_padded():
    assert Bits(0, 4).as_bin() == '0000'


# ---------------------------------------------------------------- Bits: as_hex

def test_bits_as_hex_single_byte_is_zero_padded():
    assert Bits(5).as_hex() == '05'


def test_bits_as_hex_zero_value():
    assert Bits(0).as_hex() == '00'


def test_bits_as_hex_is_uppercase():
    assert Bits(255).as_hex() == 'FF'
    assert Bits(0xab).as_hex() == 'AB'


def test_bits_as_hex_nine_bits_uses_two_bytes():
    assert Bits(256).as_hex() == '0100'


def test_bits_as_hex_partial_byte_rounds_up_to_whole_bytes():
    assert Bits(0xABC, 12).as_hex() == '0ABC'
    assert Bits(1, 1).as_hex() == '01'


def test_bits_as_hex_explicit_length_pads_digits():
    assert Bits(0x1F, 16).as_hex() == '001F'


# ---------------------------------------------------------------- Bits: as_int

def test_bits_as_int_returns_value():
    result = Bits(5, 8).as_int()
    assert result == 5
    assert type(result) is int


# ---------------------------------------------------------------- Bits: as_bytes

def test_bits_as_bytes_single_byte():
    assert Bits(5).as_bytes() == b'\x05'


def test_bits_as_bytes_two_bytes_big_endian():
    assert Bits(0x1234, 16).as_bytes() == b'\x12\x34'


def test_bits_as_bytes_nine_bits_has_leading_byte():
    assert Bits(256).as_bytes() == b'\x01\x00'


def test_bits_as_bytes_partial_byte_width():
    assert Bits(0xABC, 12).as_bytes() == b'\x0a\xbc'


# ---------------------------------------------------------------- Bits: from_list

def test_bits_from_list_builds_bits():
    b = Bits.from_list([True, False, True])
    assert b == Bits(5)
    assert b.len == 3


def test_bits_from_list_empty_is_zero_length():
    b = Bits.from_list([])
    assert b.val == 0
    assert b.len == 0


# ---------------------------------------------------------------- Bits: from_bin

def test_bits_from_bin_string():
    assert Bits.from_bin('101') == Bits(5)


def test_bits_from_bin_keeps_leading_zeros_in_length():
    b = Bits.from_bin('0010')
    assert b.val == 2
    assert b.len == 4


def test_bits_from_bin_invalid_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits.from_bin('12')


# ---------------------------------------------------------------- Bits: from_hex

def test_bits_from_hex_without_prefix():
    b = Bits.from_hex('1F')
    assert b.val == 31
    assert b.len == 8


def test_bits_from_hex_with_prefix_equals_without_prefix():
    assert Bits.from_hex('0x1F') == Bits.from_hex('1F')
    assert Bits.from_hex('0x1F').len == 8


def test_bits_from_hex_bytes_input():
    assert Bits.from_hex(b'1F') == Bits(31, 8)


def test_bits_from_hex_length_from_digit_count():
    b = Bits.from_hex('001F')
    assert b.val == 31
    assert b.len == 16


def test_bits_from_hex_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_bits_from_hex_invalid_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('XYZ')


# ---------------------------------------------------------------- Bits: from_int

def test_bits_from_int_default_length():
    b = Bits.from_int(5)
    assert b == Bits(5)
    assert b.len == 3


def test_bits_from_int_explicit_length():
    b = Bits.from_int(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_from_int_negative_raises_value_error():
    with pytest.raises(ValueError, match='negative values'):
        Bits.from_int(-1)


# ---------------------------------------------------------------- Bits: from_bytes

def test_bits_from_bytes_single_byte():
    b = Bits.from_bytes(b'\x05')
    assert b.val == 5
    assert b.len == 8


def test_bits_from_bytes_multi_byte_value_and_length():
    b = Bits.from_bytes(b'\x12\x34')
    assert b.val == 0x1234
    assert b.len == 16


def test_bits_from_bytes_preserves_leading_zero_byte():
    b = Bits.from_bytes(b'\x00\x01')
    assert b.val == 1
    assert b.len == 16
    assert b.as_bin() == '0000000000000001'


def test_bits_from_bytes_round_trip():
    assert Bits.from_bytes(b'\xde\xad').as_bytes() == b'\xde\xad'


def test_bits_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')


# ---------------------------------------------------------------- Bits: __repr__

def test_bits_repr_shows_class_and_binary_string():
    assert repr(Bits(5)) == "Bits('101')"


def test_bits_repr_includes_padding():
    assert repr(Bits(5, 8)) == "Bits('00000101')"


def test_bits_repr_zero():
    assert repr(Bits()) == "Bits('0')"


def test_bits_repr_uses_subclass_name():
    assert repr(SubBits(5)) == "SubBits('101')"


def test_bits_classmethods_preserve_subclass():
    assert isinstance(SubBits.from_bin('101'), SubBits)
    assert isinstance(SubBits.from_int(5), SubBits)
    assert isinstance(SubBits.from_hex('1F'), SubBits)
    assert isinstance(SubBits.from_list([True]), SubBits)
    assert isinstance(SubBits.from_bytes(b'\x01'), SubBits)
