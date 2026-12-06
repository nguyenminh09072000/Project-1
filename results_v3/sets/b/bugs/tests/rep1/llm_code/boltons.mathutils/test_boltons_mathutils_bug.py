import binascii

import pytest

import boltons.mathutils
from boltons.mathutils import Bits, ceil, clamp, floor

VALID_CABLE_CSA = [1.5, 2.5, 4, 6, 10, 25, 35, 50]


class SubBits(Bits):
    pass


# --- module surface ---------------------------------------------------------

def test_module_exports_public_names():
    assert boltons.mathutils.clamp is clamp
    assert boltons.mathutils.ceil is ceil
    assert boltons.mathutils.floor is floor
    assert boltons.mathutils.Bits is Bits


# --- clamp ------------------------------------------------------------------

def test_clamp_value_inside_range_returned_unchanged():
    result = clamp(1.0, 0, 5)
    assert result == 1.0
    assert type(result) is float


def test_clamp_below_lower_bound_returns_lower_bound():
    result = clamp(-1.0, 0, 5)
    assert result == 0
    assert type(result) is int


def test_clamp_above_upper_bound_returns_upper_bound():
    result = clamp(101.0, 0, 5)
    assert result == 5
    assert type(result) is int


def test_clamp_only_upper_bound_keyword_clamps_high_value():
    result = clamp(123, upper=5)
    assert result == 5
    assert type(result) is int


def test_clamp_only_upper_bound_keyword_keeps_low_value():
    assert clamp(3, upper=5) == 3


def test_clamp_only_lower_bound_keyword_clamps_low_value():
    result = clamp(-5, lower=0)
    assert result == 0
    assert type(result) is int


def test_clamp_only_lower_bound_keyword_keeps_high_value():
    assert clamp(10, lower=0) == 10


def test_clamp_default_bounds_return_value_unchanged():
    assert clamp(42) == 42
    assert clamp(-0.5) == -0.5


def test_clamp_default_bounds_with_infinities():
    assert clamp(float('inf')) == float('inf')
    assert clamp(float('-inf')) == float('-inf')


def test_clamp_value_equal_to_lower_bound_is_returned():
    assert clamp(0, 0, 5) == 0


def test_clamp_value_equal_to_upper_bound_is_returned():
    assert clamp(5, 0, 5) == 5


def test_clamp_equal_bounds_collapse_to_that_bound():
    assert clamp(7, 2, 2) == 2
    assert clamp(-7, 2, 2) == 2


def test_clamp_upper_less_than_lower_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        clamp(1, 5, 0)
    assert str(excinfo.value) == 'expected upper bound (0) >= lower bound (5)'


def test_clamp_upper_less_than_lower_with_float_bounds_raises():
    with pytest.raises(ValueError) as excinfo:
        clamp(0.5, 1.0, 0.5)
    assert str(excinfo.value) == 'expected upper bound (0.5) >= lower bound (1.0)'


def test_clamp_mixed_int_and_float_bounds():
    assert clamp(2.5, 1, 3) == 2.5
    assert clamp(0.5, 0, 1) == 0.5


def test_clamp_float_below_float_lower_returns_float_lower():
    result = clamp(-0.1, 0.0, 1.0)
    assert result == 0.0
    assert type(result) is float


def test_clamp_works_with_strings():
    assert clamp('m', 'a', 'z') == 'm'
    assert clamp('zz', 'a', 'm') == 'm'
    assert clamp('0', 'a', 'z') == 'a'


# --- ceil -------------------------------------------------------------------

def test_ceil_without_options_rounds_positive_float_up():
    result = ceil(3.2)
    assert result == 4
    assert type(result) is int


def test_ceil_without_options_rounds_negative_float_toward_zero():
    assert ceil(-3.2) == -3


def test_ceil_without_options_integer_unchanged():
    assert ceil(4) == 4


def test_ceil_without_options_zero():
    assert ceil(0) == 0


def test_ceil_explicit_none_options_uses_math_ceil():
    result = ceil(3.2, options=None)
    assert result == 4
    assert type(result) is int


def test_ceil_with_options_raises_value_error_for_fractional_input():
    # Current implementation inverts the bounds check (`i != len`), so any
    # input that does have a candidate option raises ValueError.
    with pytest.raises(ValueError) as excinfo:
        ceil(3.5, options=VALID_CABLE_CSA)
    assert str(excinfo.value) == 'no ceil options greater than or equal to: 3.5'


def test_ceil_with_options_raises_value_error_for_exact_match():
    with pytest.raises(ValueError) as excinfo:
        ceil(4, options=VALID_CABLE_CSA)
    assert str(excinfo.value) == 'no ceil options greater than or equal to: 4'


def test_ceil_with_options_raises_value_error_for_low_input():
    with pytest.raises(ValueError) as excinfo:
        ceil(0, options=VALID_CABLE_CSA)
    assert str(excinfo.value) == 'no ceil options greater than or equal to: 0'


def test_ceil_with_options_last_element_still_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        ceil(50, options=VALID_CABLE_CSA)
    assert str(excinfo.value) == 'no ceil options greater than or equal to: 50'


def test_ceil_with_options_above_all_candidates_raises_index_error():
    with pytest.raises(IndexError):
        ceil(50.5, options=VALID_CABLE_CSA)


def test_ceil_with_options_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        ceil(1, options=[])


def test_ceil_with_options_empty_tuple_raises_index_error():
    with pytest.raises(IndexError):
        ceil(1, options=())


def test_ceil_with_unsorted_options_is_sorted_before_search():
    unsorted = [50, 1.5, 10, 2.5, 35, 4, 25, 6]
    with pytest.raises(ValueError) as excinfo:
        ceil(3.5, options=unsorted)
    assert str(excinfo.value) == 'no ceil options greater than or equal to: 3.5'


def test_ceil_with_options_accepts_generator():
    with pytest.raises(ValueError) as excinfo:
        ceil(3.5, options=(o for o in VALID_CABLE_CSA))
    assert str(excinfo.value) == 'no ceil options greater than or equal to: 3.5'


# --- floor ------------------------------------------------------------------

def test_floor_without_options_raises_type_error():
    # Current implementation inverts the options-is-None check, so the
    # default path falls through to sorted(None).
    with pytest.raises(TypeError) as excinfo:
        floor(3.5)
    assert str(excinfo.value) == "'NoneType' object is not iterable"


def test_floor_with_options_returns_integer_floor():
    result = floor(3.5, options=VALID_CABLE_CSA)
    assert result == 3
    assert type(result) is int


def test_floor_with_options_negative_value_rounds_down():
    assert floor(-1.5, options=VALID_CABLE_CSA) == -2


def test_floor_with_options_does_not_return_option_value():
    # Docstring claims 2.5, but the implementation returns math.floor(2.5).
    result = floor(2.5, options=VALID_CABLE_CSA)
    assert result == 2
    assert type(result) is int


def test_floor_with_options_value_above_largest_option():
    assert floor(99.99, options=VALID_CABLE_CSA) == 99


def test_floor_with_empty_options_still_floors():
    assert floor(3.5, options=[]) == 3


def test_floor_with_non_iterable_options_is_ignored():
    assert floor(3.5, options=5) == 3


def test_floor_with_zero_input():
    assert floor(0.0, options=[]) == 0


# --- Bits: construction -----------------------------------------------------

def test_bits_default_is_zero_with_one_bit():
    b = Bits()
    assert b.val == 0
    assert b.len == 1


def test_bits_int_length_is_bit_length():
    assert Bits(1).len == 1
    assert Bits(5).len == 3
    assert Bits(8).len == 4
    assert Bits(255).len == 8
    assert Bits(256).len == 9


def test_bits_int_with_explicit_length():
    b = Bits(5, 8)
    assert b.val == 5
    assert b.len == 8


def test_bits_int_with_length_keyword_arguments():
    b = Bits(val=5, len_=8)
    assert b.val == 5
    assert b.len == 8


def test_bits_zero_with_zero_length_is_allowed():
    b = Bits(0, 0)
    assert b.len == 0
    assert b.as_int() == 0


def test_bits_uses_slots_without_instance_dict():
    assert not hasattr(Bits(1), '__dict__')


def test_bits_negative_int_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        Bits(-1)
    assert str(excinfo.value) == 'Bits cannot represent negative values'


def test_bits_negative_binary_string_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        Bits('-1')
    assert str(excinfo.value) == 'Bits cannot represent negative values'


def test_bits_value_too_large_for_length_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        Bits(9, 3)
    assert str(excinfo.value) == 'value 9 cannot be represented with 3 bits'


def test_bits_value_one_more_than_max_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        Bits(5, 2)
    assert str(excinfo.value) == 'value 5 cannot be represented with 2 bits'


def test_bits_value_equal_to_power_of_two_is_accepted():
    # Length check uses `>` rather than `>=`, so val == 2**len is accepted.
    b = Bits(8, 3)
    assert b.as_int() == 8
    assert b.len == 3


def test_bits_value_equal_to_power_of_two_at_byte_length_is_accepted():
    b = Bits(256, 8)
    assert b.as_int() == 256
    assert b.len == 8


def test_bits_value_one_with_zero_length_is_accepted():
    b = Bits(1, 0)
    assert b.as_int() == 1
    assert b.len == 0


def test_bits_value_two_with_zero_length_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        Bits(2, 0)
    assert str(excinfo.value) == 'value 2 cannot be represented with 0 bits'


def test_bits_from_list_of_bools():
    b = Bits([True, False, True])
    assert b == Bits(5)
    assert b.len == 3


def test_bits_from_list_of_ints():
    b = Bits([1, 0, 0, 1])
    assert b.as_int() == 9
    assert b.len == 4


def test_bits_from_empty_list_is_zero_length():
    b = Bits([])
    assert b.len == 0
    assert b.as_int() == 0


def test_bits_from_list_with_explicit_length_pads():
    b = Bits([1, 0], 5)
    assert b.len == 5
    assert b.as_bin() == '00010'


def test_bits_from_bytes_binary_digits():
    assert Bits(b'101') == Bits('101')


def test_bits_from_bytes_hex_prefix():
    assert Bits(b'0xff') == Bits('0xff')


def test_bits_from_non_ascii_bytes_raises_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        Bits(b'\xff')


def test_bits_from_binary_string_length_is_string_length():
    b = Bits('101')
    assert b.val == 5
    assert b.len == 3


def test_bits_from_binary_string_with_leading_zeros_keeps_length():
    b = Bits('00101')
    assert b.val == 5
    assert b.len == 5


def test_bits_from_single_binary_digit():
    assert Bits('1').len == 1
    assert Bits('1').as_int() == 1
    assert Bits('0').len == 1
    assert Bits('0').as_int() == 0


def test_bits_from_empty_string_is_zero_length():
    b = Bits('')
    assert b.len == 0
    assert b.as_int() == 0


def test_bits_from_binary_string_with_explicit_length():
    b = Bits('101', 8)
    assert b.len == 8
    assert b.as_bin() == '00000101'


def test_bits_from_hex_string_length_is_four_per_digit():
    b = Bits('0xff')
    assert b.val == 255
    assert b.len == 8


def test_bits_from_hex_string_with_leading_zero_digit():
    b = Bits('0x0f')
    assert b.val == 15
    assert b.len == 8


def test_bits_from_single_hex_digit_length_is_four():
    b = Bits('0xf')
    assert b.val == 15
    assert b.len == 4


def test_bits_from_hex_string_with_explicit_length():
    b = Bits('0x1f', 16)
    assert b.len == 16
    assert b.as_bin() == '0' * 11 + '11111'


def test_bits_hex_value_too_large_for_explicit_length_raises():
    with pytest.raises(ValueError) as excinfo:
        Bits('0x1f', 4)
    assert str(excinfo.value) == 'value 31 cannot be represented with 4 bits'


def test_bits_hex_prefix_without_digits_raises_value_error():
    with pytest.raises(ValueError):
        Bits('0x')


def test_bits_invalid_hex_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits('0xzz')


def test_bits_invalid_binary_digit_raises_value_error():
    with pytest.raises(ValueError):
        Bits('102')


def test_bits_non_binary_text_raises_value_error():
    with pytest.raises(ValueError):
        Bits('abc')


def test_bits_float_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(1.0)
    assert str(excinfo.value) == 'initialized with bad type: float'


def test_bits_none_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(None)
    assert str(excinfo.value) == 'initialized with bad type: NoneType'


def test_bits_tuple_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits((1, 0))
    assert str(excinfo.value) == 'initialized with bad type: tuple'


def test_bits_bool_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits(True)
    assert str(excinfo.value) == 'initialized with bad type: bool'


# --- Bits: __len__ ----------------------------------------------------------

def test_len_matches_bit_length():
    assert len(Bits('1011')) == 4


def test_len_of_default_bits_is_one():
    assert len(Bits()) == 1


def test_len_with_explicit_length():
    assert len(Bits(5, 8)) == 8


def test_len_of_empty_bits_is_zero():
    assert len(Bits('')) == 0


# --- Bits: __getitem__ ------------------------------------------------------

def test_getitem_index_zero_is_most_significant_bit():
    assert Bits('1011')[0] is True
    assert Bits('0111')[0] is False


def test_getitem_each_index_matches_bit_string():
    b = Bits('1011')
    assert [b[0], b[1], b[2], b[3]] == [True, False, True, True]


def test_getitem_with_padded_length():
    b = Bits('0010')
    assert b[0] is False
    assert b[2] is True


def test_getitem_returns_bool_type():
    assert type(Bits('1')[0]) is bool
    assert type(Bits('0')[0]) is bool


def test_getitem_index_equal_to_length_raises_index_error():
    with pytest.raises(IndexError) as excinfo:
        Bits('101')[3]
    assert excinfo.value.args == (3,)


def test_getitem_index_on_empty_bits_raises_index_error():
    with pytest.raises(IndexError):
        Bits('')[0]


def test_getitem_negative_index_returns_false_for_all_ones():
    # No bounds check for negative indices: the computed shift exceeds the
    # value's bit width, so the mask yields 0 and the result is False.
    assert Bits('111')[-1] is False


def test_getitem_negative_index_returns_false_for_mixed_bits():
    assert Bits('101')[-1] is False


def test_getitem_slice_returns_bits():
    result = Bits('1011')[1:3]
    assert result == Bits('01')
    assert result.len == 2
    assert result.as_int() == 1


def test_getitem_full_slice_is_equal_copy():
    assert Bits('1011')[:] == Bits('1011')


def test_getitem_empty_slice_returns_zero_length_bits():
    result = Bits('1011')[2:2]
    assert result.len == 0
    assert result.as_int() == 0


def test_getitem_slice_with_step():
    assert Bits('1011')[::2] == Bits('11')


def test_getitem_string_key_raises_type_error():
    with pytest.raises(TypeError) as excinfo:
        Bits('1')['a']
    assert str(excinfo.value) == "<class 'str'>"


def test_getitem_float_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('1')[0.0]


def test_getitem_bool_key_raises_type_error():
    with pytest.raises(TypeError):
        Bits('101')[True]


# --- Bits: equality and hashing ---------------------------------------------

def test_eq_same_value_and_length_is_true():
    assert Bits(5) == Bits('101')


def test_eq_same_value_different_length_is_false():
    assert (Bits('101') == Bits('0101')) is False
    assert (Bits(5, 8) == Bits(5)) is False


def test_eq_different_value_is_false():
    assert (Bits('10') == Bits('11')) is False


def test_ne_reflects_eq():
    assert (Bits('10') != Bits('11')) is True
    assert (Bits('10') != Bits('10')) is False


def test_eq_with_non_bits_returns_false():
    assert (Bits(5) == 5) is False
    assert (Bits(5) == None) is False  # noqa: E711
    assert (Bits(5) != 5) is True


def test_eq_with_subclass_instance_returns_false():
    assert (SubBits('1') == Bits('1')) is False


def test_hash_equals_hash_of_int_value():
    assert hash(Bits(5)) == hash(5)


def test_hash_equal_objects_have_equal_hash():
    assert hash(Bits('101')) == hash(Bits(5))


def test_hash_allows_set_deduplication():
    assert len({Bits('101'), Bits(5)}) == 1


# --- Bits: bitwise operators ------------------------------------------------

def test_or_combines_bits_with_max_length():
    result = Bits('101') | Bits('010')
    assert result == Bits('111')
    assert result.len == 3


def test_or_result_length_is_longer_operand_length():
    result = Bits('1') | Bits('0000')
    assert result.len == 4
    assert result.as_bin() == '0001'


def test_or_with_equal_length_operands():
    assert (Bits('10') | Bits('01')).as_bin() == '11'


def test_or_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) | 1


def test_and_masks_bits():
    assert Bits('1100') & Bits('1010') == Bits('1000')


def test_and_result_length_is_max_operand_length():
    result = Bits('1111') & Bits('11')
    assert result.len == 4
    assert result.as_bin() == '0011'


def test_and_with_non_bits_raises_type_error():
    with pytest.raises(TypeError):
        Bits(1) & 1


# --- Bits: shifts -----------------------------------------------------------

def test_lshift_increases_value_and_length():
    result = Bits('101') << 2
    assert result.as_int() == 20
    assert result.len == 5
    assert result.as_bin() == '10100'


def test_lshift_by_zero_is_equal_value():
    assert Bits('101') << 0 == Bits('101')


def test_lshift_zero_value_pads_length():
    result = Bits(0) << 3
    assert result.len == 4
    assert result.as_bin() == '0000'


def test_lshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits(5) << -1


def test_rshift_drops_low_bits_and_shortens_length():
    result = Bits('1010') >> 1
    assert result == Bits('101')
    assert result.len == 3


def test_rshift_to_single_bit():
    result = Bits('1000') >> 3
    assert result.len == 1
    assert result.as_bin() == '1'


def test_rshift_by_full_length_yields_zero_length():
    result = Bits('1010') >> 4
    assert result.len == 0
    assert result.as_int() == 0


def test_rshift_negative_count_raises_value_error():
    with pytest.raises(ValueError):
        Bits(10) >> -1


# --- Bits: conversions ------------------------------------------------------

def test_as_list_returns_bools_msb_first():
    assert Bits('100').as_list() == [True, False, False]


def test_as_list_pads_to_length():
    assert Bits(1, 4).as_list() == [False, False, False, True]


def test_as_list_zero_has_single_false():
    assert Bits(0).as_list() == [False]


def test_as_bin_matches_length_with_leading_zeros():
    assert Bits('0101').as_bin() == '0101'


def test_as_bin_pads_to_explicit_length():
    assert Bits(5, 8).as_bin() == '00000101'


def test_as_bin_zero_is_single_digit():
    assert Bits(0).as_bin() == '0'


def test_as_bin_value_wider_than_length_is_not_truncated():
    assert Bits(8, 3).as_bin() == '1000'


def test_as_hex_whole_byte():
    assert Bits('0xff').as_hex() == 'FF'


def test_as_hex_pads_to_whole_byte():
    assert Bits('0x0f').as_hex() == '0F'
    assert Bits(5, 4).as_hex() == '05'


def test_as_hex_zero():
    assert Bits(0).as_hex() == '00'


def test_as_hex_length_nine_uses_two_bytes():
    assert Bits(1, 9).as_hex() == '0001'


def test_as_hex_length_twelve_uses_two_bytes():
    assert Bits(0x123, 12).as_hex() == '0123'


def test_as_hex_uses_uppercase_digits():
    assert Bits(0xabc).as_hex() == '0ABC'


def test_as_hex_value_wider_than_length_is_not_truncated():
    assert Bits(256, 8).as_hex() == '100'


def test_as_int_returns_value():
    assert Bits('0xff').as_int() == 255
    assert Bits(0).as_int() == 0


def test_as_bytes_whole_byte():
    assert Bits('0xff').as_bytes() == b'\xff'


def test_as_bytes_multi_byte():
    assert Bits('0x0102').as_bytes() == b'\x01\x02'


def test_as_bytes_pads_length_nine_to_two_bytes():
    assert Bits(1, 9).as_bytes() == b'\x00\x01'


def test_as_bytes_zero():
    assert Bits(0).as_bytes() == b'\x00'


def test_as_bytes_odd_length_hex_raises_binascii_error():
    with pytest.raises(binascii.Error):
        Bits(256, 8).as_bytes()


# --- Bits: classmethod constructors -----------------------------------------

def test_from_list_builds_bits():
    b = Bits.from_list([1, 0, 1])
    assert b == Bits('101')
    assert b.len == 3


def test_from_list_with_bools():
    assert Bits.from_list([True, True]) == Bits('11')


def test_from_list_empty_is_zero_length():
    assert Bits.from_list([]).len == 0


def test_from_bin_keeps_leading_zeros():
    b = Bits.from_bin('0101')
    assert b.len == 4
    assert b.as_int() == 5


def test_from_bin_matches_constructor():
    assert Bits.from_bin('0101') == Bits('0101')


def test_from_bin_invalid_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits.from_bin('012')


def test_from_hex_string_without_prefix():
    b = Bits.from_hex('ff')
    assert b == Bits('0xff')
    assert b.len == 8


def test_from_hex_string_with_prefix_is_unchanged():
    assert Bits.from_hex('0xff') == Bits('0xff')


def test_from_hex_bytes_input():
    b = Bits.from_hex(b'0f')
    assert b.as_int() == 15
    assert b.len == 8


def test_from_hex_uppercase_digits():
    b = Bits.from_hex('FF')
    assert b.as_int() == 255
    assert b.len == 8


def test_from_hex_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('')


def test_from_hex_prefix_only_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('0x')


def test_from_hex_invalid_digits_raise_value_error():
    with pytest.raises(ValueError):
        Bits.from_hex('xyz')


def test_from_hex_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        Bits.from_hex(None)


def test_from_int_without_length():
    b = Bits.from_int(5)
    assert b == Bits(5)
    assert b.len == 3


def test_from_int_with_length():
    assert Bits.from_int(5, 8).as_bin() == '00000101'


def test_from_int_zero_with_zero_length():
    assert Bits.from_int(0, 0).len == 0


def test_from_int_negative_raises_value_error():
    with pytest.raises(ValueError) as excinfo:
        Bits.from_int(-1)
    assert str(excinfo.value) == 'Bits cannot represent negative values'


def test_from_bytes_single_byte():
    b = Bits.from_bytes(b'\xff')
    assert b == Bits('0xff')
    assert b.len == 8


def test_from_bytes_keeps_leading_zero_byte_in_length():
    b = Bits.from_bytes(b'\x00\x01')
    assert b.len == 16
    assert b.as_int() == 1
    assert b.as_bin() == '0' * 15 + '1'


def test_from_bytes_round_trip():
    assert Bits.from_bytes(b'\x12\x34').as_bytes() == b'\x12\x34'


def test_from_bytes_empty_raises_value_error():
    with pytest.raises(ValueError):
        Bits.from_bytes(b'')


# --- Bits: repr -------------------------------------------------------------

def test_repr_shows_binary_digits():
    assert repr(Bits('101')) == "Bits('101')"


def test_repr_pads_to_length():
    assert repr(Bits(5, 8)) == "Bits('00000101')"


def test_repr_zero_default():
    assert repr(Bits()) == "Bits('0')"


def test_repr_uses_subclass_name():
    assert repr(SubBits('1')) == "SubBits('1')"
